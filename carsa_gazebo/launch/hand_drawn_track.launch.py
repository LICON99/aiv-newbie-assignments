"""손으로 그린 경로대로 라바콘을 세운 트랙(hand_drawn_track.world)을 띄운다.

  ros2 launch carsa_gazebo hand_drawn_track.launch.py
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
                FindPackageShare('carsa_gazebo'), 'worlds', 'hand_drawn_track.world'
            ]),

            # Spawn location
            # scripts/make_cone_track.py 가 출력한 값. 첫 콘보다 1.5 m 뒤에서 진행 방향을 본다.
            # 월드를 다시 만들면 이 값도 새로 출력된 값으로 고칠 것.
            'spawn_x'    : '-19.62',
            'spawn_y'    : '-28.77',
            'spawn_z'    : '0.0',
            'spawn_roll' : '0.0',
            'spawn_pitch': '0.0',
            'spawn_yaw'  : '1.690',

            # Rviz configureation file
            'rviz_config_file': PathJoinSubstitution([
                FindPackageShare('carsa_gazebo'), 'rviz', 'split_pipeline.rviz'
            ]),

        }.items()
    )

    return LaunchDescription([
        carsa_gazebo
    ])
