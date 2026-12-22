# Lab 9 · Visual SLAM and trajectory evaluation

[Course home](../README.md) · [Download the submission ZIP](submission/Lab9_个人提交包_黄博宇_24020036026.zip) · [Member 5 evidence](evidence/D7/README.md) · [Reports](deliverables/README.md)

Boyu Huang · 24020036026 · Group 8 · Member 5

[English report](deliverables/LAB9_Visual_SLAM_Experiment_Report_EN.pdf) · [中文报告](deliverables/LAB9_视觉SLAM实验报告.pdf) · [中文导读](README.md) · [Reproduction](team/README.md)

## Individual work

Required tasks cover [D1 sparsity](deliverable_1.pdf), [D2 initialization](deliverable_2.pdf) and [D3 feature-based SLAM](deliverable_3.pdf). The optional answers cover [D4 direct methods](deliverable_4.pdf) and [D5 rotation-only optimization](deliverable_5.pdf). See pages 2–7.

## Required team work · 100 points

| Task | Points | Evidence | Pages |
| --- | ---: | --- | --- |
| Docker installation and builds | 10 | [Build log excerpts](team/output/logs/build-summary.txt) | 8, 15 |
| Kimera run | 20 | [Run summary](team/output/logs/run-summary.txt) | 8 |
| ORB-SLAM3 timestamp conversion | 10 | [Converter](team/fix_timestamps.py) | 9 |
| Plot and discuss the stereo trajectories | 30 | [Native paths](team/output/analysis/unaligned.png) | 10 |
| Ground truth and pose alignment | 30 | [Aligned paths](team/output/analysis/aligned.png) · [Paired errors](team/output/analysis/paired_pose_error.csv) | 9, 11–13 |

## My two team bonus tasks · 20 points

**Bonus 1. Run LDSO (+5 points).** I ran the left camera sequence, verified the [707 keyframes](evidence/D7/results.txt) and matched 692 to the reference within 10 ms.

**Bonus 2. Compare all three systems (+15 points).** I used Member 3’s reference and Member 4’s aligned stereo trajectories, applied camera extrinsics and estimated a global scale for LDSO. [Figure 10](evidence/D7/10_Three_systems.png) and the analysis are on page 14. The global scale is 1.51969 and the LDSO camera-center RMSE is 2.80 cm.

After installing the packages in team/requirements.txt, run python reproduce.py from team. It writes a fresh copy of the analysis under reproduced/ and leaves the recorded measurements intact. The raw image dataset is needed only for an estimator rerun.
