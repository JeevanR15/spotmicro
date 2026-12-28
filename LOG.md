## 2026-12-17 - Phase 0 - Laptop Setup

Goal: setup wsl ubuntu 24.04 on windows laptop

Did:
- installed required packages
- made it to run on NVIDIA RTX

Next: install ROS1 Jazzy

---

## 2026-12-20 - Phase 0 - WSL ROS2 jazzy installation

Goal: to install and run ros2 with gazebo
Expected: runs cleanly, and the ros2, gazebo and the rviz2 test works properly

Did:
- installed ROS2 packages and the dev tools
- **tested ros2 with talker and listener scripts, failed so we removed the "networkingMode=mirrored" from the notepad.**
- removing the mirrored networking makes the talker and listener work as expected
- **ran gazebo shapes script and we got 98-100% RTF score.**
- ran rviz2 and a blank window opened - expected

Result: got the RTF score and everything works clean 

Next: setup the pi and install all the requirements (ros jazzy, zenoh) and verify the connecton between wsl and pi

---

## 2026-12-23 - Phase 0 - PI ROS2 jazzy installation

Goal: to setup the pi and install all the requirements
Expected: runs cleanly, and the connection between the pi and wsl works 

Did:
- flashed the pi with Ubuntu Server 24.04.5 LTS
- created a 2GB swap file
- updated everything and installed ROS2 libraries
- **the mirrored networking didnt work so we used wsl in normal mode with "Zenoh"**
- connection between the pi and wsl is established and verified using zenoh

Result: phase 0 successfully completed

Next: initiate phase 1

---

## 2026-12-23 - Phase 1 - Testing gazebo working in WSL

Goal: to successfully run the simulation of unitree go2 URDF model in WSL on laptop
Expected: runs cleanly without any lag or errors

Did:
- installed the additional libraries to run the unitree go2
- cloned the unitree_go2_ros2 repo to get the URDF model
- setup rosdep and updated it
- launched unitree model and got the RTF score of ~75%  
- verified that motors are turned on and are recognized
- controlled the bot with the keyboard

Result: go2 walks in gazebo environment with no errors

Next: understand more about the working of CHAMP

---

## 2026-12-23 - Phase 1 - Understand how CHAMP works  

Goal & Expectation: to understand the role of CHAMP and modify the settings using cmd

Did:
- understood the ROS topics present
- made a flowchart (rqt_graph) of all the topics to see how they talk to each other which also included CHAMP (/quadruped_controller_node)
- gave the movement commands to move the bot as required (crouch, lean, etc)
- changed the gait values and tested to its extremes

Result: got an understanding of how CHAMP works and how the topics talk to each other

Next: we worked on unitree go2 so far, we will now shift to spotmicro  

---

## 2026-12-23 - Phase 1 - Test the spotmicro ros2 file 

Goal: to test the spotmicro simulation file which was converted from ros1 to ros2 by changing settings and doing basic actions like sit, stand, crouch etc.
Expected: for everything to run smooth and get a good RTF score 

Did:
- downloaded the spotmicro_sim zip files (converted from ros1 to ros2)
- launched the model in rviz and moved the joints manually using sliders
- **launched the model in gazebo and got RTF score of 80%+**
- noted the initial coordinates (z ~ 0.17 which is the height from the ground) and performed basic functions (crouch, lean, etc)
- opened the URDF file and understood the driving parameters

Result: spotmicro model test performed successfully  

Next: making spotmicro walk in sim to understand it better and tune its gait accordingly 

---

## 2026-12-23 - Phase 1 - Tuning spotmicro gait 

Goal: to understand how changing gait parameters affects the movement of spotmicro 

Did:
- made spotmicro walk in gazebo with keyboard controls
- checked the distance walked for 10 seconds simulation time with default gait settings and got **x = 1.9125**
- varied the following parameters to determine the best possible gait settings:

  | Parameter           |  From |   To |      x |
  | :------------------ | ----: | ---: | -----: |
  | `stance_duration`   |   0.5 | 0.25 | 1.9242 |
  | `stance_duration`   |   0.5 |  0.7 | 1.5609 |
  | `nominal_height`    |  0.15 | 0.12 | 1.4481 |
  | `nominal_height`    |  0.15 | 0.18 | 1.7093 |
  | `swing_height`      |  0.03 | 0.05 | 1.9541 |
  | `com_x_translation` | -0.02 | 0.02 | 0.5867 |

Result: understood how the parameters can affect how the bot moves 

Next: assign the task to claude code to run the sim on its own and consider various factors and set the optimal gait settings

---

## 2026-12-24 - Phase 1 - Final gait and 3 minute test

Goal: to find the steadiest gait and pass the 2 minute walking test
Expected: walks in every direction for 2 minutes without falling

