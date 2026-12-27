"""지면 제거 알고리즘을 비교하는 월드(ground_seg_test.world)를 띄운다.

평지, 과속방지턱, 오르막과 내리막, 울퉁불퉁한 지면, 옆으로 기운 경사면이 있다.

  ros2 launch carsa_gazebo ground_seg_test.launch.py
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
                FindPackageShare('carsa_gazebo'), 'worlds', 'ground_seg_test.world'
            ]),

            # Spawn location
            # 원점에서 +x 방향(가운데 길)을 본다. scripts/make_ground_seg_test.py 참고.
            'spawn_x'    : '0.0',
            'spawn_y'    : '0.0',
            'spawn_z'    : '0.0',
            'spawn_roll' : '0.0',
            'spawn_pitch': '0.0',
            'spawn_yaw'  : '0.0',

            # Rviz configureation file
            'rviz_config_file': PathJoinSubstitution([
                FindPackageShare('carsa_gazebo'), 'rviz', 'split_pipeline.rviz'
            ]),

        }.items()
    )

    return LaunchDescription([
        carsa_gazebo
    ])
