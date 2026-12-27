#!/usr/bin/env python3
"""손으로 그린 경로를 라바콘 트랙 월드 파일로 만든다.

  python3 make_cone_track.py                 # ../worlds/hand_drawn_track.world 를 새로 쓴다
  python3 make_cone_track.py --png out.png   # 위에서 내려다본 그림도 함께 저장한다

크기, 도로 폭, 콘 간격을 바꾸려면 아래 설정값을 고치고 다시 실행한다.
시작 위치가 달라지면 launch/hand_drawn_track.launch.py 의 spawn 값도 출력된 값으로 고친다.
필요한 패키지: numpy, scipy (그림은 matplotlib)
"""
import argparse
import os

import numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix

# ── 설정값 ──
M_PER_PX = 0.22      # 그림 1픽셀의 실제 길이 [m] (모눈 한 칸은 약 34픽셀)
MIN_RADIUS = 3.55    # 중심선 최소 회전 반경 [m]. 이보다 급한 곳은 이 값까지 완만하게 편다
ROAD_WIDTH = 3.6     # 좌우 콘 중심 사이 거리 [m]  (예전 tracking_test.world 입구 2.4 m 의 1.5배)
CONE_GAP = 0.8       # 같은 줄의 콘 간격 [m]       (예전 tracking_test.world 도로 구간의 평균)
CONE_SCALE = 10      # 콘 모델 배율. 10이면 높이 1.09 m, 바닥 0.50 m (기존 월드와 같음)
START_BACK = 1.5     # 첫 콘보다 이만큼 뒤에 차량을 놓는다 [m]
STEP = 0.6           # 중심선 계산 간격 [m]

# 그림에서 읽은 경로 (픽셀, x 오른쪽 +, y 아래쪽 +). 차량이 있는 쪽이 첫 점이다.
PATH_PX = [
    (324,447), (323,443), (323,439), (322,435), (322,431), (322,427), (322,423), (322,419), (322,415), (322,411),
    (321,407), (321,403), (321,399), (321,395), (320,391), (319,387), (317,384), (315,381), (312,378), (309,375),
    (307,372), (304,369), (302,365), (302,362), (302,358), (302,354), (303,350), (305,346), (308,343), (311,340),
    (314,338), (316,335), (319,332), (322,329), (323,325), (325,322), (327,318), (329,315), (330,311), (330,307),
    (331,303), (332,299), (332,295), (331,291), (331,287), (330,283), (328,280), (326,276), (324,273), (322,269),
    (320,266), (317,263), (315,259), (313,256), (310,253), (307,250), (305,247), (302,244), (300,241), (297,238),
    (295,234), (294,231), (293,227), (293,223), (293,219), (293,215), (294,211), (296,207), (297,204), (299,200),
    (301,197), (304,194), (306,190), (309,188), (312,185), (315,182), (318,180), (322,178), (325,176), (328,174),
    (332,172), (335,170), (339,168), (342,166), (346,164), (350,163), (354,162), (357,160), (361,159), (365,158),
    (369,156), (372,155), (376,154), (380,153), (384,152), (388,151), (392,150), (396,150), (400,149), (404,149),
    (408,149), (412,148), (416,148), (420,148), (424,148), (428,149), (432,149), (435,149), (439,150), (443,151),
    (447,152), (450,154), (453,157), (455,160), (457,164), (459,168), (459,172), (459,176), (457,179), (455,183),
    (453,186), (451,189), (448,193), (446,196), (443,198), (440,201), (437,204), (434,206), (431,209), (428,212),
    (425,214), (422,217), (419,220), (417,223), (414,226), (412,229), (410,233), (409,237), (408,241), (407,245),
    (407,249), (408,253), (409,256), (411,259), (414,262), (418,263), (422,265), (425,267), (429,269), (431,273),
    (431,276), (429,280), (426,282), (422,285), (419,287), (415,288), (412,290), (408,292), (406,295), (403,298),
    (403,302), (405,306), (408,308), (412,309), (416,310), (420,311), (423,313), (425,316), (424,320), (423,324),
    (420,327), (417,329), (413,331), (410,334), (408,337), (405,340), (404,344), (404,348), (404,352), (404,356),
    (404,360), (404,364), (405,368), (407,371), (409,375), (412,378), (415,380), (419,382), (423,382), (427,383),
    (431,383), (435,383), (439,382), (442,380), (446,378), (449,377), (453,375), (456,372), (459,369), (461,366),
    (463,362), (465,359), (467,355), (468,352), (470,348), (470,344), (471,340), (472,336), (473,332), (473,328),
    (474,324), (475,320), (475,317), (476,313), (477,309), (478,305), (480,301), (480,297), (481,293), (481,289),
    (482,285), (482,281), (483,277), (483,273), (484,269), (484,266), (485,262), (486,258), (486,254), (487,250),
    (489,246), (491,243), (494,240), (497,238), (501,236), (504,235), (508,235), (512,235), (516,235), (520,237),
    (524,239), (526,242), (528,245), (530,249), (531,252), (533,256), (534,260), (534,264), (535,268), (535,272),
    (535,276), (534,280), (533,284), (532,288), (531,291), (529,295), (528,299), (527,303), (526,306), (524,310),
    (522,314), (521,318), (519,321), (518,325), (516,328), (514,332), (512,335), (510,339), (508,342), (506,346),
    (505,350), (503,353), (501,357), (499,360), (498,364), (496,367), (494,371), (492,374), (490,378), (488,381),
    (486,385), (485,389), (484,393), (482,396), (480,400), (478,403), (476,407), (474,410), (472,414), (470,417),
    (468,420), (466,424), (465,428), (464,432), (462,435), (461,439), (458,442), (457,446), (455,449), (453,453),
    (451,457), (449,460), (447,464), (445,467), (443,470), (441,474), (439,477), (437,481), (435,484), (432,487),
    (430,490), (427,493), (424,496), (423,498),
]


