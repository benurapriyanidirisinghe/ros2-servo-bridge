#!/usr/bin/env python3

import time
import serial

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int16


class PicoServoSubscriber(Node):
    def __init__(self):
        super().__init__('pico_servo_sub')

        self.declare_parameter('serial_port', '/dev/ttyACM0')
        self.declare_parameter('baudrate', 115200)
        self.declare_parameter('min_angle', 0)
        self.declare_parameter('max_angle', 180)

        self.serial_port = self.get_parameter('serial_port').value
        self.baudrate = self.get_parameter('baudrate').value
        self.min_angle = self.get_parameter('min_angle').value
        self.max_angle = self.get_parameter('max_angle').value

        self.get_logger().info(f'Opening Pico serial port: {self.serial_port}')

        self.serial_connection = serial.Serial(
            self.serial_port,
            self.baudrate,
            timeout=0.1
        )

        time.sleep(2.0)

        self.subscription = self.create_subscription(
            Int16,
            '/servo_angle',
            self.angle_callback,
            10
        )

        self.last_angle = None

    def angle_callback(self, msg):
        angle = int(msg.data)
        angle = max(self.min_angle, min(self.max_angle, angle))

        if angle == self.last_angle:
            return

        command = f'{angle}\n'.encode('utf-8')
        self.serial_connection.write(command)

        self.get_logger().info(f'Sent angle to Pico: {angle}')
        self.last_angle = angle

    def destroy_node(self):
        try:
            if self.serial_connection and self.serial_connection.is_open:
                self.serial_connection.close()
        except Exception:
            pass

        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)

    node = PicoServoSubscriber()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
