"""Stage 4, yours to write: turn raw IMU numbers into one tilt angle for edge balancing.

Listen:  /imu/data_raw            sensor_msgs/Imu, in the IMU's own tilted frame
Publish: /cubli/tilt              std_msgs/Float64, rad, 0 = balanced on the edge
         /cubli/tilt_rate         std_msgs/Float64, rad/s
"""
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from std_msgs.msg import Float64

# The IMU sits on a slanted tray. This turns an IMU-frame vector into a cube-frame vector:
#     v_cube = R_CUBE_IMU @ v_imu
# It comes from the imu_mount joint in cubli.urdf.
R_CUBE_IMU = np.array([
    [ 0.816497,  0.000000,  0.577350],
    [-0.408248,  0.707107,  0.577350],
    [-0.408248, -0.707107,  0.577350],
])


class TiltEstimator(Node):
    def __init__(self):
        super().__init__('tilt_estimator')
        # TODO 1: subscribe to the IMU, and make the two publishers

    def on_imu(self, msg):
        # TODO 2: rotate gyro and accel into the cube frame with R_CUBE_IMU
        # TODO 3: tilt from the accelerometer: angle of (ax, ay) with np.arctan2, minus the 45 deg of
        #         perfect balance. Check its sign: it must grow when the gyro's z rate is positive.
        # TODO 4: tilt rate is the gyro's z value
        # TODO 5: blend both with a complementary filter:
        #         tilt = 0.98 * (tilt + rate * dt) + 0.02 * accel_tilt
        # TODO 6: publish tilt and rate
        pass


def main():
    rclpy.init()
    try:
        rclpy.spin(TiltEstimator())
    except KeyboardInterrupt:
        pass
