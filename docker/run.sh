#!/usr/bin/env bash
# EV 자율주행 Humble 시뮬레이션 컨테이너 실행 스크립트
#
#   ./docker/run.sh          컨테이너를 (없으면 빌드해서) 띄우고 셸에 접속. 터미널마다 다시 실행하면 된다.
#   ./docker/run.sh build    이미지를 다시 빌드 (Dockerfile이나 package.xml 의존성이 바뀌었을 때)
#   ./docker/run.sh down     컨테이너 종료 및 삭제 (이미지와 프로젝트 폴더는 그대로)
#
# NVIDIA GPU가 없거나 드라이버가 오래되면 시작하지 않고 멈춘다 (CPU로는 너무 느려서 쓸 수 없다).
set -euo pipefail

cd "$(dirname "$(readlink -f "$0")")"

# 컨테이너 사용자를 PC 계정과 같은 UID/GID로 만들어, 연결한 폴더의 파일 소유자가 꼬이지 않게 한다.
HOST_UID="$(id -u)"
HOST_GID="$(id -g)"
export HOST_UID HOST_GID

if ! docker info >/dev/null 2>&1; then
    echo "[run.sh] docker를 실행할 수 없습니다." >&2
    echo "         Docker 설치 여부와 docker 그룹 가입 여부를 확인하세요. (docker/README.md 1번 참고)" >&2
    exit 1
fi

# 이미지의 CUDA 12.8이 이 PC의 GPU에서 동작하는지 확인하고, 안 되면 이유를 알려 주고 멈춘다.
# 드라이버 기준: CUDA 12.x 최소 525.60.13, CUDA 12.8과 함께 배포된 드라이버는 570대 (권장)
#   https://docs.nvidia.com/cuda/archive/12.8.1/cuda-toolkit-release-notes/index.html
MIN_DRIVER=525.60.13
MIN_GPU_CAP=6.0     # dbscan_clustering이 지원하는 가장 오래된 세대 (GTX 10 시리즈)

# version_ge A B: A가 B 이상이면 참
version_ge() {
    [ "$(printf '%s\n' "$2" "$1" | sort -V | head -n 1)" = "$2" ]
}

check_gpu() {
    local info name driver cap best="" last="" dev
    if ! info="$(nvidia-smi --query-gpu=name,driver_version,compute_cap --format=csv,noheader 2>/dev/null)" \
        || [ -z "$info" ]; then
        # nvidia-smi가 안 될 때: GPU는 꽂혀 있는데 드라이버만 없는 경우를 구분한다.
        for dev in /sys/bus/pci/devices/*; do
            if [ "$(cat "$dev/vendor" 2>/dev/null)" = "0x10de" ] && [[ "$(cat "$dev/class" 2>/dev/null)" == 0x03* ]]; then
                echo "[run.sh] NVIDIA GPU는 있지만 드라이버가 동작하지 않아 멈춥니다." >&2
                echo "         드라이버를 설치하고 재부팅한 뒤 nvidia-smi 가 되는지 확인하세요. (570 이상 권장)" >&2
                exit 1
            fi
        done
        echo "[run.sh] NVIDIA GPU를 찾지 못해 멈춥니다. 이 프로젝트는 NVIDIA GPU가 있어야 실행할 수 있습니다." >&2
        exit 1
    fi

    # GPU가 여러 개면 하나라도 지원되면 된다.
    while IFS=, read -r name driver cap; do
        driver="${driver// /}"
        cap="${cap// /}"
        if ! version_ge "$driver" "$MIN_DRIVER"; then
            echo "[run.sh] NVIDIA 드라이버가 오래되어 멈춥니다. (현재 $driver, 필요 $MIN_DRIVER 이상, 570 이상 권장)" >&2
            exit 1
        fi
        last="$name"
        if version_ge "$cap" "$MIN_GPU_CAP"; then
            best="$name (드라이버 $driver)"
            break
        fi
    done <<< "$info"

    if [ -z "$best" ]; then
        echo "[run.sh] 지원하지 않는 오래된 GPU라서 멈춥니다: $last (GTX 10 시리즈 이상 필요)" >&2
        exit 1
    fi

    # 컨테이너에 GPU를 연결해 주는 NVIDIA Container Toolkit이 docker에 등록되어 있는지 확인한다.
    if [[ "$(docker info 2>/dev/null)" != *nvidia* ]]; then
        echo "[run.sh] NVIDIA Container Toolkit이 없어 컨테이너에 GPU를 연결할 수 없으므로 멈춥니다." >&2
        echo "         docker/README.md 1번의 'NVIDIA Container Toolkit' 설치를 따라 하세요." >&2
        exit 1
    fi
    echo "[run.sh] GPU 확인: $best"
}

case "${1:-shell}" in
    build)
        check_gpu
        docker compose build
        ;;
    down)
        docker compose down
        ;;
    shell)
        check_gpu
        if [ -z "${DISPLAY:-}" ]; then
            echo "[run.sh] 경고: DISPLAY가 비어 있어 Gazebo/RViz 창을 띄울 수 없습니다." >&2
        elif command -v xhost >/dev/null 2>&1; then
            # 이 PC 계정(같은 UID)에게만 화면 접근을 허용한다. 'xhost +' 처럼 전체 허용하지 않는다.
            xhost "+SI:localuser:$(id -un)" >/dev/null
        fi
        docker compose up -d
        docker compose exec ev bash
        ;;
    *)
        echo "사용법: $0 [build|down]" >&2
        exit 1
        ;;
esac
