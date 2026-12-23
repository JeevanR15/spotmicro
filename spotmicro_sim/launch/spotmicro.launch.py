"""Start Gazebo, put SpotMicro in it, and start everything that makes it walk."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, RegisterEventHandler)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node, SetParameter
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    here = get_package_share_directory("spotmicro_sim")
    champ = get_package_share_directory("champ_base")
    config = os.path.join(here, "config")

    # Turn the URDF recipe (.xacro) into the finished robot description
    urdf = ParameterValue(
        Command(["xacro ", os.path.join(here, "urdf", "spotmicro.urdf.xacro")]), value_type=str)
    robot_yaml = [os.path.join(config, f) for f in ("joints.yaml", "links.yaml", "gait.yaml")]

    # 1. The simulator, already running (-r), with a window layout that stays close to the robot
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory("ros_gz_sim"), "launch", "gz_sim.launch.py")),
        launch_arguments={
            "gz_args": [LaunchConfiguration("gz_flags"), " -r --gui-config ",
                        os.path.join(config, "gazebo_window.config"), " ", LaunchConfiguration("world")],
            "on_exit_shutdown": "true",
        }.items(),
    )

    # 2. Publish the robot description, and drop the robot into the world
    state_publisher = Node(
        package="robot_state_publisher", executable="robot_state_publisher",
        parameters=[{"robot_description": urdf}])
    spawn = Node(
        package="ros_gz_sim", executable="create", output="screen",
        arguments=["-name", "spotmicro", "-topic", "robot_description", "-z", "0.20"])

    # 3. Pass sensor data from Gazebo to ROS 2
    bridge = Node(
        package="ros_gz_bridge", executable="parameter_bridge",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
            "/imu/data@sensor_msgs/msg/Imu[gz.msgs.IMU",
            "/odom/ground_truth@nav_msgs/msg/Odometry[gz.msgs.Odometry",
        ] + [f"/{leg}_foot_contacts@ros_gz_interfaces/msg/Contacts[gz.msgs.Contacts"
             for leg in ("lf", "rf", "lh", "rh")])

    # 4. The motor controllers, started once the robot exists
    controllers = Node(
        package="controller_manager", executable="spawner", output="screen",
        arguments=["joint_states_controller", "joint_group_position_controller",
                   "--controller-manager-timeout", "120"])
    controllers_after_spawn = RegisterEventHandler(
        OnProcessExit(target_action=spawn, on_exit=[controllers]))

    # ...and once they run, tell the Gazebo camera to follow the robot
    def ask_camera(service, msg_type, request):
        return ExecuteProcess(cmd=[
            "gz", "service", "-s", service, "--reqtype", msg_type, "--reptype", "gz.msgs.Boolean",
            "--timeout", "5000", "--req", request])
    follow = ask_camera("/gui/follow", "gz.msgs.StringMsg", 'data: "spotmicro"')
    distance = ask_camera("/gui/follow/offset", "gz.msgs.Vector3d", "x: -0.7, y: -0.7, z: 0.4")
    camera_follows = RegisterEventHandler(OnProcessExit(target_action=controllers, on_exit=[follow]))
    camera_distance = RegisterEventHandler(OnProcessExit(target_action=follow, on_exit=[distance]))

    # 5. CHAMP: turns /cmd_vel into 12 joint angles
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

    # 6. Work out where the robot is, from its legs and IMU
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

    # 7. RViz, only with rviz:=true
    rviz = Node(
        package="rviz2", executable="rviz2",
        arguments=["-d", os.path.join(here, "rviz", "spotmicro.rviz")],
        condition=IfCondition(LaunchConfiguration("rviz")))

    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="false", description="Also open RViz"),
        DeclareLaunchArgument("gz_flags", default_value="", description="Extra Gazebo flags, e.g. -s for no window"),
        DeclareLaunchArgument("world", default_value=os.path.join(here, "worlds", "flat.sdf")),
        SetParameter(name="use_sim_time", value=True),
        gazebo, state_publisher, spawn, bridge, controllers_after_spawn,
        camera_follows, camera_distance,
        walker, contacts, estimator, ekf_body, ekf_odom, rviz,
    ])
