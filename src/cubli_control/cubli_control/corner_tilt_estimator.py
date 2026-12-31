import numpy as np
from cubli_control.tilt_estimator import R_CUBE_IMU
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from std_msgs.msg import Float64
BALANCED = np.array([0.577350, 0.577350, 0.577350])

class CornerTiltEstimator(Node):
    def __init__(self):
        super().__init__('corner_tilt_estimator')
        self.create_subscription(Imu, '/imu/data_raw', self.on_imu, 10)

    def on_imu(self, msg):
        a = msg.linear_acceleration
        g = msg.angular_velocity
        accel = R_CUBE_IMU @ np.array([a.x, a.y, a.z])
        gyro = R_CUBE_IMU @ np.array([g.x, g.y, g.z])

        up = accel / np.linalg.norm(accel)

        accel_tilt = np.cross(up, BALANCED)
        degrees = np.rad2deg(np.linalg.norm(accel_tilt))
        self.get_logger().info(f'accel tilt {accel_tilt:.3f} rad ({degrees:.1f} deg)', throttle_duration_sec=0.5)



def main():
    rclpy.init()
    try:
        rclpy.spin(CornerTiltEstimator())
    except KeyboardInterrupt:
        pass