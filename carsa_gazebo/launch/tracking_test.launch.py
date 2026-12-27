"""라바콘 두 줄로 된 짧은 주행로(tracking_test.world)를 띄운다.

  ros2 launch carsa_gazebo tracking_test.launch.py
"""

from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():

    carsa_gazebo = IncludeLaunchDescription(

        # Launch file
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('erp42_gazebo'), 'launch', 'gazebo.launch.py'
            ])
        ),

        # Launch arguments
        launch_arguments = {

            # Vehicle description file
            'vehicle_description_file': PathJoinSubstitution([
                FindPackageShare('carsa_gazebo'), 'urdf', 't870.xacro'
            ]),

            # World file
            'world_file': PathJoinSubstitution([
                FindPackageShare('carsa_gazebo'), 'worlds', 'tracking_test.world'
            ]),

            # Spawn location
            # 이전 값(-11.84, 5.58, yaw 0)은 tracking_test.world의 콘 2개와 겹쳐 생성 직후 차량이 밀려났다.
            # 콘 두 줄로 된 주행로의 입구 중앙에서 진행 방향을 보도록 옮겼다. 맵을 바꾸면 이 값도 확인할 것.
            'spawn_x'    : '-13.63',
            'spawn_y'    : '5.43',
            'spawn_z'    : '0.0',
            'spawn_roll' : '0.0',
            'spawn_pitch': '0.0',
            'spawn_yaw'  : '0.4',

            # Rviz configureation file
            'rviz_config_file': PathJoinSubstitution([
                FindPackageShare('carsa_gazebo'), 'rviz', 'planning.rviz'
            ]),

        }.items()
    )

    return LaunchDescription([
        carsa_gazebo
    ])