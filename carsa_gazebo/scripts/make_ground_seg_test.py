#!/usr/bin/env python3
"""지면 제거 알고리즘을 비교하는 월드 파일을 만든다.

  python3 make_ground_seg_test.py      # ../worlds/ground_seg_test.world 를 새로 쓴다

평지에서는 어느 알고리즘이든 결과가 비슷하다. 이 월드에는 평지가 아닌 지면을 넣어 차이가 드러나게 했다.

  가운데 길 (y = 0)   평지 → 과속방지턱 → 오르막 → 높은 평지 → 내리막 → 평지
  왼쪽 (y > 0)        울퉁불퉁한 지면. 높이와 기울기가 조금씩 다른 판을 이어 붙였다
  오른쪽 (y < 0)      옆으로 기운 경사면과 낮은 연석

곳곳에 라바콘을 세웠다. 지면은 지워지고 라바콘은 남아야 한다.
차량은 원점에서 +x 방향을 보고 시작한다 (launch/ground_seg_test.launch.py).
크기를 바꾸려면 아래 설정값을 고치고 다시 실행한다. 필요한 패키지는 없다.
"""
import math
import os
import random

# ── 설정값 ──
ROAD_HALF_WIDTH = 3.0      # 가운데 길 폭의 절반 [m]
BUMP_X = 4.5               # 과속방지턱 위치 [m]
BUMP_HEIGHT = 0.06         # 과속방지턱 높이 [m]
RAMP_START = 7.0           # 오르막이 시작하는 x [m]
RAMP_LENGTH = 10.0         # 오르막의 수평 길이 [m]
RAMP_DEG = 6.0             # 오르막 기울기 [도]
PLATEAU_LENGTH = 6.0       # 높은 평지의 길이 [m]
ROUGH_X = (2.0, 22.0)      # 울퉁불퉁한 지면의 x 범위 [m]
ROUGH_Y = (4.0, 12.0)      # 울퉁불퉁한 지면의 y 범위 [m]
ROUGH_TILE = 2.0           # 판 하나의 크기 [m]
ROUGH_MAX_HEIGHT = 0.25    # 판 높이의 최댓값 [m]
ROUGH_MAX_TILT_DEG = 5.0   # 판 기울기의 최댓값 [도]
BANK_X = (2.0, 22.0)       # 옆으로 기운 경사면의 x 범위 [m]
BANK_Y = (-12.0, -5.0)     # 옆으로 기운 경사면의 y 범위 [m]
BANK_DEG = 8.0             # 옆으로 기운 경사면의 기울기 [도]
CURB_HEIGHT = 0.15         # 연석 높이 [m]
CONE_SCALE = 10            # 콘 모델 배율. 10이면 높이 1.09 m, 바닥 0.50 m (다른 월드와 같음)
SEED = 7                   # 울퉁불퉁한 지면의 모양을 정하는 난수 씨앗

THICK = 0.2                # 판 두께 [m]
GRAY = '0.55 0.55 0.55 1'
DARK = '0.35 0.35 0.38 1'
YELLOW = '0.9 0.75 0.1 1'
GREEN = '0.45 0.55 0.40 1'

models = []


def box(name, size, pose, color):
    sx, sy, sz = size
    models.append(f"""    <model name='{name}'>
      <static>1</static>
      <pose>{' '.join(f'{v:.4f}' for v in pose)}</pose>
      <link name='link'>
        <collision name='collision'>
          <geometry><box><size>{sx:.4f} {sy:.4f} {sz:.4f}</size></box></geometry>
          <surface><friction><ode><mu>100</mu><mu2>50</mu2></ode></friction></surface>
        </collision>
        <visual name='visual'>
          <geometry><box><size>{sx:.4f} {sy:.4f} {sz:.4f}</size></box></geometry>
          <material><ambient>{color}</ambient><diffuse>{color}</diffuse></material>
        </visual>
      </link>
    </model>""")


def slab_x(name, x0, z0, x1, z1, y_center, width, color):
    """윗면이 (x0, z0)에서 (x1, z1)까지 이어지는 판. x 방향으로 기운다."""
    length = math.hypot(x1 - x0, z1 - z0)
    theta = math.atan2(z1 - z0, x1 - x0)
    cx = (x0 + x1) / 2 + THICK / 2 * math.sin(theta)
    cz = (z0 + z1) / 2 - THICK / 2 * math.cos(theta)
    box(name, (length, width, THICK), (cx, y_center, cz, 0, -theta, 0), color)


