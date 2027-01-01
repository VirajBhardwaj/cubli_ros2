import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Vector3
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64


K_TILT = 25.0
K_RATE = 3.0
K_WHEEL = 0.006


class CornerBalancer(Node):
    def __init__(self):
        super().__init__('corner_balancer')
        self.tilt = np.zeros(3)
        self.rate = np.zeros(3)
        self.wheel_speed = np.zeros(3)

        self.create_subscription(Vector3, '/cubli/corner_tilt', self.on_tilt, 10)
        self.create_subscription(Vector3, '/cubli/corner_tilt_rate', self.on_rate, 10)
        self.create_subscription(JointState, '/joint_states', self.on_joint_states, 10)

        self.pub_motors = [self.create_publisher(Float64, f'/cubli/motor_{axis}/cmd', 10) for axis in ['x', 'y', 'z']]
        self.create_timer(0.005, self.control)  # 200 Hz

    def on_tilt(self, msg):
        self.tilt = np.array([msg.x, msg.y, msg.z])

    def on_rate(self, msg):
        self.rate = np.array([msg.x, msg.y, msg.z])

    def on_joint_states(self, msg):
        self.wheel_speed = np.array(msg.velocity)

    def control(self):
        duty = K_TILT * self.tilt + K_RATE * self.rate + K_WHEEL * self.wheel_speed
        duty = np.clip(duty, -1.0, 1.0)

        if np.any(np.abs(self.tilt) > 0.35):
            duty = np.zeros(3)

        for pub, d in zip(self.pub_motors, duty):
            msg = Float64()
            msg.data = d
            pub.publish(msg)

        self.get_logger().info(f'tilt {np.round(self.tilt, 3)}  duty {np.round(duty, 2)}', throttle_duration_sec=0.5)


def main():
    rclpy.init()
    try:
        rclpy.spin(CornerBalancer())
    except KeyboardInterrupt:
        pass