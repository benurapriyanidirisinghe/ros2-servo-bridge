#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int16

import pygame


class JoystickServoPublisher(Node):
    def __init__(self):
        super().__init__('joystick_servo_pub')

        self.declare_parameter('axis_index', 0)
        self.declare_parameter('publish_rate_hz', 30.0)
        self.declare_parameter('deadband', 0.03)
        self.declare_parameter('invert_axis', False)

        self.axis_index = self.get_parameter('axis_index').value
        self.deadband = self.get_parameter('deadband').value
        self.invert_axis = self.get_parameter('invert_axis').value

        self.publisher = self.create_publisher(Int16, '/servo_angle', 10)

        pygame.init()
        pygame.joystick.init()

        if pygame.joystick.get_count() == 0:
            raise RuntimeError('No joystick/controller detected')

        self.joystick = pygame.joystick.Joystick(0)
        self.joystick.init()

        self.get_logger().info(f'Using controller: {self.joystick.get_name()}')
        self.get_logger().info(f'Using axis index: {self.axis_index}')

        timer_period = 1.0 / float(self.get_parameter('publish_rate_hz').value)
        self.timer = self.create_timer(timer_period, self.timer_callback)

        self.last_angle = None

    def axis_to_angle(self, axis_value):
        """
        Convert joystick axis range [-1.0, 1.0] to servo angle [0, 180].
        """
        if abs(axis_value) < self.deadband:
            axis_value = 0.0

        if self.invert_axis:
            axis_value = -axis_value

        angle = int((axis_value + 1.0) * 90.0)
        angle = max(0, min(180, angle))
        return angle

    def timer_callback(self):
        pygame.event.pump()

        axis_value = self.joystick.get_axis(self.axis_index)
        angle = self.axis_to_angle(axis_value)

        msg = Int16()
        msg.data = angle
        self.publisher.publish(msg)

        if angle != self.last_angle:
            self.get_logger().info(f'Axis: {axis_value:.3f} -> Servo angle: {angle}')
            self.last_angle = angle


def main(args=None):
    rclpy.init(args=args)

    node = JoystickServoPublisher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()
    pygame.quit()


if __name__ == '__main__':
    main()
