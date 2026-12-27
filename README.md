# 3주차 과제1 — Ground Segmentation

AIV 신입 커리큘럼 인지 트랙의 3주차 과제1이다.
LiDAR의 raw points(`/velodyne_points`)에서 지면에 찍힌 점을 제거하고 물체의 점만 남긴다(`/lidar/nonground`).

| 파일 | 내용 |
|---|---|
| [3주차 과제1_ground segmentation.pdf](<3주차 과제1_ground segmentation.pdf>) | 과제지. 먼저 읽는다 |
| [lidar_ground_seg/](lidar_ground_seg/) | 제공 코드. 패키지 뼈대와 예시 알고리즘 z-threshold |

## 제출 방법

- 개인별로 GitHub 저장소를 하나 만들고, 과제마다 `주차_과제` 형식의 브랜치를 만든다. 이번 과제의 브랜치 이름은 `week3_lidar_ground_seg`다.
- 새 브랜치는 직전 과제의 브랜치에서 이어서 만든다. 주차가 지날수록 개발한 패키지가 하나의 프로젝트에 누적되게 한다.
- 보고서 PDF와 발표 PPT도 같은 브랜치에 넣는다.
- 완성한 브랜치를 `git push`하고, 그 브랜치의 링크를 제출한다.
