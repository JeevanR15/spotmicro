#!/usr/bin/env python3
"""Walk for 2 minutes without stopping, in every direction, then stand for 6 seconds.

Start the simulation first and wait until the robot stands. Then:
    python3 tools/two_min.py

Prints the worst tilt of each part and whether the robot fell. Times are simulation seconds.
The position comes from Gazebo itself (/odom/ground_truth). It always sends zero speed at the end.
"""
import math, sys, time
import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
rclpy.init(); n = rclpy.create_node("two_min"); h = []
def cb(m):
    p, q = m.pose.pose.position, m.pose.pose.orientation
    r = math.degrees(math.atan2(2*(q.w*q.x+q.y*q.z), 1-2*(q.x**2+q.y**2)))
    pi = math.degrees(math.asin(max(-1, min(1, 2*(q.w*q.y-q.z*q.x)))))
    h.append((m.header.stamp.sec+m.header.stamp.nanosec/1e9, p.z, max(abs(r), abs(pi))))
n.create_subscription(Odometry, "/odom/ground_truth", cb, 10); pub = n.create_publisher(Twist, "/cmd_vel", 10)
w = time.time()
while not h:
    if time.time()-w > 15: sys.exit("no data")
    rclpy.spin_once(n, timeout_sec=0.1)
z0, t0, w0 = h[-1][1], h[-1][0], time.time()
parts = [("forward 0.2", .2, 0, 0, 20), ("turn left", 0, 0, .5, 12), ("forward 0.3", .3, 0, 0, 15), ("turn right", 0, 0, -.5, 12), ("sideways left", 0, .1, 0, 12),
         ("sideways right", 0, -.1, 0, 12), ("backward 0.2", -.2, 0, 0, 15), ("forward + left", .2, 0, .5, 11), ("forward + right", .2, 0, -.5, 11), ("stop", 0, 0, 0, 6)]
fell = False
try:
    for name, x, y, t, s in parts:
        m = Twist(); m.linear.x, m.linear.y, m.angular.z = float(x), float(y), float(t); a = h[-1][0]; i = len(h); wall = time.time()
        while h[-1][0]-a < s and time.time()-wall < s*8+10:
            pub.publish(m); u = time.time()+0.05
            while time.time() < u: rclpy.spin_once(n, timeout_sec=0.02)
        seg = h[i:]; fell = fell or max(v[2] for v in seg) > 45 or seg[-1][1] < z0*0.6
        print(f"{name:16} worst tilt {max(v[2] for v in seg):5.1f}   at end: tilt {seg[-1][2]:.1f} height {seg[-1][1]:.3f}", flush=True)
        if fell: break
finally: pub.publish(Twist())
print(f"total {h[-1][0]-t0:.0f} s simulated, speed {(h[-1][0]-t0)/(time.time()-w0):.2f}, result {'FELL OVER' if fell else 'stayed up'}")
