"""The pretend world. MuJoCo works out the physics; this node dresses it up as real hardware.

Listens:   /cubli/motor_x/cmd, /cubli/motor_y/cmd, /cubli/motor_z/cmd   std_msgs/Float64, duty -1 to 1
Publishes: /imu/data_raw   sensor_msgs/Imu, gyro and accelerometer in the tilted 'imu' frame, 200 Hz
           /joint_states   wheel angles and speeds, 200 Hz
           TF world -> frame   the TRUE pose, for RViz only. A real cube cannot tell you this.
Services:  /cubli/reset    puts the cube back in its start pose, held as if by your hand
           /cubli/release  lets go
While the cube is held on its edge or corner the motors are switched off, so your controller cannot
spin the wheels up before the start. In the flat pose nothing is held and the motors are always on.
"""
import os
import mujoco
import numpy as np
import rclpy
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import TransformStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Imu, JointState
from std_msgs.msg import Float64
from std_srvs.srv import Trigger
from tf2_ros import TransformBroadcaster

RATE = 200.0          # Hz, sensors and motor updates
CMD_TIMEOUT = 0.5     # s, a motor stops if its commands stop arriving
HALF = 0.076          # m, half the cube's side
GYRO_NOISE, GYRO_BIAS, ACCEL_NOISE = 0.002, 0.02, 0.05   # rad/s, rad/s, m/s^2 (estimates)
AXES = 'xyz'


