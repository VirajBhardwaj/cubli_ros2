"""Stage 3, yours to write: spin one motor at a time.

Publish std_msgs/Float64 (duty, -1 to 1) on /cubli/motor_x/cmd, /cubli/motor_y/cmd, /cubli/motor_z/cmd.
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class MotorTest(Node):
    def __init__(self):
        super().__init__('motor_test')
        # TODO 1: make one publisher per motor with self.create_publisher(Float64, topic, 10)
        # TODO 2: make a timer that calls self.on_timer 50 times a second
        #         (the sim stops a motor if it hears nothing for 0.5 s)

    def on_timer(self):
        # TODO 3: spin motor_x for 2 s, then motor_y, then motor_z, at duty 0.3
        pass


def main():
    rclpy.init()
    try:
        rclpy.spin(MotorTest())
    except KeyboardInterrupt:
        pass
