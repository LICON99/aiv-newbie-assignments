#!/usr/bin/env python3
"""save_frame.py 로 저장한 프레임을 그래프로 그린다.

  ros2 run lidar_ground_seg plot_frame.py z_threshold.npz z_threshold.png

위 그림은 위에서 내려다본 모습(x 앞쪽, y 왼쪽), 아래 그림은 옆에서 본 모습(x 앞쪽, z 높이)이다.
지면으로 분류한 점은 초록색, 물체로 분류한 점은 빨간색이다. 좌표는 LiDAR 기준이다.
"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

X_RANGE = (-8.0, 45.0)     # 그릴 x 범위 [m]
Y_RANGE = (-16.0, 16.0)    # 그릴 y 범위 [m]
Z_RANGE = (-1.2, 1.5)      # 그릴 z 범위 [m]
SIDE_HALF_WIDTH = 2.6      # 옆에서 본 그림에는 |y| 가 이 값보다 작은 점만 그린다 [m]
GROUND_COLOR = '#22aa77'
NONGROUND_COLOR = '#dd3333'


def main():
    if len(sys.argv) < 3:
        print('사용법: plot_frame.py <저장한 파일.npz> <그림 파일.png>')
        return 1
    src, out = sys.argv[1], sys.argv[2]
    data = np.load(src)
    ground, nonground = data['ground'], data['nonground']
    title = os.path.splitext(os.path.basename(src))[0]

    fig, (top, side) = plt.subplots(2, 1, figsize=(13, 11), gridspec_kw={'height_ratios': [2.2, 1]})

    top.scatter(ground[:, 0], ground[:, 1], s=1, c=GROUND_COLOR, label=f'ground ({len(ground)})')
    top.scatter(nonground[:, 0], nonground[:, 1], s=2, c=NONGROUND_COLOR, label=f'nonground ({len(nonground)})')
    top.set_xlim(*X_RANGE)
    top.set_ylim(*Y_RANGE)
    top.set_aspect('equal')
    top.set_xlabel('x [m]')
    top.set_ylabel('y [m]')
    top.set_title(f'{title}: top view')
    top.legend(loc='lower right', markerscale=6)
    top.grid(alpha=0.3)

    for pts, color, size in ((ground, GROUND_COLOR, 2), (nonground, NONGROUND_COLOR, 3)):
        near = pts[np.abs(pts[:, 1]) < SIDE_HALF_WIDTH]
        side.scatter(near[:, 0], near[:, 2], s=size, c=color)
    side.set_xlim(*X_RANGE)
    side.set_ylim(*Z_RANGE)
    side.set_xlabel('x [m]')
    side.set_ylabel('z [m]')
    side.set_title(f'{title}: side view (|y| < {SIDE_HALF_WIDTH} m)')
    side.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out, dpi=100)
    print(f'{out} 저장')
    return 0


if __name__ == '__main__':
    sys.exit(main())
