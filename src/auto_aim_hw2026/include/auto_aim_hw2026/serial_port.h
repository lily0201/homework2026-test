#ifndef AUTO_AIM_HW2026_SERIAL_PORT_H_
#define AUTO_AIM_HW2026_SERIAL_PORT_H_

#include <string>
#include <vector>

namespace auto_aim_hw2026 {

class SerialPort {
 public:
  SerialPort() = default;
  ~SerialPort();

  bool Open(const std::string& path, int baudrate);
  void Close();
  bool Write(const std::vector<uint8_t>& data) const;
  bool IsOpen() const { return fd_ >= 0; }

 private:
  int fd_ = -1;
};

}  // namespace auto_aim_hw2026

#endif  // AUTO_AIM_HW2026_SERIAL_PORT_H_
