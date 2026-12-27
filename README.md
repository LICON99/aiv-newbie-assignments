# 3주차 과제1 — Ground Segmentation

AIV 신입 커리큘럼 인지 트랙의 3주차 과제1이다.
LiDAR의 raw points(`/velodyne_points`)에서 지면에 찍힌 점을 제거하고 물체의 점만 남긴다(`/lidar/nonground`).

| 파일 | 내용 |
|---|---|
| [3주차 과제1_ground segmentation.pdf](<3주차 과제1_ground segmentation.pdf>) | 과제지. 먼저 읽는다 |
| [3주차 과제1_ground segmentation_해설.pdf](<3주차 과제1_ground segmentation_해설.pdf>) | 해설 |
| [lidar_ground_seg/](lidar_ground_seg/) | 제공 코드. 패키지 뼈대와 예시 알고리즘 z-threshold |

## 시작하는 방법

[`main` 브랜치](https://github.com/LICON99/aiv-newbie-assignments/tree/main)의 베이스 워크스페이스(Gazebo 시뮬레이션)를 먼저 받아 실행해 둔다. 그 워크스페이스 폴더 안에서 이 브랜치의 제공 코드를 가져온다.

```bash
git fetch origin week3-perception_LiDAR_ground_seg
```

```bash
git checkout FETCH_HEAD -- lidar_ground_seg
```

워크스페이스에 `lidar_ground_seg/` 폴더가 생긴다. 컨테이너 안에서 빌드하고 실행한다.

```bash
colcon build --symlink-install --packages-select lidar_ground_seg
```

```bash
source install/setup.bash
```

```bash
ros2 launch carsa_gazebo ground_seg_test.launch.py
```

```bash
ros2 launch lidar_ground_seg ground_seg.launch.py
```

패키지의 구성과 알고리즘을 추가하는 방법은 [lidar_ground_seg/README.md](lidar_ground_seg/README.md)에 있다.

## 제출 방법

- 개인별로 GitHub 저장소를 하나 만들고, 과제마다 `주차_과제` 형식의 브랜치를 만든다. 이번 과제의 브랜치 이름은 `week3_lidar_ground_seg`다.
- 새 브랜치는 직전 과제의 브랜치에서 이어서 만든다. 주차가 지날수록 개발한 패키지가 하나의 프로젝트에 누적되게 한다.
- 보고서 PDF와 발표 PPT도 같은 브랜치에 넣는다.
- 완성한 브랜치를 `git push`하고, 그 브랜치의 링크를 제출한다.
