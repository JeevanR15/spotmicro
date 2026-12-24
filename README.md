# SpotMicro

A 3D-printed robot dog that we first teach to walk in simulation, then build for real with a
Raspberry Pi 5 as its brain. The long-term goal is a robot that finds its own way around.

![SpotMicro standing in Gazebo](docs/images/spotmicro_gazebo.png)

**Built with:** ROS 2 Jazzy · Gazebo Harmonic · CHAMP walking controller · Ubuntu 24.04 (WSL2) · Raspberry Pi 5

## Progress

| Phase | Goal | Status |
| --- | --- | --- |
| 0 | Laptop and Pi set up, talking to each other | Done |
| 1 | SpotMicro walks in simulation | In progress: it stands and walks, final tuning left |
| 2 | The Pi 5 becomes the brain | |
| 3–6 | Print, wire, calibrate and walk the real robot | |
| 7–9 | Lidar, mapping and autonomy | |

The day-by-day build log is in [LOG.md](LOG.md).

## What's in here

```
spotmicro/
├── README.md             You are here
├── LOG.md                Build log: what we did, what broke, what's next
├── LICENSE               GPL-3.0
├── dependencies.repos    Other people's code this project needs
├── docs/
│   ├── setup.md          Install everything from zero, and fixes for common problems
│   ├── gait_tuning.md    Gait test results
│   └── images/           Pictures used in the docs
|   └── videos/           Videos used in the docs
├── tools/
│   └── walk_test.py      Drives the robot and measures how well it walks
|   └── two_min.py        Automated script to make the robot walk in all directions for 2 minutes
└── spotmicro_sim/        ROS 2 package: SpotMicro in Gazebo
    ├── config/           Gait, joint names, motor controllers, window layout
    ├── launch/           The commands that start everything
    ├── meshes/           3D shapes of the robot's parts
    ├── rviz/             Saved RViz views
    ├── urdf/             The robot's body: sizes, weights, motors, sensors
    └── worlds/           The floor it walks on
```

## Quick start

First time on this computer? Follow [docs/setup.md](docs/setup.md). After that:

```bash
# Terminal 1: start the simulation, wait until the robot stands
ros2 launch spotmicro_sim spotmicro.launch.py

# Terminal 2: drive it (i = forward, j / l = turn, k = stop)
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

To move the joints by hand with sliders, without physics:

```bash
ros2 launch spotmicro_sim view.launch.py
```

To measure a walk (distance, tilt, whether it fell), with the simulation running:

```bash
python3 ~/spot_ws/src/spotmicro/tools/walk_test.py
```

To change how it walks, edit [`spotmicro_sim/config/gait.yaml`](spotmicro_sim/config/gait.yaml),
then restart the launch.

## How it works

```mermaid
flowchart LR
    K[Keyboard] -->|"/cmd_vel"| C[CHAMP<br/>quadruped_controller_node]
    C -->|"12 joint angles"| M[Motor controllers]
    M --> G[SpotMicro in Gazebo]
```

You say "forward"; CHAMP works out where each foot goes and the 12 joint angles that put it there.

## Team

- Jeevan Rebbalapalli ([@JeevanR15](https://github.com/JeevanR15))
- Sannihith Madasu    ([@sannihith-madasu](https://github.com/sannihith-madasu))

## Credits and licence

This project is under [GPL-3.0](LICENSE), because the robot model it is based on is.

- Robot model: [chvmp/spotmicro_description](https://github.com/chvmp/spotmicro_description) (GPL-3.0), converted to ROS 2
- 3D shapes: [SpotMicro by KDY0523](https://www.thingiverse.com/thing:3445283) (CC BY 3.0)
- Walking controller: [CHAMP](https://github.com/chvmp/champ), through [unitree_go2_ros2](https://github.com/khaledgabr77/unitree_go2_ros2)
