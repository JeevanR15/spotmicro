"""Look at SpotMicro in RViz and move its joints with sliders. No Gazebo, no physics."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    here = get_package_share_directory("spotmicro_sim")
    urdf = ParameterValue(
        Command(["xacro ", os.path.join(here, "urdf", "spotmicro.urdf.xacro")]), value_type=str)
    return LaunchDescription([
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": urdf}]),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui"),
        Node(package="rviz2", executable="rviz2",
             arguments=["-d", os.path.join(here, "rviz", "view.rviz")]),
    ])
