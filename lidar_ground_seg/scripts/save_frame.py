#!/usr/bin/env python3
"""지면 제거 결과를 한 프레임 받아 파일로 저장한다.

  ros2 run lidar_ground_seg save_frame.py z_threshold.npz

/lidar/ground 와 /lidar/nonground 를 한 번씩 받아 점의 x, y, z 를 저장한다.
지면 제거 노드가 실행 중이어야 한다. 저장한 파일은 plot_frame.py 로 그린다.
"""
import sys
import time

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2

TOPICS = {'ground': '/lidar/ground', 'nonground': '/lidar/nonground'}
TIMEOUT_SEC = 10.0


def main():
    if len(sys.argv) < 2:
        print('사용법: save_frame.py <저장할 파일.npz>')
        return 1
    out = sys.argv[1]

    rclpy.init()
    node = Node('save_frame')
    frames = {}

    def make_callback(key):
        def callback(msg):
            if key not in frames:
                pts = point_cloud2.read_points(msg, field_names=('x', 'y', 'z'), skip_nans=True)
                frames[key] = np.stack([pts['x'], pts['y'], pts['z']], axis=1)
        return callback

    for key, topic in TOPICS.items():
        node.create_subscription(PointCloud2, topic, make_callback(key), qos_profile_sensor_data)

    start = time.time()
    while len(frames) < len(TOPICS) and time.time() - start < TIMEOUT_SEC:
        rclpy.spin_once(node, timeout_sec=0.2)
    node.destroy_node()
    rclpy.shutdown()

    if len(frames) < len(TOPICS):
        missing = [TOPICS[k] for k in TOPICS if k not in frames]
        print(f'{TIMEOUT_SEC:.0f}초 안에 받지 못한 토픽: {missing}. 지면 제거 노드가 실행 중인지 확인한다.')
        return 1

    np.savez(out, **frames)
    print(f"{out} 저장. ground {len(frames['ground'])}개, nonground {len(frames['nonground'])}개")
    return 0


if __name__ == '__main__':
    sys.exit(main())
