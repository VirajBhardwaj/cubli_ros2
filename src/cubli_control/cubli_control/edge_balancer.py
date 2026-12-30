"""Stage 5, yours to write: keep the cube on its edge using motor_z.

Listen:  /cubli/tilt, /cubli/tilt_rate    std_msgs/Float64
         /joint_states                    sensor_msgs/JointState, velocity of 'wheel_z_spin'
Publish: /cubli/motor_z/cmd               std_msgs/Float64, duty -1 to 1
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64

K_TILT = 25.0      # duty per rad: pushes back against the lean
K_RATE = 3.0      # duty per rad/s: calms the swinging
K_WHEEL = 0.006     # duty per rad/s of wheel speed: stops the wheel from running to top speed


class EdgeBalancer(Node):
    def __init__(self):
        super().__init__('edge_balancer')
        self.tilt = 0.0
        self.tilt_rate = 0.0
        self.wheel_speed = 0.0

        self.sub_tilt = self.create_subscription(Float64, '/cubli/tilt',self.on_tilt, 10)
        self.sub_tilt_rate = self.create_subscription(Float64, '/cubli/tilt_rate', self.on_tilt_rate, 10)
        self.sub_joint_states = self.create_subscription(JointState, '/joint_states', self.on_joint_states, 10)

        self.pub_motor_z = self.create_publisher(Float64, '/cubli/motor_z/cmd', 10)

        self.timer = self.create_timer(0.005, self.control)  # 200 Hz
        
        
    def on_tilt(self, msg):
        self.tilt = msg.data

    def on_tilt_rate(self, msg):
        self.tilt_rate = msg.data

    def on_joint_states(self, msg):
        idx = msg.name.index('wheel_z_spin')
        self.wheel_speed = msg.velocity[idx]

    def control(self):

        duty = K_TILT * self.tilt + K_RATE * self.tilt_rate + K_WHEEL * self.wheel_speed
        duty = max(min(duty, 1.0), -1.0)  # clip duty to -1..1

        if abs(self.tilt) > 0.35:
            duty = 0.0

        msg = Float64()
        msg.data = duty
        self.pub_motor_z.publish(msg)

        self.get_logger().info(f'tilt {self.tilt:.3f}  rate {self.tilt_rate:.3f}  wheel {self.wheel_speed:.1f}  duty {duty:.3f}', throttle_duration_sec=0.5)


def main():
    rclpy.init()
    try:
        rclpy.spin(EdgeBalancer())
    except KeyboardInterrupt:
        pass
