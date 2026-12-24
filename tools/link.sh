#!/bin/bash
# Start the Zenoh link between the laptop and the Raspberry Pi. Leave it running in its own terminal.
#
#   On the Pi:      bash tools/link.sh
#   On the laptop:  bash tools/link.sh <pi-ip>        for example: bash tools/link.sh 192.168.1.23
#
# Start it on the Pi first. If Wi-Fi drops, the link reconnects by itself.
PI_IP=$1
export RMW_IMPLEMENTATION=rmw_zenoh_cpp
unset ZENOH_CONFIG_OVERRIDE   # forget settings left over from earlier tests

if [ -z "$ROS_DISTRO" ]; then
    echo "ROS 2 isn't loaded here. Open a new terminal and try again."
    exit 1
fi
if (exec 3<>/dev/tcp/127.0.0.1/7447) 2>/dev/null; then
    echo "The link is already running on this computer, in another terminal. You only need one."
    exit 1
fi

if [ -n "$PI_IP" ]; then
    echo "Looking for the Pi at $PI_IP ..."
    if command -v ping > /dev/null && ! ping -c 1 -W 3 "$PI_IP" > /dev/null; then
        echo "No answer. Check the address (run 'hostname -I' on the Pi) and that both are on the same network."
        exit 1
    fi
    if ! timeout 4 bash -c "exec 3<>/dev/tcp/$PI_IP/7447" 2>/dev/null; then
        echo "The Pi is there, but its link isn't running. Start it on the Pi first: bash tools/link.sh"
        exit 1
    fi
    echo "Found it. Laptop and Pi are linked. Leave this terminal open."
    export ZENOH_CONFIG_OVERRIDE="connect/endpoints=[\"tcp/$PI_IP:7447\"]"
else
    echo "Link started. Leave this terminal open."
fi
exec ros2 run rmw_zenoh_cpp rmw_zenohd
