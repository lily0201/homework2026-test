#ifndef AUTO_AIM_HW2026_AUTO_AIM_NODE_H_
#define AUTO_AIM_HW2026_AUTO_AIM_NODE_H_

#include <chrono>
#include <deque>
#include <memory>
#include <string>

#include <opencv2/core.hpp>

#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/image.hpp>

#include "auto_aim_hw2026/armor_detector.h"
#include "auto_aim_hw2026/serial_port.h"
#include "auto_aim_hw2026/target_tracker.h"
#include "auto_aim_hw2026/types.h"

namespace auto_aim_hw2026 {

class AutoAimNode final : public rclcpp::Node {
 public:
  AutoAimNode();

  static constexpr int kCanonicalWidth = 1152;
  static constexpr int kCanonicalHeight = 648;

 private:
  void OnImage(const sensor_msgs::msg::Image::ConstSharedPtr& msg);
  void OnFireTimer();
  void FireBurstIfReady();
  TeamColor InferSelfColor(const cv::Mat& bgr_image) const;
  static float Clamp(float value, float low, float high);
  float ComputeAimAngleDeg(const cv::Point2f& target_point,
                           int image_width,
                           int image_height) const;

  ArmorDetector detector_;
  TargetTracker tracker_;
  SerialPort serial_;

  rclcpp::Subscription<sensor_msgs::msg::Image>::SharedPtr image_sub_;
  rclcpp::TimerBase::SharedPtr fire_timer_;

  std::string serial_port_path_;
  std::string color_override_;
  std::string fire_mode_;
  TeamColor self_color_ = TeamColor::kUnknown;
  TeamColor enemy_color_ = TeamColor::kUnknown;

  float pixel_to_degree_ = 0.08F;
  float turret_x_ratio_ = 0.5F;
  float turret_y_ratio_ = 0.94F;
  float fire_deadband_px_ = 12.0F;
  float lead_time_base_s_ = 0.04F;
  float bullet_speed_pxps_ = 600.0F;
  float max_lead_time_s_ = 0.20F;
  float lead_velocity_scale_ = 1.20F;
  float velocity_smooth_alpha_ = 0.55F;
  float detect_gate_px_ = 140.0F;
  float angle_smooth_alpha_ = 0.25F;
  float angle_send_deadband_deg_ = 1.5F;
  float max_angle_step_deg_ = 3.8F;
  float search_step_deg_ = 1.0F;
  float search_limit_deg_ = 70.0F;
  int max_lost_frames_ = 10;
  int fire_burst_count_ = 5;

  int lost_frames_ = 0;
  int search_direction_ = 1;
  bool color_locked_ = false;
  int red_vote_ = 0;
  int blue_vote_ = 0;
  bool has_last_angle_cmd_ = false;
  float last_angle_cmd_deg_ = 0.0F;
  bool has_last_measurement_ = false;
  cv::Point2f last_measurement_{0.0F, 0.0F};
  rclcpp::Time last_measurement_stamp_{0, 0, RCL_ROS_TIME};
  cv::Point2f smoothed_velocity_{0.0F, 0.0F};

  struct VelSample { cv::Point2f vel; };
  std::deque<VelSample> vel_window_;
  static constexpr int kVelWindowSize = 2;

  float smoothed_angle_output_deg_ = 0.0F;
  bool has_smoothed_angle_output_ = false;

  int target_index_ = 0;
  int target_lock_frames_ = 0;
  cv::Point2f locked_target_center_{0.0F, 0.0F};
  int fire_packets_on_target_ = 0;
  static constexpr int kPacketsToDestroy = 3;

  std::chrono::milliseconds fire_cooldown_{45};
  std::chrono::steady_clock::time_point last_fire_time_ =
      std::chrono::steady_clock::time_point::min();

  rclcpp::Time last_stamp_{0, 0, RCL_ROS_TIME};
};

}  // namespace auto_aim_hw2026

#endif  // AUTO_AIM_HW2026_AUTO_AIM_NODE_H_
