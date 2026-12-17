## 2026-12-17 - Phase 0 - Laptop Setup

Goal: setup wsl ubuntu 24.04 on windows laptop

Did:
- installed required packages
- made it to run on NVIDIA RTX

Next: install ROS1 Jazzy

---

## 2026-12-20 - Phase 0 - ROS2 jazzy installation

Goal: to install and run ros2 with gazebo
Expected: runs cleanly, and the ros2, gazebo and the rviz2 test works properly

Did:
- installed ROS2 packages and the dev tools
- **tested ros2 with talker and listener scripts, failed so we removed the "networkingMode=mirrored" from the notepad.**
- removing the mirrored networking makes the talker and listener work as expected
- **ran gazebo shapes script and we got 98-100% RTF score.**
- ran rviz2 and a blank window opened - expected

Result: got the RTF score and everything works clean 

Next: 
