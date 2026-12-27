# lidar_ground_seg 토픽

노드: `ground_seg_node` (`lidar_ground_seg::GroundSegNode`), 컨테이너 `velodyne_container`

## 구독

| 토픽 | 타입 | QoS | 설명 |
|---|---|---|---|
| `/velodyne_points` | `sensor_msgs/msg/PointCloud2` | Best Effort, Keep Last 5 | LiDAR의 raw points |

## 발행

| 토픽 | 타입 | QoS | 설명 |
|---|---|---|---|
| `/lidar/nonground` | `sensor_msgs/msg/PointCloud2` | Best Effort, Keep Last 5 | 지면을 제거하고 남은 점 |
| `/lidar/ground` | `sensor_msgs/msg/PointCloud2` | Best Effort, Keep Last 5 | 지면으로 판정된 점 (확인용) |

출력의 필드 구성과 `header`는 입력과 같다.

코드에서는 `points_in`, `nonground`, `ground`라는 이름을 쓰고, launch 파일에서 위 이름으로 remap한다.
