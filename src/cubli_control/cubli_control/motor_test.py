import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class MotorTest(Node):
    def __init__(self):
        super().__init__('motor_test')
        self.pub_x = self.create_publisher(Float64, '/cubli/motor_x/cmd', 10)
        self.pub_y = self.create_publisher(Float64, '/cubli/motor_y/cmd', 10)
        self.pub_z = self.create_publisher(Float64, '/cubli/motor_z/cmd', 10)
        self.create_timer(0.02, self.on_timer)  # 50 Hz timer
        self.count = 0

        
    def on_timer(self):
        # TODO 3: spin motor_x for 2 s, then motor_y, then motor_z, at duty 0.3
        if self.count < 100:  # 2 s at 50 Hz
            msg = Float64()
            msg.data = 0.3
            self.pub_x.publish(msg)
        elif self.count < 200:
            msg = Float64()
            msg.data = 0.3
            self.pub_y.publish(msg)
        elif self.count < 300:
            msg = Float64()
            msg.data = 0.3
            self.pub_z.publish(msg)
        else:
            msg = Float64()
            msg.data = 0.0
            self.pub_x.publish(msg)
            self.pub_y.publish(msg)
            self.pub_z.publish(msg)
        self.count += 1


def main():
    rclpy.init()
    try:
        rclpy.spin(MotorTest())
    except KeyboardInterrupt:
        pass
