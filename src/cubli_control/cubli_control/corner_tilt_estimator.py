import numpy as np
from cubli_control.tilt_estimator import R_CUBE_IMU
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Vector3
BALANCED = np.array([0.577350, 0.577350, 0.577350])
 
class CornerTiltEstimator(Node):
    def __init__(self):
        super().__init__('corner_tilt_estimator')
        self.create_subscription(Imu, '/imu/data_raw', self.on_imu, 10)
        # Vector3 carries three numbers (x, y, z), one per wheel
        self.pub_tilt = self.create_publisher(Vector3, '/cubli/corner_tilt', 10)
        self.pub_rate = self.create_publisher(Vector3, '/cubli/corner_tilt_rate', 10)
        self.tilt = np.zeros(3)
        self.bias = np.zeros(3)
        self.bias_sum = np.zeros(3)
        self.count = 0
 
    def on_imu(self, msg):
        a = msg.linear_acceleration
        g = msg.angular_velocity
        accel = R_CUBE_IMU @ np.array([a.x, a.y, a.z])
        gyro = R_CUBE_IMU @ np.array([g.x, g.y, g.z])
        rate = gyro
 
        up = accel / np.linalg.norm(accel)
        dt = 0.005  # 200 Hz: seconds between two IMU readings
        accel_tilt = np.cross(up, BALANCED)
        if self.count < 400:
            self.bias_sum += rate
            self.count += 1
            self.bias = self.bias_sum / self.count
 
        rate = rate - self.bias
        self.tilt = 0.98*(self.tilt+ dt*rate) + 0.02*accel_tilt
 
        self.pub_tilt.publish(Vector3(x=self.tilt[0], y=self.tilt[1], z=self.tilt[2]))
        self.pub_rate.publish(Vector3(x=rate[0], y=rate[1], z=rate[2]))
 
        self.get_logger().info(f'raw {np.round(accel_tilt, 3)}  tilt {np.round(self.tilt, 3)}  rate {np.round(rate, 3)}',throttle_duration_sec=0.5)
 
def main():
    rclpy.init()
    try:
        rclpy.spin(CornerTiltEstimator())
    except KeyboardInterrupt:
        pass
 