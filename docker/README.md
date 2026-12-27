# Humble 시뮬레이션 Docker 환경

Ubuntu 24.04 + Jazzy 같은 PC에서 이 프로젝트(Ubuntu 22.04 + ROS 2 Humble + Gazebo Classic 11)를
그대로 빌드하고 Gazebo로 실행하기 위한 컨테이너다. PC에 설치된 ROS는 건드리지 않는다.

| 파일 | 역할 |
|---|---|
| `Dockerfile` | `osrf/ros:humble-desktop-full` + Gazebo/Velodyne 플러그인 + CUDA Toolkit 12.8 + 워크스페이스 의존성 |
| `Dockerfile.dockerignore` | 이미지 빌드 때 보내지 않을 파일 목록 |
| `compose.yaml` | GPU, 화면 출력, 네트워크, 폴더 연결 설정 |
| `run.sh` | 화면 권한을 설정하고 컨테이너에 접속 |

## 1. PC 준비 (처음 한 번, sudo 필요)

NVIDIA GPU가 꼭 필요하다. GPU가 없거나 드라이버가 맞지 않으면 `run.sh` 가 이유를 알려 주고 멈춘다.

| 항목 | 조건 |
|---|---|
| GPU | GTX 10 시리즈 이상 (RTX 20/30/40/50 포함, 예: RTX 3070) |
| 드라이버 | 525.60.13 이상, 570 이상 권장. RTX 50 시리즈는 570 이상 (`nvidia-smi` 로 확인) |
| CUDA | PC에 설치할 필요 없음. 이미지에 들어 있는 12.8을 쓴다 |

실제로 실행해 확인한 GPU는 RTX 5070 Ti이다.

### Docker

```bash
sudo apt update
```

```bash
sudo apt install -y docker.io docker-compose-v2 docker-buildx
```

`sudo` 없이 docker를 쓰려면 계정을 `docker` 그룹에 넣고 **로그아웃 후 다시 로그인**한다.
이 그룹은 사실상 관리자 권한과 같으므로 공용 PC에서는 주의한다.

```bash
sudo usermod -aG docker $USER
```

### NVIDIA Container Toolkit (컨테이너에 GPU 연결)

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
```

```bash
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
```

```bash
sudo apt update
```

```bash
sudo apt install -y nvidia-container-toolkit
```

```bash
sudo nvidia-ctk runtime configure --runtime=docker
```

```bash
sudo systemctl restart docker
```

### 확인

```bash
docker run --rm --gpus all ubuntu:22.04 nvidia-smi
```

GPU 표가 나오면 준비 끝이다.

## 2. 컨테이너 실행

프로젝트 루트에서 실행한다. 처음에는 이미지를 빌드하느라 시간이 걸린다 (수 GB 다운로드).

```bash
./docker/run.sh
```

- 컨테이너 안의 프롬프트가 뜨면 성공이다. 사용자는 `aiv`, 위치는 `/home/aiv/ev-Autonomous-Vehicle-1-5` 이다.
- 이 폴더는 PC의 프로젝트 폴더 그 자체다. PC에서 고친 코드가 바로 보인다.
- 터미널이 더 필요하면 새 터미널에서 `./docker/run.sh` 를 다시 실행한다 (같은 컨테이너에 접속).

| 명령 | 설명 |
|---|---|
| `./docker/run.sh` | 컨테이너를 띄우고 접속 |
| `./docker/run.sh build` | 이미지 재빌드 (Dockerfile이나 `package.xml` 의존성이 바뀌었을 때) |
| `./docker/run.sh down` | 컨테이너 종료 및 삭제 |

## 3. 빌드 (컨테이너 안에서)

```bash
colcon build --symlink-install --parallel-workers 2
```

```bash
source install/setup.bash
```

- `build/`, `install/`, `log/` 는 프로젝트 루트에 생기며 `.gitignore` 에 이미 들어 있다.
- 이 결과물은 Humble용이다. PC의 Jazzy 터미널에서 `source` 하거나 PC에서 직접 `colcon build` 하지 않는다.
  섞였다면 `rm -rf build install log` 후 컨테이너 안에서 다시 빌드한다.

## 4. Gazebo 실행 (컨테이너 안에서)

```bash
ros2 launch carsa_gazebo hand_drawn_track.launch.py
```

Gazebo와 RViz 창이 뜨고, 라바콘 트랙 위에 차량이 놓인다. 차량은 비상정지 상태로 시작한다.

## 알아둘 점

- **콘 모델 경로**: 월드 파일의 `model://construction_cone` 은 `compose.yaml` 의 `GAZEBO_MODEL_PATH` 로 찾는다.
- **ROS_DOMAIN_ID**: 컨테이너는 기본 `42` 를 써서 PC의 Jazzy 노드와 토픽이 섞이지 않는다.
  다른 PC나 실차와 통신해야 하면 `ROS_DOMAIN_ID=0 ./docker/run.sh` 처럼 맞춰서 실행한다
  (이미 떠 있는 컨테이너는 `./docker/run.sh down` 후 다시 실행).
- **실차 장치**: 시리얼 포트, USB 카메라, 실제 LiDAR는 연결하지 않았다. 시뮬레이션 전용 구성이다.
- **화면이 안 뜰 때**: X11 세션인지(`echo $XDG_SESSION_TYPE`), `echo $DISPLAY` 가 비어 있지 않은지 확인한다.
  컨테이너 안에서 `glxinfo -B` 를 실행했을 때 렌더러가 NVIDIA로 나오면 GPU 가속이 동작하는 것이다.
