
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import TimerAction
from launch_ros.actions import Node


def generate_launch_description():

    package_dir = get_package_share_directory(
        'ros2_aeb_simulation'
    )

    rviz_config = os.path.join(
        package_dir, 'config', 'aeb.rviz'
    )

    obstacle_simulator = Node(
        package='ros2_aeb_simulation',
        executable='obstacle_simulator',
        name='obstacle_simulator',
        output='screen'
    )

    aeb_controller = Node(
        package='ros2_aeb_simulation',
        executable='aeb_controller',
        name='aeb_controller',
        output='screen'
    )

    visualizer = Node(
        package='ros2_aeb_simulation',
        executable='visualizer',
        name='aeb_visualizer',
        output='screen'
    )

    vehicle_simulator = Node(
        package='ros2_aeb_simulation',
        executable='vehicle_simulator',
        name='vehicle_simulator',
        output='screen'
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        output='screen'
    )

    delayed_vehicle = TimerAction(
        period=5.0,
        actions=[vehicle_simulator]
    )

    return LaunchDescription([
        obstacle_simulator,
        aeb_controller,
        visualizer,
        rviz,
        delayed_vehicle
    ])
