"""지면 제거 노드를 컨테이너에 올려 실행한다.

실행:
    ros2 launch lidar_ground_seg ground_seg.launch.py

알고리즘과 파라미터는 config/ground_seg_params.yaml 에서 바꾼다.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    params_file = os.path.join(
        get_package_share_directory('lidar_ground_seg'), 'config', 'ground_seg_params.yaml')

    container = ComposableNodeContainer(
        name='velodyne_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='lidar_ground_seg',
                plugin='lidar_ground_seg::GroundSegNode',
                name='ground_seg_node',
                parameters=[params_file],
                remappings=[
                    ('points_in', '/velodyne_points'),
                    ('nonground', '/lidar/nonground'),
                    ('ground', '/lidar/ground'),
                ],
            ),
        ],
        output='screen',
    )

    return LaunchDescription([container])
