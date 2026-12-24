"""Read the gamepad plugged into this computer and turn it into walking orders (/cmd_vel)."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    here = get_package_share_directory("spotmicro_sim")
    return LaunchDescription([
        Node(package="joy", executable="game_controller_node", output="screen",
             parameters=[{"deadzone": 0.1, "autorepeat_rate": 20.0}]),
        Node(package="teleop_twist_joy", executable="teleop_node", name="teleop_twist_joy_node",
             output="screen", parameters=[os.path.join(here, "config", "gamepad.yaml")]),
    ])
