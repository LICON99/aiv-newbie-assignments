# lidar_ground_seg

AIV 신입 교육 3주차 과제1(Ground Segmentation)의 제공 코드다.
패키지 뼈대와 예시 알고리즘 z-threshold가 들어 있다.

## 폴더 구성

```
lidar_ground_seg/
├── CMakeLists.txt
├── package.xml
├── topic.md                          구독·발행 토픽 정리
├── config/
│   └── ground_seg_params.yaml        모든 파라미터
├── launch/
│   └── ground_seg.launch.py          컨테이너에 노드를 올려 실행
├── include/lidar_ground_seg/
│   ├── ground_segmenter.hpp          알고리즘의 공통 인터페이스
│   ├── z_threshold.hpp               예시 알고리즘
│   └── ground_seg_node.hpp           노드
└── src/
    ├── z_threshold.cpp
    └── ground_seg_node.cpp
```

- 알고리즘(`ground_segmenter.hpp`, `z_threshold.*`)은 ROS에 의존하지 않는다.
- 노드(`ground_seg_node.*`)는 메시지에서 점을 꺼내 알고리즘에 넘기고, 결과를 두 토픽으로 내보낸다.

## 빌드와 실행

환경은 Ubuntu 22.04, ROS 2 Humble이다. 이 폴더를 워크스페이스의 `src/` 아래에 둔다.

```bash
cd ~/ros2_ws
colcon build --packages-select lidar_ground_seg
source install/setup.bash
ros2 launch lidar_ground_seg ground_seg.launch.py
```

Gazebo가 `/velodyne_points`를 내보내고 있어야 한다. RViz에서 `/lidar/nonground`와 `/lidar/ground`를 확인한다.
두 토픽의 QoS는 Best Effort이므로, RViz의 Reliability Policy도 Best Effort로 맞춘다.

## 알고리즘의 결과 비교하기

평지에서는 어느 알고리즘이든 결과가 비슷하다. 평지가 아닌 지면이 있는 맵에서 비교한다.

```bash
ros2 launch carsa_gazebo ground_seg_test.launch.py
```

```bash
ros2 launch lidar_ground_seg ground_seg.launch.py
```

RViz2에서 `/lidar/nonground`만 켜고 화면을 캡처한다. yaml의 `algorithm`을 바꿔 다시 실행하고, 같은 시점에서 캡처해 비교한다.

## 알고리즘을 추가하는 방법

1. `include/lidar_ground_seg/`와 `src/`에 `GroundSegmenter`를 상속한 클래스를 만든다. `z_threshold.*`를 참고한다.
2. `CMakeLists.txt`의 `ground_segmenters` 목록에 `.cpp` 파일을 넣는다.
3. `config/ground_seg_params.yaml`에 파라미터를 넣는다.
4. `src/ground_seg_node.cpp`의 `make_segmenter()`에 분기를 추가한다.
5. yaml의 `algorithm` 값을 바꿔 실행한다.

Patchwork++는 공개된 코드를 내려받아 `third_party/` 폴더에 두고, 같은 인터페이스에 맞춰 감싸는 클래스를 만든다.