Did:
- connected Claude Code to WSL, it tested about 300 walks
- changed com_x_translation from -0.02 to -0.03 (feet 1 cm further back)
- locked the top speed at 0.2 m/s
- **ran the 3 minute test and recorded it: [watch the video](docs/phase1_3min_walk.mp4)**

Result: phase 1 completed
Problem: it sometimes leans on the front left knee after stopping, not fixed yet

Next: start Phase 2, the Pi becomes the brain

---

## 2026-12-28 - Phase 2 - Pi as brain and Gazebo on LOQ test

Goal: to connect pi and LOQ via ethernet cable and test the sim using pi as brain
Expected: run CHAMP on pi and watch the simulation on gazebo on LOQ

Did:
- connection between pi and LOQ via WiFi was very slow and failed (**Error: Failed to meet update rate**)
- switched to ethernet connection between pi and LOQ (1 Gbps cable)
- Connection workflow: started connection link on pi -> detected it on LOQ -> ran the sim on LOQ (Gazebo) -> ran the brain on pi (CHAMP) -> keyboard control tested

Result: the simulation runs on LOQ with its keyboard controls and the simulation's brain is running on pi

Next: control the bot using a controller for more precise action and to test its semi-autonomous nature  

---

## 2026-12-28 - Phase 2 - Testing the limits of pi 

Goal: to test the pi to its limits and note down the readings 

Did:
- check the message rates to calculate the avg delay (ros2 topics)

| Where | Command | What to expect |
| :--- | :--- | :--- |
| LOQ | `ros2 topic hz /joint_group_position_controller/joint_trajectory` | About 200: the Pi's orders to the 12 motors |
| Pi | `ros2 topic hz /imu/data` | 70-100: the tilt sensor. Lower when Gazebo's RTF is low |
| Pi | `ros2 topic hz /odom` | 25-50: the position estimate. Lower when the RTF is low |

- ran the walk test for 60 seconds to calculate the avg temperature, processor speeds and memory usage on the pi. 

Result:

| What | Goal | Mine |
| :--- | :--- | :--- |
| Average delay (ping, cable) | under 20 ms | 1.9 ms |
| Worst delay (ping, cable) | | 3.6 ms |
| Joint orders on the LOQ | about 200 Hz | 200 Hz |
| Pi processor, average of the 4 cores | under 50% | 33% |
| Pi memory used | under 2.5 GB | about 0.5 GB |
| Pi temperature | under 80 °C | 55 °C at most |

Next: connect the controller and control the bot with the gamepad

---

## 2026-12-28 - Phase 2 - Controlling with gamepad  

Goal: to control the sim with the controller 
Expected: it runs without any errors and moves as per the input provided by the controller

Did: 
- connected Evofox Elite X2 controller via usb and set it to Xbox mode
- tested whether the x, y, z controls are being registered with the following data

| Hold LB and... | Number that changes | Robot |
| :--- | :--- | :--- |
| Left stick up / down | linear `x`: 0.2 / -0.2 | Walks forward / backward |
| Left stick left / right | linear `y`: 0.1 / -0.1 | Walks sideways left / right |
| Right stick left / right | angular `z`: 0.5 / -0.5 | Turns left / right |
| Let go of LB | Everything 0 | Stops |

- order of running it:

| Order | Terminal | Command | What you must see |
| :--- | :--- | :--- | :--- |
| 1 | **Pi 1** | `bash ~/spot_ws/src/spotmicro/tools/link.sh` | `Link started` |
| 2 | **LOQ 1** | `bash ~/spot_ws/src/spotmicro/tools/link.sh 10.42.0.2` | `Found it. Laptop and Pi are linked` |
| 3 | **LOQ 2** | `ros2 launch spotmicro_sim sim.launch.py` | Gazebo opens and the robot stands |
| 4 | **Pi 2** | `ros2 launch spotmicro_sim gamepad.launch.py` | No red errors |
| 5 | **Pi 3** | `ros2 launch spotmicro_sim brain.launch.py` | The robot sinks about 1 cm |


Observation until phase 2:

The LOQ is the robot's body. Gazebo runs there, so the robot, its 12 motors
and the floor are all on the LOQ. It doesn't decide how to walk.

The Pi is the brain. When I push the stick on my gamepad, the Pi turns that
into angles for all 12 joints. It also works out where the robot is.

They talk through the Zenoh link, over an Ethernet cable. The Pi sends the
joint angles about 200 times a second. The LOQ sends back the joint positions,
the tilt, which feet touch the ground, and Gazebo's clock. A message takes
about 2 ms to go there and back.

On the real robot the Pi keeps the same job, and real servos replace Gazebo.

Result: phase 2 completed. simulation part is completed
Next: moving on to the hardware part 
