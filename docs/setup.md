# Setup from zero

For a computer with Ubuntu 24.04 (a normal install, or WSL2 on Windows 11) and
[ROS 2 Jazzy](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)
(`ros-jazzy-desktop` and `ros-dev-tools`). Run the blocks in order.

## 1. Install the packages

```bash
sudo apt update
sudo apt install git ros-jazzy-ros-gz ros-jazzy-gz-ros2-control ros-jazzy-ros2-control ros-jazzy-ros2-controllers ros-jazzy-xacro ros-jazzy-robot-localization ros-jazzy-velodyne ros-jazzy-velodyne-description ros-jazzy-realsense2-description ros-jazzy-joint-state-publisher-gui ros-jazzy-teleop-twist-keyboard -y
```

## 2. Download the code

```bash
mkdir -p ~/spot_ws/src
cd ~/spot_ws/src
git clone https://github.com/JeevanR15/spotmicro.git
vcs import . < spotmicro/dependencies.repos
```

You now have two folders in `~/spot_ws/src`: `spotmicro` (ours) and `unitree_go2_ros2` (CHAMP and the Go2 example).

Install whatever else they need. `sudo rosdep init` may say its file already exists; that's fine:

```bash
sudo rosdep init
rosdep update
cd ~/spot_ws
rosdep install --from-paths src --ignore-src -r -y
```

It prints one error about `unitree_applications`. That's a typo in the Go2's own files; ignore it.

## 3. Build

```bash
source /opt/ros/jazzy/setup.bash
cd ~/spot_ws
colcon build --symlink-install
```

Wait for `Summary: 7 packages finished`. Yellow warnings are normal.

## 4. Load it in every new terminal

```bash
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
echo "source ~/spot_ws/install/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

## 5. Check it

```bash
ros2 launch spotmicro_sim spotmicro.launch.py
```

SpotMicro stands level within about 15 seconds.

## WSL2 with an NVIDIA card

Without these lines, Gazebo may draw on the processor and run slowly:

```bash
echo "export GALLIUM_DRIVER=d3d12" >> ~/.bashrc
echo "export MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA" >> ~/.bashrc
source ~/.bashrc
```

Leave WSL's network in its normal mode. `networkingMode=mirrored` stopped ROS 2 programs from finding each other on our laptop.

## Common problems

| What you see | What to do |
| --- | --- |
| Anything odd after a restart | An old Gazebo is still running: `pkill -f "gz sim"` |
| `Package 'spotmicro_sim' not found` | `source ~/spot_ws/install/setup.bash` |
| `package 'realsense2_description' not found` | Install it with step 1; the Go2 launch needs it |
| A topic is missing from `ros2 topic list` | Wait a minute after launching, then list again |
| A gait change does nothing | Save the file, then restart the launch |
