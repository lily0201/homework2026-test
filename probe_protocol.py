#!/usr/bin/env python3
"""探测游戏串口协议: 读取游戏发送的数据, 尝试不同的开火包格式"""
import serial
import struct
import time
import sys
import os

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/pts/6"

print(f"Opening {PORT} ...")
ser = serial.Serial(PORT, 115200, timeout=0.1)
print(f"Opened. fd={ser.fileno()}")

# 1) 先读取游戏发送给我们的数据（如果有的话）
print("\n=== Phase 1: Reading data from game (3 seconds) ===")
start = time.time()
all_rx = bytearray()
while time.time() - start < 3.0:
    chunk = ser.read(256)
    if chunk:
        all_rx.extend(chunk)
        print(f"  RX ({len(chunk)} bytes): {chunk.hex(' ')}")

if all_rx:
    print(f"\nTotal received: {len(all_rx)} bytes")
    print(f"Hex: {all_rx.hex(' ')}")
    # 尝试按 5 字节解析
    print("\nParsed as 5-byte packets:")
    for i in range(0, len(all_rx) - 4, 5):
        pkt = all_rx[i:i+5]
        cmd = pkt[0]
        val = struct.unpack('<f', pkt[1:5])[0]
        print(f"  cmd=0x{cmd:02X} float={val:.4f} raw={pkt.hex(' ')}")
else:
    print("No data received from game.")

# 2) 发送角度包确认通信正常
print("\n=== Phase 2: Sending angle packet (should work) ===")
angle = 0.0
angle_pkt = struct.pack('<Bf', 0x01, angle)
print(f"  TX angle: {angle_pkt.hex(' ')}")
ser.write(angle_pkt)
ser.flush()
time.sleep(0.5)

# 读取响应
resp = ser.read(256)
if resp:
    print(f"  Response: {resp.hex(' ')}")

# 3) 尝试多种开火包格式
print("\n=== Phase 3: Testing fire packet formats ===")
fire_formats = [
    ("0x02 only (1 byte)",              bytes([0x02])),
    ("0x02 + float(1.0) = 5 bytes",     struct.pack('<Bf', 0x02, 1.0)),
    ("0x02 + float(0.0) = 5 bytes",     struct.pack('<Bf', 0x02, 0.0)),
    ("0x02 + 0x01 (2 bytes)",           bytes([0x02, 0x01])),
    ("0x02 + 0x02 (2 bytes, original)", bytes([0x02, 0x02])),
    ("0x02 + zeros (5 bytes)",          bytes([0x02, 0x00, 0x00, 0x00, 0x00])),
    ("0x02 + uint32(1) = 5 bytes",      struct.pack('<BI', 0x02, 1)),
    ("0x02 + float(2.0) = 5 bytes",     struct.pack('<Bf', 0x02, 2.0)),
    ("0x03 + float(1.0) = 5 bytes",     struct.pack('<Bf', 0x03, 1.0)),
    ("0xFF + float(1.0) = 5 bytes",     struct.pack('<Bf', 0xFF, 1.0)),
]

for name, pkt in fire_formats:
    # 先发一个角度包保持对齐
    ser.write(struct.pack('<Bf', 0x01, 45.0))
    ser.flush()
    time.sleep(0.05)
    
    print(f"\n  Testing: {name}")
    print(f"  TX: {pkt.hex(' ')}")
    ser.write(pkt)
    ser.flush()
    time.sleep(0.3)
    
    # 如果是非5字节包，补齐对齐
    remainder = len(pkt) % 5
    if remainder != 0:
        pad = 5 - remainder
        # 发送角度包来重新对齐
        for _ in range(3):
            ser.write(struct.pack('<Bf', 0x01, 45.0))
            ser.flush()
            time.sleep(0.05)
    
    resp = ser.read(256)
    if resp:
        print(f"  Response: {resp.hex(' ')}")
    else:
        print(f"  No response")

# 4) 持续发送 angle+fire 交替，看游戏反应
print("\n=== Phase 4: Continuous angle+fire for 5 seconds ===")
print("  Format: angle(5bytes) + fire(5bytes) alternating")
count = 0
start = time.time()
while time.time() - start < 5.0:
    # 角度包
    ser.write(struct.pack('<Bf', 0x01, 45.0))
    # 开火包 (5 bytes, 0x02 + float 1.0)
    ser.write(struct.pack('<Bf', 0x02, 1.0))
    ser.flush()
    count += 1
    time.sleep(0.016)  # ~60fps
    
    rx = ser.read(256)
    if rx:
        print(f"  [{count}] RX: {rx.hex(' ')}")

print(f"  Sent {count} angle+fire pairs")

ser.close()
print("\nDone.")
