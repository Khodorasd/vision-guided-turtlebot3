# Vision-Guided TurtleBot3 (ROS 2 + OpenCV)

A ROS 2 node that lets a **TurtleBot3 Waffle Pi find and drive to a red marker using only its camera**.
The robot looks at each camera frame, finds the red object with OpenCV, turns until the marker is in the centre, drives forward, and stops when it is close.

> MSc Artificial Intelligence project, module *Advanced Robotics, Automation and Computer Vision* (BSBI, 2026).
> Built and tested in Gazebo on [The Construct](https://app.theconstruct.ai/) (ROS 2 Humble).

## How it works

Perception → decision → action, all inside one node (`target_follower`):

1. **Perception**: subscribe to `/camera/image_raw`, convert with `cv_bridge`, change BGR → HSV.
2. **Red detection**: red sits at both ends of the hue range, so two masks are combined (H 0–10 and 170–180), then erode + dilate to remove noise.
3. **Target position**: take the biggest red contour (ignore anything under 500 px) and find its centre with image moments.
4. **Decision and action**: publish a `Twist` on `/cmd_vel`:

| Situation | Action |
|---|---|
| Marker inside the ±60 px centre zone | drive forward (0.25 m/s) |
| Marker on the left | rotate left (0.35 rad/s) |
| Marker on the right | rotate right (−0.35 rad/s) |
| Red area > 90,000 px (very close) | stop |
| No marker / only a small red area | rotate slowly to search (0.2 rad/s) |

## Topics

| Topic | Type | Direction |
|---|---|---|
| `/camera/image_raw` | `sensor_msgs/Image` | subscribed |
| `/cmd_vel` | `geometry_msgs/Twist` | published |

## Package layout

```
├── package.xml
├── setup.py / setup.cfg
├── resource/task2_vision_nav
├── models/red_marker/model.sdf      # static red box (0.4 × 0.4 × 0.8 m) for Gazebo
└── task2_vision_nav/
    └── target_follower.py           # the node
```

## Run it (ROS 2 Humble)

```bash
# 1. Get the package into your workspace
cd ~/ros2_ws/src
git clone https://github.com/Khodorasd/vision-guided-turtlebot3.git

# 2. Build
cd ~/ros2_ws
colcon build --packages-select task2_vision_nav
source install/setup.bash

# 3. Start Gazebo with the Waffle Pi (it has the RGB camera)
export TURTLEBOT3_MODEL=waffle_pi
ros2 launch turtlebot3_gazebo empty_world.launch.py

# 4. In a new terminal: add the red marker 1.5 m in front of the robot
ros2 run gazebo_ros spawn_entity.py -entity red_marker \
  -file ~/ros2_ws/src/vision-guided-turtlebot3/models/red_marker/model.sdf -x 1.5 -y 0.0 -z 0.4

# 5. In a new terminal: start the follower
ros2 run task2_vision_nav target_follower
```

Move the marker left or right (change `-y`) to see the robot turn first and then drive to it.

## Tests

| Marker position | Expected | Result |
|---|---|---|
| Centre | drive forward, stop when close | ✅ Pass |
| Left | rotate left → centre → forward → stop | ✅ Pass |
| Right | rotate right → centre → forward → stop | ✅ Pass |

Example log: `Target on left: rotating left` → `Target centred: moving forward` → `Target reached: stopping`

## Problems I hit

- **NumPy 2 vs cv_bridge**: the node crashed at first with a segmentation fault, because `cv_bridge`/OpenCV on Humble are built for NumPy 1. Installing NumPy 1 (`pip install "numpy<2"`) fixed it.
- **Red is split in HSV**, so one range was not enough. Two masks fixed it.
- **Overshooting**: the 60 px dead zone stops the robot from turning left and right again and again.

## Next steps

- Use an RGB-D camera to measure the real distance instead of the blob size
- A PID controller for smoother turning
- A YOLO detector for more object types
- Obstacle avoidance + SLAM for bigger spaces

## Tech

ROS 2 Humble · Python (rclpy) · OpenCV · cv_bridge · NumPy · Gazebo · TurtleBot3 Waffle Pi · The Construct

## Author

**Khodor Assaad**, MSc Artificial Intelligence (Robotics), Berlin
[GitHub](https://github.com/Khodorasd) · [LinkedIn](https://www.linkedin.com/in/khodor-assaad-)
