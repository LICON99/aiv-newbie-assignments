# syntax=docker/dockerfile:1
# ==================================================================================================
# EV 자율주행 워크스페이스 전체용 시뮬레이션 이미지
#   Ubuntu 22.04 + ROS 2 Humble + Gazebo Classic 11 + CUDA Toolkit 12.8
#
# 빌드 컨텍스트는 프로젝트 루트다 (docker/compose.yaml 참고).
# 소스 코드는 이미지에 복사하지 않는다. 실행할 때 프로젝트 폴더를 그대로 연결해서 쓴다.
# ==================================================================================================
FROM osrf/ros:humble-desktop-full

ENV DEBIAN_FRONTEND=noninteractive
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# --------------------------------------------------------------------------------------------------
# 시뮬레이션 실행과 빌드에 꼭 필요한 패키지 (rosdep이 놓쳐도 빠지지 않도록 직접 지정)
# --------------------------------------------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
        ros-humble-gazebo-ros-pkgs \
        ros-humble-velodyne-gazebo-plugins \
        ros-humble-xacro \
        ros-humble-joint-state-publisher \
        ros-humble-robot-state-publisher \
        ros-humble-diagnostic-updater \
        ros-humble-pcl-conversions \
        ros-humble-rviz-imu-plugin \
        ros-humble-rviz-satellite \
        libpcap-dev \
        libpcl-dev \
        python3-colcon-common-extensions \
        python3-rosdep \
        build-essential cmake git curl wget ca-certificates sudo \
        tmux tmuxp vim less bash-completion mesa-utils \
    && rm -rf /var/lib/apt/lists/*

# --------------------------------------------------------------------------------------------------
# CUDA Toolkit 12.8 (컴파일러 + 런타임만 설치)
#   dbscan_clustering의 CMakeLists.txt가 /usr/local/cuda-12.8/bin/nvcc 를 자동으로 찾는다.
#   GPU 드라이버 라이브러리는 실행할 때 nvidia-container-toolkit이 PC에서 연결해 준다.
# --------------------------------------------------------------------------------------------------
RUN wget -q https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-keyring_1.1-1_all.deb \
        -O /tmp/cuda-keyring.deb \
    && dpkg -i /tmp/cuda-keyring.deb \
    && rm /tmp/cuda-keyring.deb \
    && apt-get update && apt-get install -y --no-install-recommends \
        cuda-nvcc-12-8 \
        cuda-cudart-dev-12-8 \
        cuda-cccl-12-8 \
    && rm -rf /var/lib/apt/lists/* \
    && echo "/usr/local/cuda-12.8/lib64" > /etc/ld.so.conf.d/cuda-12-8.conf \
    && ldconfig

ENV PATH=/usr/local/cuda-12.8/bin:${PATH}

# --------------------------------------------------------------------------------------------------
# 워크스페이스의 모든 package.xml 의존성 설치
#   프로젝트 폴더를 빌드 중에만 잠깐 연결해서 읽는다 (이미지에는 남지 않는다).
#   rosdep 키가 없는 항목(rviz-imu-plugin 등)은 -r 옵션으로 건너뛰며, 위에서 직접 설치했다.
# --------------------------------------------------------------------------------------------------
RUN --mount=type=bind,source=.,target=/tmp/ws,readonly \
    apt-get update \
    && (rosdep init 2>/dev/null || true) \
    && rosdep update --rosdistro humble \
    && rosdep install --rosdistro humble --from-paths /tmp/ws --ignore-src -r -y \
    && rm -rf /var/lib/apt/lists/*

# --------------------------------------------------------------------------------------------------
# PC 계정과 같은 UID/GID의 사용자 생성
#   연결한 프로젝트 폴더에 build/, install/, log/ 가 root 소유로 생기지 않게 한다.
#   사용자 이름을 aiv로 둔 이유: tmux_config/ev.yaml 의 /home/aiv/... 경로를 그대로 쓰기 위해서다.
# --------------------------------------------------------------------------------------------------
ARG USERNAME=aiv
ARG UID=1000
ARG GID=1000
RUN groupadd -g ${GID} ${USERNAME} \
    && useradd -m -s /bin/bash -u ${UID} -g ${GID} ${USERNAME} \
    && groupadd -f render \
    && usermod -aG sudo,dialout,video,render ${USERNAME} \
    && echo "${USERNAME} ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/${USERNAME} \
    && chmod 0440 /etc/sudoers.d/${USERNAME}

USER ${USERNAME}
ENV WS=/home/${USERNAME}/ev-Autonomous-Vehicle-1-5
WORKDIR ${WS}

# 사용자용 rosdep 캐시 (컨테이너 안에서 rosdep을 다시 쓸 때 필요)
# ~/.gazebo 는 compose.yaml 의 볼륨이 aiv 소유로 만들어지도록 미리 생성해 둔다.
RUN rosdep update --rosdistro humble && mkdir -p ~/.gazebo

# 새 셸마다 ROS와 (빌드되어 있으면) 워크스페이스를 자동으로 source
RUN echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc \
    && echo '[ -f "$WS/install/setup.bash" ] && source "$WS/install/setup.bash"' >> ~/.bashrc

CMD ["bash"]
