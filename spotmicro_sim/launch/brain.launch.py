"""The RASPBERRY PI half: the walking brain (CHAMP) and the position estimate.

It needs the robot's body running somewhere: sim.launch.py on the laptop for now.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node, SetParameter
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    here = get_package_share_directory("spotmicro_sim")
    champ = get_package_share_directory("champ_base")
    config = os.path.join(here, "config")

    # The robot's measurements, joint names and gait: the same files the simulation uses
    urdf = ParameterValue(
        Command(["xacro ", os.path.join(here, "urdf", "spotmicro.urdf.xacro")]), value_type=str)
    robot_yaml = [os.path.join(config, f) for f in ("joints.yaml", "links.yaml", "gait.yaml")]

    # 1. CHAMP: turns /cmd_vel into 12 joint angles
    walker = Node(
        package="champ_base", executable="quadruped_controller_node", output="screen",
        parameters=robot_yaml + [{
            "urdf": urdf,
            "gazebo": True,
            "publish_joint_states": False,
            "publish_joint_control": True,
            "publish_foot_contacts": False,
            "joint_controller_topic": "joint_group_position_controller/joint_trajectory",
        }],
        remappings=[("/cmd_vel/smooth", "/cmd_vel")])

    # 2. Work out where the robot is, from its legs and IMU
    contacts = Node(package="unitree_application", executable="foot_contacts_bridge")
    estimator = Node(
        package="champ_base", executable="state_estimation_node",
        parameters=robot_yaml + [{"urdf": urdf, "orientation_from_imu": True}])
    ekf_body = Node(
        package="robot_localization", executable="ekf_node", name="base_to_footprint_ekf",
        parameters=[os.path.join(champ, "config", "ekf", "base_to_footprint.yaml")],
        remappings=[("odometry/filtered", "odom/local")])
    ekf_odom = Node(
        package="robot_localization", executable="ekf_node", name="footprint_to_odom_ekf",
        parameters=[os.path.join(champ, "config", "ekf", "footprint_to_odom.yaml")],
        remappings=[("odometry/filtered", "odom")])

    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="true",
                              description="Follow Gazebo's clock. Set to false on the real robot"),
        SetParameter(name="use_sim_time", value=LaunchConfiguration("use_sim_time")),
        walker, contacts, estimator, ekf_body, ekf_odom,
    ])