def cone(name, x, y, z=0.0):
    mesh = f"""<mesh><scale>{CONE_SCALE} {CONE_SCALE} {CONE_SCALE}</scale><uri>model://construction_cone/meshes/construction_cone.dae</uri></mesh>"""
    models.append(f"""    <model name='{name}'>
      <static>1</static>
      <pose>{x:.3f} {y:.3f} {z:.3f} 0 0 0</pose>
      <link name='link'>
        <collision name='collision'><geometry>{mesh}</geometry></collision>
        <visual name='visual'><geometry>{mesh}</geometry></visual>
      </link>
    </model>""")


def road_height(x):
    """가운데 길의 높이."""
    rise = RAMP_LENGTH * math.tan(math.radians(RAMP_DEG))
    top0, top1 = RAMP_START + RAMP_LENGTH, RAMP_START + RAMP_LENGTH + PLATEAU_LENGTH
    if x <= RAMP_START:
        return 0.0
    if x <= top0:
        return (x - RAMP_START) / RAMP_LENGTH * rise
    if x <= top1:
        return rise
    if x <= top1 + RAMP_LENGTH:
        return (1 - (x - top1) / RAMP_LENGTH) * rise
    return 0.0


def build():
    width = 2 * ROAD_HALF_WIDTH
    rise = RAMP_LENGTH * math.tan(math.radians(RAMP_DEG))
    top0 = RAMP_START + RAMP_LENGTH
    top1 = top0 + PLATEAU_LENGTH
    end = top1 + RAMP_LENGTH

    # 가운데 길: 오르막, 높은 평지, 내리막
    slab_x('ramp_up', RAMP_START, 0.0, top0, rise, 0.0, width, GRAY)
    box('plateau', (PLATEAU_LENGTH, width, rise), ((top0 + top1) / 2, 0, rise / 2, 0, 0, 0), GRAY)
    slab_x('ramp_down', top1, rise, end, 0.0, 0.0, width, GRAY)
    # 오르막과 내리막 아래의 빈 곳을 옆에서 막는다
    for side, y in (('l', ROAD_HALF_WIDTH), ('r', -ROAD_HALF_WIDTH)):
        for i in range(10):
            for tag, xa, xb in (('up', RAMP_START, top0), ('down', end, top1)):
                xs = xa + (xb - xa) * i / 10
                xe = xa + (xb - xa) * (i + 1) / 10
                h = min(road_height(xs), road_height(xe))
                if h > 0.02:
                    box(f'skirt_{tag}_{side}_{i}', (abs(xe - xs), 0.05, h),
                        ((xs + xe) / 2, y, h / 2, 0, 0, 0), DARK)

    # 과속방지턱: 옆으로 누운 원기둥의 윗부분만 지면 위로 나온 모양을 판 세 장으로 만든다
    for i, (dx, h) in enumerate(((-0.2, BUMP_HEIGHT * 0.6), (0.0, BUMP_HEIGHT), (0.2, BUMP_HEIGHT * 0.6))):
        box(f'speed_bump_{i}', (0.2, width, h), (BUMP_X + dx, 0, h / 2, 0, 0, 0), YELLOW)

    # 왼쪽: 울퉁불퉁한 지면
    rng = random.Random(SEED)
    nx = int(round((ROUGH_X[1] - ROUGH_X[0]) / ROUGH_TILE))
    ny = int(round((ROUGH_Y[1] - ROUGH_Y[0]) / ROUGH_TILE))
    rough_height = {}
    for i in range(nx):
        for j in range(ny):
            cx = ROUGH_X[0] + (i + 0.5) * ROUGH_TILE
            cy = ROUGH_Y[0] + (j + 0.5) * ROUGH_TILE
            h = rng.uniform(0.02, ROUGH_MAX_HEIGHT)
            roll = math.radians(rng.uniform(-ROUGH_MAX_TILT_DEG, ROUGH_MAX_TILT_DEG))
            pitch = math.radians(rng.uniform(-ROUGH_MAX_TILT_DEG, ROUGH_MAX_TILT_DEG))
            rough_height[(i, j)] = h
            # 판을 조금 겹쳐 틈이 생기지 않게 한다
            box(f'rough_{i}_{j}', (ROUGH_TILE * 1.08, ROUGH_TILE * 1.08, THICK),
                (cx, cy, h - THICK / 2, roll, pitch, 0), GREEN)

    # 오른쪽: 옆으로 기운 경사면 (길에서 멀어질수록 높아진다)
    bank_w = BANK_Y[1] - BANK_Y[0]
    bank_len = BANK_X[1] - BANK_X[0]
    phi = math.radians(BANK_DEG)
    slope_len = bank_w / math.cos(phi)
    cy = (BANK_Y[0] + BANK_Y[1]) / 2 - THICK / 2 * math.sin(phi)
    cz = bank_w / 2 * math.tan(phi) - THICK / 2 * math.cos(phi)
    box('bank', (bank_len, slope_len, THICK), ((BANK_X[0] + BANK_X[1]) / 2, cy, cz, -phi, 0, 0), GREEN)

    # 오른쪽: 낮은 연석. 지면이 아니라 물체로 남아야 한다
    box('curb', (bank_len, 0.3, CURB_HEIGHT), ((BANK_X[0] + BANK_X[1]) / 2, -4.0, CURB_HEIGHT / 2, 0, 0, 0), DARK)

    # 라바콘: 가운데 길 양옆
    n = 0
    x = 3.0
    while x <= end + 4.0:
        if abs(x - BUMP_X) > 0.6:
            for y in (-2.0, 2.0):
                cone(f'cone_road_{n}', x, y, road_height(x))
                n += 1
        x += 3.0
    # 라바콘: 울퉁불퉁한 지면 위
    for k, (i, j) in enumerate(((1, 1), (3, 2), (5, 1), (7, 2), (8, 0))):
        cone(f'cone_rough_{k}', ROUGH_X[0] + (i + 0.5) * ROUGH_TILE, ROUGH_Y[0] + (j + 0.5) * ROUGH_TILE,
             rough_height[(i, j)])
    # 라바콘: 옆으로 기운 경사면 위
    for k, (x, y) in enumerate(((6.0, -7.0), (12.0, -9.0), (18.0, -7.0))):
        cone(f'cone_bank_{k}', x, y, (BANK_Y[1] - y) * math.tan(phi))


