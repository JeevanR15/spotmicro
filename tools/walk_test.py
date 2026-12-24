#!/usr/bin/env python3
"""Drive the simulated robot and measure how well it walks.

Start the simulation first and wait until the robot stands. Then:
    python3 tools/walk_test.py                  # forward 0.2 m/s for 10 seconds
    python3 tools/walk_test.py --x 0 --turn 0.5 # turn left on the spot
    python3 tools/walk_test.py --x 0 --y 0.1    # walk left

Times are simulation seconds, so a slow computer gives the same result, only later.
The position comes from Gazebo itself (/odom/ground_truth), so it is exact.
"""
import argparse
import math
import sys
import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

FELL_TILT = 45.0  # degrees


def main():
    ap = argparse.ArgumentParser(description="Drive the robot and measure how well it walks")
    ap.add_argument("--x", type=float, default=0.2, help="forward speed, m/s")
    ap.add_argument("--y", type=float, default=0.0, help="sideways speed, m/s (left is +)")
    ap.add_argument("--turn", type=float, default=0.0, help="turning speed, rad/s (left is +)")
    ap.add_argument("--seconds", type=float, default=10.0, help="how long to walk")
    a = ap.parse_args()

    rclpy.init()
    node = rclpy.create_node("walk_test")
    now = {}

    def on_odom(msg):
        p, q = msg.pose.pose.position, msg.pose.pose.orientation
        now["t"] = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        now["pos"] = (p.x, p.y, p.z)
        now["roll"] = math.degrees(math.atan2(2 * (q.w * q.x + q.y * q.z), 1 - 2 * (q.x**2 + q.y**2)))
        now["pitch"] = math.degrees(math.asin(max(-1.0, min(1.0, 2 * (q.w * q.y - q.z * q.x)))))
        now["yaw"] = math.degrees(math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y**2 + q.z**2)))
        now["tilt"] = max(now.get("tilt", 0.0), abs(now["roll"]), abs(now["pitch"]))
        if "last_yaw" in now:  # add up small turns, so more than half a turn is counted right
            now["turned"] += (now["yaw"] - now["last_yaw"] + 180) % 360 - 180
        now["last_yaw"] = now["yaw"]
        now.setdefault("turned", 0.0)

    node.create_subscription(Odometry, "/odom/ground_truth", on_odom, 10)
    pub = node.create_publisher(Twist, "/cmd_vel", 10)

    def drive(x, y, turn, seconds):
        msg = Twist()
        msg.linear.x, msg.linear.y, msg.angular.z = x, y, turn
        start, wall = now["t"], time.time()
        while now["t"] - start < seconds:
            if time.time() - wall > seconds * 10 + 10:
                sys.exit("Gazebo stopped or is far too slow. Restart the simulation.")
            pub.publish(msg)
            until = time.time() + 0.05
            while time.time() < until:
                rclpy.spin_once(node, timeout_sec=0.02)
        return (now["t"] - start) / (time.time() - wall)

    wall = time.time()
    while "t" not in now:
        if time.time() - wall > 15:
            sys.exit("No position from Gazebo. Is the simulation running?")
        rclpy.spin_once(node, timeout_sec=0.1)

    x0, y0, z0 = now["pos"]
    yaw0, start_tilt = math.radians(now["yaw"]), max(abs(now["roll"]), abs(now["pitch"]))
    now["tilt"], now["turned"] = 0.0, 0.0
    try:
        rtf = drive(a.x, a.y, a.turn, a.seconds)
        x1, y1, z1 = now["pos"]
        tilt, turned = now["tilt"], now["turned"]
        drive(0.0, 0.0, 0.0, 1.0)
    finally:
        pub.publish(Twist())  # never leave it walking

    dx, dy = x1 - x0, y1 - y0
    forward = dx * math.cos(yaw0) + dy * math.sin(yaw0)
    left = -dx * math.sin(yaw0) + dy * math.cos(yaw0)
    print(f"asked for   x {a.x} m/s, y {a.y} m/s, turn {a.turn} rad/s for {a.seconds:g} s")
    print(f"forward     {forward:+.2f} m  (perfect without turning: {a.x * a.seconds:+.2f})")
    print(f"left        {left:+.2f} m  (perfect without turning: {a.y * a.seconds:+.2f})")
    print(f"turned      {turned:+.0f} deg  (perfect: {math.degrees(a.turn * a.seconds):+.0f})")
    print(f"worst tilt  {tilt:.1f} deg  (before walking: {start_tilt:.1f})")
    print(f"height      {z0:.3f} m before, {z1:.3f} m at the end")
    print(f"speed of the simulation (RTF)  {rtf:.2f}")
    fell = tilt > FELL_TILT or z1 < z0 * 0.6
    print("result      " + ("FELL OVER" if fell else "stayed up"))
    return 1 if fell else 0


if __name__ == "__main__":
    sys.exit(main())
