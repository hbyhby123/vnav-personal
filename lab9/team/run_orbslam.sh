#!/usr/bin/env bash
set -euo pipefail
ORB_SLAM3/Examples/Stereo-Inertial/stereo_inertial_euroc ORB_SLAM3/Vocabulary/ORBvoc.txt ORB_SLAM3/Examples/Stereo-Inertial/EuRoC.yaml /datasets/MH_01_easy ORB_SLAM3/Examples/Stereo-Inertial/EuRoC_TimeStamps/MH01.txt
install -m 644 CameraTrajectory.txt /output/orbslam/CameraTrajectory.txt
