#ifndef AUTO_AIM_HW2026_TURRET_PROTOCOL_H_
#define AUTO_AIM_HW2026_TURRET_PROTOCOL_H_

#include <array>
#include <cstdint>
#include <vector>

namespace auto_aim_hw2026 {

class TurretProtocol {
 public:
  static std::array<uint8_t, 5> BuildAnglePacket(float angle_deg);
  static std::vector<uint8_t> BuildFirePacket();
};

}  // namespace auto_aim_hw2026

#endif  // AUTO_AIM_HW2026_TURRET_PROTOCOL_H_
