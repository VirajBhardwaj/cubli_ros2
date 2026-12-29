"""Starts everything except your code: physics, robot_state_publisher and RViz.

ros2 launch cubli_sim sim.launch.py pose:=edge start_tilt_deg:=2.0 noise:=false rviz:=true
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory('cubli_description')
    with open(os.path.join(share, 'urdf', 'cubli.urdf')) as f:
        urdf = f.read()

    def arg(name, kind):
        return ParameterValue(LaunchConfiguration(name), value_type=kind)

    return LaunchDescription([
        DeclareLaunchArgument('pose', default_value='edge', description='flat, edge or corner'),
        DeclareLaunchArgument('start_tilt_deg', default_value='2.0'),
        DeclareLaunchArgument('noise', default_value='false', description='add MPU6050-like noise'),
        DeclareLaunchArgument('rviz', default_value='true'),
        Node(package='cubli_sim', executable='sim_node', output='screen',
             parameters=[{'pose': arg('pose', str), 'noise': arg('noise', bool),
                          'start_tilt_deg': arg('start_tilt_deg', float)}]),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf, 'publish_frequency': 60.0}]),
        Node(package='rviz2', executable='rviz2', condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', os.path.join(share, 'rviz', 'cubli.rviz')]),
    ])