HEADER = """<?xml version="1.0" ?>
<!-- scripts/make_ground_seg_test.py 가 만든 파일이다. 직접 고치지 말고 스크립트의 설정값을 바꿔 다시 만든다. -->
<sdf version="1.6">

  <world name="ground_seg_test">

    <!-- State services/topics publisher (WorldPlugin) -->
    <plugin name="gazebo_ros_properties" filename="libgazebo_ros_properties.so">
      <ros>
        <namespace>/erp42</namespace>
      </ros>
    </plugin>

    <!-- 바닥과 해. 다른 월드처럼 파일 안에 직접 넣었다 -->
    <model name='ground_plane'>
      <static>1</static>
      <link name='link'>
        <collision name='collision'>
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
          <surface>
            <contact>
              <collide_bitmask>65535</collide_bitmask>
              <ode/>
            </contact>
            <friction>
              <ode>
                <mu>100</mu>
                <mu2>50</mu2>
              </ode>
              <torsional>
                <ode/>
              </torsional>
            </friction>
            <bounce/>
          </surface>
          <max_contacts>10</max_contacts>
        </collision>
        <visual name='visual'>
          <cast_shadows>0</cast_shadows>
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
          <material>
            <script>
              <uri>file://media/materials/scripts/gazebo.material</uri>
              <name>Gazebo/Grey</name>
            </script>
          </material>
        </visual>
        <self_collide>0</self_collide>
        <enable_wind>0</enable_wind>
        <kinematic>0</kinematic>
      </link>
    </model>
    <light name='sun' type='directional'>
      <cast_shadows>1</cast_shadows>
      <pose>0 0 10 0 -0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <attenuation>
        <range>1000</range>
        <constant>0.9</constant>
        <linear>0.01</linear>
        <quadratic>0.001</quadratic>
      </attenuation>
      <direction>-0.5 0.1 -0.9</direction>
      <spot>
        <inner_angle>0</inner_angle>
        <outer_angle>0</outer_angle>
        <falloff>0</falloff>
      </spot>
    </light>

    <scene>
      <ambient>0.6 0.6 0.6 1.0</ambient>
      <shadows>false</shadows>
    </scene>

    <physics name="default_physics" type="ode">
      <max_step_size>0.001</max_step_size>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>

    <spherical_coordinates>
      <surface_model>EARTH_WGS84</surface_model>
      <latitude_deg>37.238973</latitude_deg>
      <longitude_deg>126.7729942</longitude_deg>
      <elevation>0</elevation>
      <heading_deg>180</heading_deg>
    </spherical_coordinates>

    <gravity>0 0 -9.8</gravity>

"""

FOOTER = """
  </world>

</sdf>
"""

if __name__ == '__main__':
    build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'worlds', 'ground_seg_test.world')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(HEADER + '\n'.join(models) + '\n' + FOOTER)
    print(f'{os.path.normpath(out)} 에 모델 {len(models)}개를 썼다')
    print('차량 시작 위치: x 0.0, y 0.0, yaw 0.0')
