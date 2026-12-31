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
        self.sub_imu = self.create_subscription(Imu, '/imu/data_raw', self.on_imu, 10)
        self.pub_tilt = self.create_publisher(Float64, '/cubli/tilt', 10)
        self.pub_tilt_rate = self.create_publisher(Float64, '/cubli/tilt_rate', 10)
        self.tilt = 0.0

        # Gyro bias: the small wrong rate the gyro shows even when the cube is still.
        self.bias = 0.0       # the average error, subtracted from every reading
        self.bias_sum = 0.0   # total of the readings so far
        self.count = 0        # how many readings are in that total


    def on_imu(self, msg):
        a = msg.linear_acceleration
        accel = R_CUBE_IMU @ np.array([a.x, a.y, a.z])

        g = msg.angular_velocity
        gyro = R_CUBE_IMU @ np.array([g.x, g.y, g.z])

        
        accel_tilt = np.pi/4 - np.arctan2(accel[1], accel[0])
        rate = gyro[2]

        # The first 400 readings (2 s at 200 Hz) come while the cube is held still, so the
        # true rate is 0 and whatever the gyro shows is its error. Average them.
        if self.count < 400:
            self.bias_sum += rate                    # add this reading to the total
            self.count += 1
            self.bias = self.bias_sum / self.count   # average = total / how many

        rate = rate - self.bias   # remove the error before the rate is used below
        
        dt = 0.005  # 200 Hz: seconds between two IMU readings
        self.tilt = 0.98 * (self.tilt + rate * dt) + 0.02 * accel_tilt
        self.get_logger().info(f'filtered tilt {self.tilt:.3f}', throttle_duration_sec=0.5)
        self.pub_tilt.publish(Float64(data=self.tilt))
        self.pub_tilt_rate.publish(Float64(data=rate))
                


def main():
    rclpy.init()
    try:
        rclpy.spin(TiltEstimator())
    except KeyboardInterrupt:
        pass
