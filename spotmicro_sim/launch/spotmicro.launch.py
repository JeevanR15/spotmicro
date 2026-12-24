"""Both halves on one computer: Gazebo (sim.launch.py) and the walking brain (brain.launch.py)."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    here = get_package_share_directory("spotmicro_sim")

    def half(name, **args):
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(here, "launch", name)),
            launch_arguments=args.items())

    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="false", description="Also open RViz"),
        DeclareLaunchArgument("gz_flags", default_value="", description="Extra Gazebo flags, e.g. -s for no window"),
        DeclareLaunchArgument("world", default_value=os.path.join(here, "worlds", "flat.sdf")),
        half("sim.launch.py", rviz=LaunchConfiguration("rviz"),
             gz_flags=LaunchConfiguration("gz_flags"), world=LaunchConfiguration("world")),
        half("brain.launch.py"),
    ])
