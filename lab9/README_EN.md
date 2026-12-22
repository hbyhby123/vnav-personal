# Lab 9 · Visual SLAM and trajectory evaluation

[Course home](../README.md) · [中文导读](README.md) · [English report](deliverables/LAB9_Visual_SLAM_Experiment_Report_EN.pdf) · [中文报告](deliverables/LAB9_视觉SLAM实验报告.pdf)

[Download the individual submission](submission/Lab9_个人提交包_黄博宇_24020036026.zip) · [Member 5 evidence](evidence/D7/README.md) · [Three-system plot](evidence/D7/10_Three_systems.png)

## Group 8 · Boyu Huang · Member 5

I handled D7, the LDSO run and the three-system comparison. I built the [Docker environment](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/Dockerfile_LDSO), ran the MH_01_easy sequence and verified the [keyframe output](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/output/ldso/results.txt) against the [run log](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/output/logs/run-summary.txt). The 707 keyframes span 183.30 seconds. Of these, 692 matched the reference within 10 ms.

I used the [reference prepared by Member 3](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/output/analysis/ground_truth.tum) and the [camera extrinsic](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/output/analysis/cam0_sensor.yaml) to obtain camera-center poses. Fitting a global scale of 1.51969 reduced LDSO position RMSE from 156.98 cm to 2.80 cm. I combined the corrected path with Member 4’s aligned stereo estimates. Sampling, reference origins and alignment freedoms differ across the systems.

| Material | Report pages |
| --- | --- |
| [D1](deliverable_1.pdf) · [D2](deliverable_2.pdf) · [D3](deliverable_3.pdf) · [D4](deliverable_4.pdf) · [D5](deliverable_5.pdf) | 2–7 |
| [D6 · Stereo-inertial comparison](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/results.pdf) | 8–13 |
| [D7 · LDSO and the three trajectories](deliverables/LAB9_Visual_SLAM_Experiment_Report_EN.pdf) | 14 |
| [Reproduction instructions](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/README.md) · [Evaluation script](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/evaluate.py) | 15 |
