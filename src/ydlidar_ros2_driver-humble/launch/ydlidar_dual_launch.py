#!/usr/bin/python3
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import LifecycleNode
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, EmitEvent
from launch_ros.events.lifecycle import ChangeState
from lifecycle_msgs.msg import Transition
import os

def generate_launch_description():
    share_dir = get_package_share_directory('ydlidar_ros2_driver')
    parameter_file = os.path.join(share_dir, 'params', 'ydlidar_dual.yaml')

    # Lidar 1
    lidar1_node = LifecycleNode(
        package='ydlidar_ros2_driver',
        executable='ydlidar_ros2_driver_node',
        name='ydlidar_ros2_driver_node',
        output='screen',
        emulate_tty=True,
        parameters=[parameter_file],
        namespace='lidar1',
        remappings=[('scan', '/scan1')]
    )

    # Lidar 2
    lidar2_node = LifecycleNode(
        package='ydlidar_ros2_driver',
        executable='ydlidar_ros2_driver_node',
        name='ydlidar_ros2_driver_node',
        output='screen',
        emulate_tty=True,
        parameters=[parameter_file],
        namespace='lidar2',
        remappings=[('scan', '/scan2')]
    )

    # Static transforms
    tf1 = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_tf_pub1',
        arguments=['0', '0', '0', '0', '0', '0', '1', 'base_link', 'laser1'],
    )

    tf2 = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_tf_pub2',
        arguments=['0', '0', '0', '0', '0', '0', '1', 'base_link', 'laser2'],
    )

    # Lifecycle transitions
    configure1 = EmitEvent(
        event=ChangeState(
            lifecycle_node_matcher=lambda node: node == lidar1_node,
            transition_id=Transition.TRANSITION_CONFIGURE,
        )
    )
    configure2 = EmitEvent(
        event=ChangeState(
            lifecycle_node_matcher=lambda node: node == lidar2_node,
            transition_id=Transition.TRANSITION_CONFIGURE,
        )
    )

    return LaunchDescription([
        lidar1_node,
        lidar2_node,
        tf1,
        tf2,
        configure1,
        configure2,
    ])
