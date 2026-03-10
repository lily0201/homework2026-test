import serial
import time

# 把这里换成你的“接收端”串口号
# 如果 C++ 发到 pts/27，这里就填与它配对的另一个 pts 号；
# 如果你是接了真实的物理串口比如 /dev/ttyUSB0 被短接了(TX连RX)，就填 /dev/ttyUSB0
PORT = '/dev/pts/32' 
BAUDRATE = 115200

def main():
    try:
        ser = serial.Serial(PORT, BAUDRATE, timeout=0.1)
        print(f"[*] 正在监听 {PORT} ...")
        
        while True:
            # 读取缓冲区里所有的字节
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                # 将读到的字节流格式化为 16 进制打印，例如：01 00 00 00 00 02
                hex_str = " ".join([f"{b:02X}" for b in data])
                
                # 简单解析一下打印颜色，方便你看
                if "02" in hex_str and len(data) == 1:
                    print(f"[收到 开火] {hex_str}")
                elif "01" in hex_str:
                    print(f"[收到 角度] {hex_str}")
                else:
                    print(f"[收到 粘包/混合] {hex_str}")
                    
            time.sleep(0.01) # 防止 CPU 占用过高
            
    except serial.SerialException as e:
        print(f"串口打开失败: {e}")
    except KeyboardInterrupt:
        print("\n[*] 退出监听")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()

if __name__ == '__main__':
    main()