#!/usr/bin/env bash
set -euo pipefail
image="${1:?Usage: bash run_docker.sh IMAGE [DATASET_ROOT]}"
dataset_root="$(realpath "${2:-$HOME/datasets/vnav}")"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
mkdir -p output/{orbslam,kimera,logs}
mounts=(
    --mount "type=bind,src=$dataset_root,dst=/datasets,readonly"
    --mount "type=bind,src=$PWD/output,dst=/output"
    --mount "type=bind,src=$PWD/params,dst=/kimera_params,readonly"
)
gt_yaml="MH_01_easy/mav0/state_groundtruth_estimate0/sensor.yaml"
if [[ "$image" == kimera:* ]] && ! grep -q '^%YAML:' "$dataset_root/$gt_yaml"; then
    opencv_yaml="$(mktemp)"
    trap 'rm -f -- "$opencv_yaml"' EXIT
    (printf '%%YAML:1.0\n---\n'; cat -- "$dataset_root/$gt_yaml") > "$opencv_yaml"
    mounts+=(--mount "type=bind,src=$opencv_yaml,dst=/datasets/$gt_yaml,readonly")
fi
docker run --rm "${mounts[@]}" "$image"
