#!/bin/bash
# 使用虚拟串口运行 auto_aim 节点（与 homework2026 仿真通信）
# 用法：
#   1) 先启动 homework2026 游戏，终端会显示「从设备路径：/dev/pts/X」
#   2) 本脚本默认使用 /dev/pts/0；若游戏显示的是其它编号，请传参，例如：
#      ./run_auto_aim.sh /dev/pts/1

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SERIAL_PORT="${1:-/dev/pts/1}"

source /opt/ros/humble/setup.bash
source "$SCRIPT_DIR/install/setup.bash"

echo "使用串口: $SERIAL_PORT"
ros2 run auto_aim_hw2026 auto_aim_node --ros-args -p serial_port:="$SERIAL_PORT"
