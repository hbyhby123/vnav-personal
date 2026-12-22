#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
dataset_root="$(realpath "${1:-$HOME/datasets/vnav}")"
sequence="$dataset_root/MH_01_easy/mav0"
mkdir -p output/{orbslam,kimera,logs}
python3 verify_dataset.py "$sequence" | tee output/logs/dataset.txt
docker info --format '{{.ServerVersion}}' | tee output/logs/docker-version.txt
docker build --build-arg "BUILD_JOBS=${BUILD_JOBS:-4}" --build-arg "UBUNTU_MIRROR=${UBUNTU_MIRROR:-}" -f Dockerfile_ORBSLAM3 -t orbslam:latest . 2>&1 | tee output/logs/build-orbslam.log
if [ -f output/orbslam/CameraTrajectory.txt ]; then cp output/orbslam/CameraTrajectory.txt output/orbslam/CameraTrajectory.before-rerun.txt; fi
rm -f output/orbslam/CameraTrajectory.txt
bash run_docker.sh orbslam:latest "$dataset_root" 2>&1 | tee output/logs/orbslam.log
test -s output/orbslam/CameraTrajectory.txt
docker build --build-arg "BUILD_JOBS=${BUILD_JOBS:-4}" --build-arg "UBUNTU_MIRROR=${UBUNTU_MIRROR:-}" --build-arg "KIMERA_BASE=${KIMERA_BASE:-ubuntu:22.04}" -f Dockerfile_KIMERA -t kimera:latest . 2>&1 | tee output/logs/build-kimera.log
if [ -f output/kimera/traj_vio.csv ]; then cp output/kimera/traj_vio.csv output/kimera/traj_vio.before-rerun.csv; fi
rm -f output/kimera/traj_vio.csv
bash run_docker.sh kimera:latest "$dataset_root" 2>&1 | tee output/logs/kimera.log
test -s output/kimera/traj_vio.csv
python3 evaluate.py "$sequence/state_groundtruth_estimate0/data.csv" --provenance "Local Lab 9 Docker run. See output/logs."
