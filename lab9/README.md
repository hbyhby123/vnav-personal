# Lab 9　视觉 SLAM 与轨迹评估

[返回课程首页](../README.md) · [中文报告](deliverables/LAB9_视觉SLAM实验报告.pdf) · [English report](deliverables/LAB9_Visual_SLAM_Experiment_Report_EN.pdf) · [English guide](README_EN.md) · [报告索引](deliverables/README.md)

[完整个人提交包 ZIP](submission/Lab9_个人提交包_黄博宇_24020036026.zip) · [分工五实验材料](evidence/D7/README.md) · [三系统对比图](evidence/D7/10_Three_systems.png)

## 第 8 组 · 黄博宇负责分工五

我负责 D7 的 LDSO 运行与三系统对比。第 1 页说明团队分工，第 14 页给出三系统轨迹图、尺度校正和误差分析，第 15 页列出复现命令。

| 工作 | 核验材料 |
| --- | --- |
| 搭建 LDSO 环境，运行 MH_01_easy 全序列 | [Docker 配置](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/Dockerfile_LDSO) · [运行摘要](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/output/logs/run-summary.txt) |
| 检查 707 个关键帧，按 10 ms 窗口匹配到 692 个真值位姿 | [原始轨迹](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/output/ldso/results.txt) · [成员 3 整理的真值](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/output/analysis/ground_truth.tum) |
| 处理单目尺度及相机与机体的坐标变换 | [左相机外参](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/output/analysis/cam0_sensor.yaml) · [评估脚本](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/evaluate.py) |
| 结合成员 4 的双系统对齐结果，与 ORB-SLAM3 和 Kimera-VIO 比较 | [团队报告第 3 页](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/results.pdf) · [完整报告第 14 页](deliverables/LAB9_视觉SLAM实验报告.pdf) |

对同一批匹配关键帧，估计全局尺度后，LDSO 的位置 RMSE 从 156.98 cm 降至 2.80 cm。双目系统和单目系统的采样时刻、参考原点及拟合自由度不同，不能直接据此排名。

## 个人题解

| 交付项 | 内容 | 完整报告页码 |
| --- | --- | --- |
| [D1](deliverable_1.pdf) | 信息矩阵与边缘化 | 2–4 |
| [D2](deliverable_2.pdf) | 位姿图初始化 | 4 |
| [D3](deliverable_3.pdf) | ORB-SLAM 与闭环验证 | 5 |
| [D4](deliverable_4.pdf) | 直接法与鲁棒性（选做） | 6 |
| [D5](deliverable_5.pdf) | 仅含旋转的等价优化问题（选做） | 7 |

[团队实验与复现说明](https://github.com/hbyhby123/vnav-codes/blob/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9/README.md) · [全课程报告索引](../docs/报告与证据索引.md)
