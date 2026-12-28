<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/aiv_logo_white.png">
  <img src="assets/aiv_logo.png" alt="AIV" width="140" align="right">
</picture>

# AIV 신입 커리큘럼 — 베이스 워크스페이스 (Gazebo 시뮬레이션)

<a href="교육%20계획서.pdf"><img src="assets/curriculum_plan.png" alt="교육 계획서: 주차별 진도표와 파이프라인" width="100%"></a>

<img width="1853" height="1026" alt="Screenshot from 2026-12-28 02-36-17" src="https://github.com/user-attachments/assets/d39b69b8-7547-4402-a04d-6e6ce9f8d78f" />


신입 과제를 시작하기 전에 맨 먼저 받는 브랜치(`main`)다.
Gazebo 시뮬레이션과 그 실행 환경(Docker)만 들어 있고, 자율주행 노드는 없다.
주차별 과제는 브랜치로 나누어 두었다. 각 브랜치에 제시된 과제를 수행하고, 그 결과를 이 워크스페이스에 하나씩 더해 전체 파이프라인을 완성한다.

완성했을 때의 전체 구성은 아래와 같다. 노드와 토픽의 설명도 함께 들어 있다. 그림을 누르면 [PDF](<전체 파이프라인 모식도.pdf>)가 열린다.

<a href="전체%20파이프라인%20모식도.pdf"><img src="assets/pipeline_page-1.png" alt="전체 파이프라인 모식도 1쪽" width="100%"></a>

<a href="전체%20파이프라인%20모식도.pdf"><img src="assets/pipeline_page-2.png" alt="전체 파이프라인 모식도 2쪽" width="100%"></a>

<a href="전체%20파이프라인%20모식도.pdf"><img src="assets/pipeline_page-3.png" alt="전체 파이프라인 모식도 3쪽" width="100%"></a>

## 들어 있는 것

| 폴더 | 내용 |
|---|---|
| `docker/` | Ubuntu 22.04 + ROS 2 Humble + Gazebo Classic 11 실행 환경 |
| `carsa_gazebo/` | Gazebo 월드(라바콘 트랙), 차량과 센서 모델, RViz 설정 |
| `erp42_ros/src/` | Gazebo 차량 연결(`erp42_gazebo`), 차량 모델(`erp42_description`), 메시지(`erp42_msgs`) 등 |

시뮬레이션이 내보내는 것과 받는 것:

| 토픽 | 방향 | 설명 |
|---|---|---|
| `/velodyne_points` | 발행 | LiDAR의 raw points |
| `/camera1/image_raw` | 발행 | 카메라 영상 |
| `/erp42/control_command` | 구독 | 차량에 보내는 속도와 조향각 명령 |
| `/erp42/feedback` | 발행 | 차량의 현재 상태 |

## 1. 내려받기

```bash
git clone https://github.com/LICON99/aiv-newbie-assignments.git aiv_ws
```

```bash
cd aiv_ws
```

## 2. 실행 환경 준비

PC 준비(Docker, NVIDIA Container Toolkit)는 [docker/README.md](docker/README.md)의 1번을 따른다. NVIDIA GPU가 필요하다.

```bash
./docker/run.sh
```

처음에는 이미지를 빌드하느라 시간이 걸린다. 컨테이너 안의 프롬프트가 뜨면 성공이다.
컨테이너 안의 위치는 `/home/aiv/ev-Autonomous-Vehicle-1-5`로 보이지만, PC의 `aiv_ws` 폴더 그 자체다.

## 3. 빌드 (컨테이너 안에서)

```bash
colcon build --symlink-install
```

```bash
source install/setup.bash
```

## 4. Gazebo 실행 (컨테이너 안에서)

```bash
ros2 launch carsa_gazebo full_track.launch.py
```

Gazebo와 RViz 창이 뜨고, 라바콘 트랙 위에 차량이 놓인다. 새 터미널에서 `./docker/run.sh`로 다시 접속해 토픽을 확인한다.

```bash
ros2 topic hz /velodyne_points
```

맵은 launch 파일로 고른다.

| launch 파일 | 맵 |
|---|---|
| `full_track.launch.py` | 라바콘 트랙. 평지다 |
| `ground_seg_test.launch.py` | 지면 제거 비교용. 과속방지턱, 오르막과 내리막, 울퉁불퉁한 지면, 옆으로 기운 경사면, 연석이 있다 |

차량은 비상정지 상태로 시작한다. 제어 노드를 만든 뒤 아래 명령으로 출발시키고 멈춘다.

```bash
ros2 service call /erp42/mode_command erp42_msgs/srv/ModeCommand "{manual_mode: false, emergency_stop: false, gear: 0}"
```

```bash
ros2 service call /erp42/mode_command erp42_msgs/srv/ModeCommand "{manual_mode: true, emergency_stop: true, gear: 0}"
```

## 5. 과제 패키지 더하기

과제마다 브랜치가 하나씩 있다. 과제 브랜치의 폴더를 이 워크스페이스로 가져와 그 안에서 구현한다.
