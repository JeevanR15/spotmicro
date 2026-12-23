# spotmicro_sim

SpotMicro walking in Gazebo Harmonic on ROS 2 Jazzy, using the CHAMP controller.
It needs `champ_base` and `unitree_application` from https://github.com/khaledgabr77/unitree_go2_ros2
(tested with commit 55ff151) in the same workspace.

| Command | What it does |
| --- | --- |
| `ros2 launch spotmicro_sim view.launch.py` | Look at the robot and move its joints with sliders |
| `ros2 launch spotmicro_sim spotmicro.launch.py` | Start the simulation |
| `ros2 run teleop_twist_keyboard teleop_twist_keyboard` | Drive it (second terminal) |

| File | What's in it |
| --- | --- |
| `config/gait.yaml` | How it walks. Tune this one |
| `config/joints.yaml`, `config/links.yaml` | Names of the 12 joints and the leg parts |
| `config/ros_control.yaml` | The motor controllers |
| `config/gazebo_window.config` | Layout of the Gazebo window |
| `urdf/spotmicro.urdf.xacro` | The robot's body: shapes, weights, motor strength, sensors |
| `worlds/flat.sdf` | An empty flat floor |

The body weight (`body_mass`) is an estimate. Weigh the real robot and correct it.

Based on [chvmp/spotmicro_description](https://github.com/chvmp/spotmicro_description) (GPL-3.0).
Meshes by KDY0523, CC BY 3.0; see `meshes/LICENSE_MESHES.txt`. Keep both licence files if you share this.
