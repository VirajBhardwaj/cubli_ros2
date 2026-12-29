"""A finished example to copy from. It listens to the IMU and prints it twice a second."""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu


class ExampleListener(Node):
    def __init__(self):
        super().__init__('example_listener')            # the node's name
        self.latest = None
        # message type, topic, function to call for each message, queue size
        self.create_subscription(Imu, '/imu/data_raw', self.on_imu, 10)
        self.create_timer(0.5, self.on_timer)           # call on_timer every 0.5 s

    def on_imu(self, msg):
        self.latest = msg

    def on_timer(self):
        if self.latest is None:
            self.get_logger().info('no IMU data yet, is the sim running?')
            return
        g, a = self.latest.angular_velocity, self.latest.linear_acceleration
        self.get_logger().info(f'gyro {g.x:+.2f} {g.y:+.2f} {g.z:+.2f} rad/s   '
                               f'accel {a.x:+.2f} {a.y:+.2f} {a.z:+.2f} m/s^2')


def main():
    rclpy.init()
    try:
        rclpy.spin(ExampleListener())                   # wait for messages until Ctrl+C
    except KeyboardInterrupt:
        pass
