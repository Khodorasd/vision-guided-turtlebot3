import cv2
import numpy as np

import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge


class TargetFollower(Node):
    def __init__(self):
        super().__init__('target_follower')

        self.bridge = CvBridge()

        self.image_subscriber = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )

        self.velocity_publisher = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        self.get_logger().info('Target follower node started.')
        self.get_logger().info('Looking for red marker using camera image...')

    def image_callback(self, msg):
        # Convert ROS image message into OpenCV image
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        height, width, _ = frame.shape
        image_center_x = width // 2

        # Convert image from BGR to HSV colour space
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Red colour appears in two HSV ranges
        lower_red_1 = np.array([0, 120, 70])
        upper_red_1 = np.array([10, 255, 255])

        lower_red_2 = np.array([170, 120, 70])
        upper_red_2 = np.array([180, 255, 255])

        mask_1 = cv2.inRange(hsv, lower_red_1, upper_red_1)
        mask_2 = cv2.inRange(hsv, lower_red_2, upper_red_2)
        mask = mask_1 + mask_2

        # Remove small noise from the mask
        mask = cv2.erode(mask, None, iterations=2)
        mask = cv2.dilate(mask, None, iterations=2)

        # Find red object contours
        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        twist = Twist()

        if len(contours) > 0:
            # Pick the biggest red object
            largest_contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest_contour)

            if area > 500:
                moments = cv2.moments(largest_contour)

                if moments['m00'] != 0:
                    object_center_x = int(moments['m10'] / moments['m00'])
                    error_x = image_center_x - object_center_x

                    # If object is nearly centred, move forward
                    if abs(error_x) < 60:
                        twist.linear.x = 0.25
                        twist.angular.z = 0.0
                        self.get_logger().info('Target centred: moving forward')

                    # If object is on the left, rotate left
                    elif error_x > 60:
                        twist.linear.x = 0.0
                        twist.angular.z = 0.35
                        self.get_logger().info('Target on left: rotating left')

                    # If object is on the right, rotate right
                    else:
                        twist.linear.x = 0.0
                        twist.angular.z = -0.35
                        self.get_logger().info('Target on right: rotating right')

                    # Stop if the robot is very close to the marker
                    if area > 90000:
                        twist.linear.x = 0.0
                        twist.angular.z = 0.0
                        self.get_logger().info('Target reached: stopping')

                else:
                    twist.angular.z = 0.2

            else:
                # Red object too small/noisy, search slowly
                twist.linear.x = 0.0
                twist.angular.z = 0.2
                self.get_logger().info('Small red area only: searching')

        else:
            # No red object detected, rotate slowly to search
            twist.linear.x = 0.0
            twist.angular.z = 0.2
            self.get_logger().info('No target detected: searching')

        self.velocity_publisher.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = TargetFollower()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    stop_msg = Twist()
    node.velocity_publisher.publish(stop_msg)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