def resample(p, step):
    """꺾은선을 같은 간격의 점으로 바꾼다. 양 끝점은 유지한다."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, s[-1], max(2, int(round(s[-1] / step)) + 1))
    return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]


def signed_curvature(p):
    d = np.diff(p, axis=0)
    length = np.hypot(*d.T)
    cross = d[:-1, 0] * d[1:, 1] - d[:-1, 1] * d[1:, 0]
    return cross / (length[:-1] * length[1:]) / ((length[:-1] + length[1:]) / 2)


def fit_centerline(line):
    """그린 선에 붙어 있으면서 회전 반경이 MIN_RADIUS 이상인 곡선을 찾는다."""
    target = resample(line, 0.2)
    arc = np.arange(len(target)) * 0.2
    p = resample(line, STEP)
    for _ in range(14):
        n = len(p)
        # 각 점의 목표: 그린 선에서 가장 가까운 점 (진행 거리가 많이 다른 곳은 제외)
        d2 = ((p[:, None] - target[None]) ** 2).sum(2)
        d2 += ((arc[None] - np.linspace(0, arc[-1], n)[:, None]) / 12) ** 8
        goal = target[d2.argmin(1)].copy()
        goal[0], goal[-1] = target[0], target[-1]
        weight = np.full((n, 1), 0.15)
        weight[[0, -1]] = 5
        mean_step = np.hypot(*np.diff(p, axis=0).T).mean() * 0.995

        def residual(x):
            q = x.reshape(-1, 2)
            k = signed_curvature(q)
            return np.r_[
                (weight * (q - goal)).ravel(),                      # 그린 선에 가깝게
                40 * np.maximum(0, abs(k) - 1 / MIN_RADIUS),        # 최소 회전 반경
                np.diff(k),                                         # 부드럽게
                4 * (np.hypot(*np.diff(q, axis=0).T) - mean_step)]  # 점 간격 일정하게

        pattern = lil_matrix((2 * n + (n - 2) + (n - 3) + (n - 1), 2 * n), dtype=int)
        pattern[range(2 * n), range(2 * n)] = 1
        row = 2 * n
        for count, width in ((n - 2, 6), (n - 3, 8), (n - 1, 4)):
            for i in range(count):
                pattern[row + i, 2 * i:2 * i + width] = 1
            row += count
        p = least_squares(residual, p.ravel(), jac_sparsity=pattern, max_nfev=12).x.reshape(-1, 2)
        p = resample(p, STEP)
    return p


def cone_rows(center):
    """중심선 양옆의 콘 위치. 줄마다 따로 간격을 맞추므로 곡선 바깥쪽도 벌어지지 않는다."""
    t = np.gradient(center, axis=0)
    t /= np.hypot(*t.T)[:, None]
    normal = np.c_[-t[:, 1], t[:, 0]]
    half = ROAD_WIDTH / 2
    return resample(center + half * normal, CONE_GAP), resample(center - half * normal, CONE_GAP)


def cone_sdf(name, x, y):
    mesh = f'''<geometry>
            <mesh>
              <scale>{CONE_SCALE} {CONE_SCALE} {CONE_SCALE}</scale>
              <uri>model://construction_cone/meshes/construction_cone.dae</uri>
            </mesh>
          </geometry>'''
    return f'''    <model name='{name}'>
      <static>true</static>
      <link name='link'>
        <collision name='collision'>
          {mesh}
        </collision>
        <visual name='visual'>
          {mesh}
        </visual>
      </link>
      <pose>{x:.3f} {y:.3f} 0 0 0 0</pose>
    </model>
'''


def write_world(path, left, right):
    """바닥, 조명, 물리 설정은 지금의 hand_drawn_track.world 의 앞부분을 그대로 쓰고 콘만 새로 넣는다."""
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../worlds/hand_drawn_track.world')
    with open(base) as f:
        text = f.read()
    text = text[:text.index("    <model name='cone_left_000'>")]
    for side, row in (('left', left), ('right', right)):
        for i, (x, y) in enumerate(row):
            text += cone_sdf(f'cone_{side}_{i:03d}', x, y)
    with open(path, 'w') as f:
        f.write(text + '  </world>\n</sdf>\n')


def separation(center, left, right):
    """진행 방향으로 떨어진 두 구간 사이의 최소 거리와, 콘에서 중심선까지의 최소 거리."""
    a = np.arange(len(center)) * STEP
    d = np.hypot(*(center[:, None] - center[None]).transpose(2, 0, 1))
    d[abs(a[:, None] - a) < 12] = np.inf
    cones = np.r_[left, right]
    fine = resample(center, 0.05)
    c = np.hypot(*(cones[:, None] - fine[None]).transpose(2, 0, 1)).min(1)
    return d.min(), c.min()


def draw(path, drawn, center, left, right, start):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 10.5))
    ax.plot(*drawn.T, color='#d9534f', lw=1.2, label='hand-drawn path')
    ax.plot(*center.T, color='#0b5d63', lw=1.2, ls='--', label='center line')
    ax.plot(*left.T, '.', color='#1f3b5c', ms=3, label=f'left cones ({len(left)})')
    ax.plot(*right.T, '.', color='#e08a1e', ms=3, label=f'right cones ({len(right)})')
    x, y, yaw = start
    ax.annotate('', (x + 5 * np.cos(yaw), y + 5 * np.sin(yaw)), (x, y),
                arrowprops=dict(arrowstyle='-|>', color='black', lw=2))
    ax.plot(x, y, 'ks', ms=7)
    ax.text(x - 2, y, 'start', ha='right', va='center')
    ax.text(center[-1, 0] + 3, center[-1, 1] - 2, 'end', va='center')
    ax.set_aspect('equal')
    ax.grid(color='#dddddd')
    ax.set_xticks(range(-40, 41, 10))
    ax.set_yticks(range(-50, 51, 10))
    ax.set_xlabel('x [m]')
    ax.set_ylabel('y [m]')
    ax.set_title(f'hand_drawn_track.world   (1 px = {M_PER_PX} m, grid = 10 m)')
    ax.legend(loc='lower left', fontsize=9)
    fig.savefig(path, dpi=130, bbox_inches='tight')


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(here, '../worlds/hand_drawn_track.world'))
    ap.add_argument('--png')
    args = ap.parse_args()

    drawn = np.array(PATH_PX, float) * [M_PER_PX, -M_PER_PX]   # 그림은 y가 아래쪽이라 뒤집는다
    drawn -= (drawn.min(0) + drawn.max(0)) / 2                 # 맵 한가운데로
    smooth = drawn.copy()                                      # 픽셀 단위의 떨림 제거
    for _ in range(3):
        smooth[1:-1] = (smooth[:-2] + 2 * smooth[1:-1] + smooth[2:]) / 4
    center = fit_centerline(smooth)
    left, right = cone_rows(center)

    d = center[4] - center[0]
    d /= np.hypot(*d)
    x, y = center[0] - START_BACK * d
    start = (x, y, np.arctan2(d[1], d[0]))
    write_world(args.out, left, right)
    if args.png:
        draw(args.png, drawn, center, left, right, start)

    fine = resample(drawn, 0.05)
    dev = np.hypot(*(fine[:, None] - center[None]).transpose(2, 0, 1)).min(1)
    sep, clear = separation(center, left, right)
    cones = np.r_[left, right]
    gaps = [np.hypot(*np.diff(r, axis=0).T) for r in (left, right)]
    length = np.hypot(*np.diff(center, axis=0).T).sum()
    print(f'spawn_x {x:.2f}  spawn_y {y:.2f}  spawn_yaw {start[2]:.3f}')
    print(f'length {length:.1f} m, size {np.ptp(cones, axis=0).round(1)} m, '
          f'min radius {1 / abs(signed_curvature(center)).max():.2f} m')
    print(f'cones {len(left)} + {len(right)}, gap {min(map(min, gaps)):.2f}~{max(map(max, gaps)):.2f} m')
    print(f'max offset from drawing {dev.max():.2f} m, nearest other section {sep:.2f} m (center to center), '
          f'cone to center line min {clear:.2f} m')
    far = np.flatnonzero(dev > 0.7) * 0.05
    if len(far):
        for part in np.split(far, np.flatnonzero(np.diff(far) > 3) + 1):
            print(f'  offset > 0.7 m: {part[0]:.0f}~{part[-1]:.0f} m along the drawing')


if __name__ == '__main__':
    main()
