#!/usr/bin/env python3
"""
精确探测开火协议：
  1. 先持续发角度包 5 秒，观察游戏是否自动开火
  2. 再 angle+fire 交替发 5 秒，观察差异
  3. 尝试纯 1 字节 fire
"""
import serial
import struct
import time
import sys

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/pts/5"
print(f"Opening {PORT} ...")
ser = serial.Serial(PORT, 115200, timeout=0.01)
print(f"Opened.")

def send_angle(angle_deg):
    ser.write(struct.pack('<Bf', 0x01, angle_deg))

def drain():
    d = ser.read(4096)
    if d:
        print(f"  RX: {d.hex(' ')}")

print("\n========== TEST 1: ANGLE ONLY (10s) ==========")
print("只发角度包，看游戏是否自动开火。角度设为 45 度瞄准目标。")
print("请观察游戏画面！")
t0 = time.time()
while time.time() - t0 < 10.0:
    send_angle(45.0)
    ser.flush()
    drain()
    time.sleep(0.016)
print("TEST 1 done. 检查分数有没有变化？\n")
time.sleep(2)

print("========== TEST 2: ANGLE + 1-byte fire {0x02} (10s) ==========")
print("角度包后跟一个单字节 0x02")
t0 = time.time()
while time.time() - t0 < 10.0:
    send_angle(45.0)
    ser.write(bytes([0x02]))
    ser.flush()
    drain()
    time.sleep(0.016)
print("TEST 2 done.\n")
time.sleep(2)

print("========== TEST 3: ANGLE + 5-byte fire {0x02, float(1.0)} (10s) ==========")
t0 = time.time()
while time.time() - t0 < 10.0:
    send_angle(45.0)
    ser.write(struct.pack('<Bf', 0x02, 1.0))
    ser.flush()
    drain()
    time.sleep(0.016)
print("TEST 3 done.\n")
time.sleep(2)

print("========== TEST 4: Only fire bytes rapid {0x02} x100 ==========")
for i in range(100):
    ser.write(bytes([0x02]))
ser.flush()
time.sleep(3)
drain()
print("TEST 4 done.\n")

print("========== TEST 5: Only 5-byte fire {0x02,0,0,0x80,0x3f} x100 ==========")
for i in range(100):
    ser.write(struct.pack('<Bf', 0x02, 1.0))
ser.flush()
time.sleep(3)
drain()
print("TEST 5 done.\n")

print("========== TEST 6: Angle + 2-byte {0x02, 0x01} (10s) ==========")
t0 = time.time()
while time.time() - t0 < 10.0:
    send_angle(45.0)
    ser.write(bytes([0x02, 0x01]))
    ser.flush()
    drain()
    time.sleep(0.016)
print("TEST 6 done.\n")
time.sleep(2)

print("========== TEST 7: Sweep angle -90 to +90, fire every frame (10s) ==========")
print("扫描角度范围，同时开火，测试是否是瞄准精度问题")
t0 = time.time()
angle = -90.0
direction = 1
while time.time() - t0 < 10.0:
    send_angle(angle)
    ser.write(struct.pack('<Bf', 0x02, 1.0))
    ser.flush()
    angle += direction * 1.0
    if angle > 90:
        direction = -1
    elif angle < -90:
        direction = 1
    drain()
    time.sleep(0.016)
print("TEST 7 done.\n")

ser.close()
print("All tests complete. 请对比每个测试阶段游戏画面的变化。")
