#!/usr/bin/env python3
"""
串口中间人代理：拦截 C++ 节点发送的所有数据，打印后转发给游戏。

用法:
  1. 先启动游戏 (homework2026.sh)，记下游戏分配的 /dev/pts/X
  2. 运行: python3 serial_spy.py /dev/pts/X
  3. 脚本会打印一个新的 /dev/pts/Y
  4. 修改 run_auto_aim.sh 里的串口路径为 /dev/pts/Y
  5. 启动 C++ 节点

所有 C++ 写的字节都会被打印出来，然后原样转发给游戏。
"""
import os
import sys
import select
import time

def main():
    if len(sys.argv) < 2:
        print(f"用法: {sys.argv[0]} <游戏串口路径>")
        print(f"例如: {sys.argv[0]} /dev/pts/26")
        sys.exit(1)

    game_port = sys.argv[1]

    # 打开游戏的串口
    game_fd = os.open(game_port, os.O_RDWR | os.O_NOCTTY)
    print(f"[spy] 已连接游戏串口: {game_port}")

    # 创建一个新的 PTY 给 C++ 用
    master_fd, slave_fd = os.openpty()
    slave_name = os.ttyname(slave_fd)
    print(f"[spy] C++ 请连接到: {slave_name}")
    print(f"[spy] 等待数据...\n")

    tx_count = 0
    try:
        while True:
            # 等待 master_fd 可读 (C++ 写了数据)
            rlist, _, _ = select.select([master_fd], [], [], 0.5)
            if master_fd in rlist:
                data = os.read(master_fd, 4096)
                if not data:
                    break
                tx_count += 1

                # 打印每一个字节
                hex_str = " ".join(f"{b:02X}" for b in data)

                # 解析
                parts = []
                i = 0
                while i < len(data):
                    if data[i] == 0x01 and i + 4 < len(data):
                        import struct
                        angle = struct.unpack_from('<f', data, i + 1)[0]
                        parts.append(f"角度={angle:.2f}°")
                        i += 5
                    elif data[i] == 0x02:
                        parts.append("开火!")
                        i += 1
                    else:
                        parts.append(f"未知:0x{data[i]:02X}")
                        i += 1

                desc = " + ".join(parts)
                print(f"[TX#{tx_count:4d}] {len(data)}B: {hex_str}  | {desc}")

                # 原样转发给游戏
                os.write(game_fd, data)

    except KeyboardInterrupt:
        print(f"\n[spy] 共截获 {tx_count} 次发送")
    finally:
        os.close(master_fd)
        os.close(slave_fd)
        os.close(game_fd)

if __name__ == "__main__":
    main()