class CubliSim(Node):
    def __init__(self):
        super().__init__('cubli_sim')
        self.pose = self.declare_parameter('pose', 'edge').value
        self.start_tilt = np.deg2rad(self.declare_parameter('start_tilt_deg', 2.0).value)
        self.noise = self.declare_parameter('noise', False).value
        if self.pose not in ('flat', 'edge', 'corner'):
            raise ValueError(f"pose must be flat, edge or corner, not '{self.pose}'")

        path = os.path.join(get_package_share_directory('cubli_description'), 'mujoco', 'cubli.xml')
        spec = mujoco.MjSpec.from_file(path)
        # The "hand": a weld between world and cube that release() switches off.
        spec.add_equality(name='hand', type=mujoco.mjtEq.mjEQ_WELD, objtype=mujoco.mjtObj.mjOBJ_BODY,
                          name1='world', name2='frame', solref=[0.004, 1])
        self.model = spec.compile()
        self.data = mujoco.MjData(self.model)
        self.rng = np.random.default_rng()
        self.gyro_bias = self.rng.uniform(-GYRO_BIAS, GYRO_BIAS, 3) if self.noise else np.zeros(3)

        self.cmd = np.zeros(3)
        self.cmd_time = [None] * 3
        self.reset_cube()

        self.imu_pub = self.create_publisher(Imu, '/imu/data_raw', 10)
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.tf = TransformBroadcaster(self)
        for i, a in enumerate(AXES):
            self.create_subscription(Float64, f'/cubli/motor_{a}/cmd',
                                     lambda msg, i=i: self.on_cmd(i, msg.data), 10)
        self.create_service(Trigger, '/cubli/reset', self.on_reset)
        self.create_service(Trigger, '/cubli/release', self.on_release)
        self.create_timer(1.0 / RATE, self.tick)
        if self.pose == 'flat':
            self.get_logger().info('Cube is flat on the floor, motors are on.')
        else:
            self.get_logger().info(f'Holding the cube on its {self.pose}, motors off. Let go with: '
                                   'ros2 service call /cubli/release std_srvs/srv/Trigger')

    # ---------- commands and services ----------
    def on_cmd(self, i, duty):
        if not np.isfinite(duty):
            self.get_logger().warn(f'motor_{AXES[i]} got {duty}, ignored', throttle_duration_sec=1.0)
            return
        self.cmd[i] = np.clip(duty, -1.0, 1.0)
        self.cmd_time[i] = self.now()

    def on_reset(self, _, response):
        self.reset_cube()
        response.success, response.message = True, 'held in start pose'
        return response

    def on_release(self, _, response):
        self.data.eq_active[0] = 0
        response.success, response.message = True, 'let go'
        return response

    # ---------- physics ----------
    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def reset_cube(self):
        m, d = self.model, self.data
        mujoco.mj_resetDataKeyframe(m, d, m.key(self.pose).id)
        if self.pose != 'flat':
            # Tip the cube about the edge or corner that it stands on.
            R = np.zeros(9)
            mujoco.mju_quat2Mat(R, d.qpos[3:7])
            R = R.reshape(3, 3)
            foot = np.array([-HALF, -HALF, 0.0 if self.pose == 'edge' else -HALF])
            axis = R[:, 2] if self.pose == 'edge' else np.array([1.0, 0.0, 0.0])
            pivot = d.qpos[:3] + R @ foot
            tip, quat = np.zeros(4), np.zeros(4)
            mujoco.mju_axisAngle2Quat(tip, axis, self.start_tilt)
            mujoco.mju_mulQuat(quat, tip, d.qpos[3:7])
            mujoco.mju_quat2Mat(R := np.zeros(9), quat)
            d.qpos[:3] = pivot - R.reshape(3, 3) @ foot
            d.qpos[3:7] = quat
        m.eq_data[0, 0:3] = 0
        m.eq_data[0, 3:10] = d.qpos[:7]
        d.eq_active[0] = 0 if self.pose == 'flat' else 1
        self.cmd[:] = 0
        self.cmd_time = [None] * 3
        mujoco.mj_forward(m, d)
        self.start_wall, self.start_sim = self.now(), d.time

    def tick(self):
        now = self.now()
        for i in range(3):
            if self.cmd_time[i] is None or now - self.cmd_time[i] > CMD_TIMEOUT:
                self.cmd[i] = 0.0
        held = bool(self.data.eq_active[0])
        self.data.ctrl[:] = 0.0 if held else self.cmd

        # Step the physics until it has caught up with the wall clock.
        behind = (now - self.start_wall) - (self.data.time - self.start_sim)
        if behind > 0.1:      # the computer stalled: skip the gap rather than fast-forward
            self.start_wall += behind
            behind = 1.0 / RATE
        for _ in range(int(round(behind / self.model.opt.timestep))):
            mujoco.mj_step(self.model, self.data)
        self.publish()

    # ---------- what the hardware would report ----------
    def publish(self):
        d = self.data
        stamp = self.get_clock().now().to_msg()
        gyro, accel = d.sensor('gyro').data.copy(), d.sensor('accel').data.copy()
        if self.noise:
            gyro += self.gyro_bias + self.rng.normal(0, GYRO_NOISE, 3)
            accel += self.rng.normal(0, ACCEL_NOISE, 3)

        imu = Imu()
        imu.header.stamp, imu.header.frame_id = stamp, 'imu'
        v, a = imu.angular_velocity, imu.linear_acceleration
        v.x, v.y, v.z = map(float, gyro)
        a.x, a.y, a.z = map(float, accel)
        imu.orientation_covariance[0] = -1.0     # ROS2 convention for "no orientation given"
        self.imu_pub.publish(imu)

        js = JointState()
        js.header.stamp = stamp
        js.name = [f'wheel_{a}_spin' for a in AXES]
        js.position = [float(d.joint(n).qpos[0]) for n in js.name]
        js.velocity = [float(d.joint(n).qvel[0]) for n in js.name]
        self.joint_pub.publish(js)

        t = TransformStamped()
        t.header.stamp, t.header.frame_id, t.child_frame_id = stamp, 'world', 'frame'
        p, q = t.transform.translation, t.transform.rotation
        p.x, p.y, p.z = map(float, d.qpos[:3])
        q.w, q.x, q.y, q.z = map(float, d.qpos[3:7])
        self.tf.sendTransform(t)


def main():
    rclpy.init()
    try:
        rclpy.spin(CubliSim())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
