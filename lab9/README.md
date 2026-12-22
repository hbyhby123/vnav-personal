# Lab 9　视觉 SLAM 与轨迹评估

[返回课程首页](../README.md) · [完整个人提交包 ZIP](submission/Lab9_个人提交包_黄博宇_24020036026.zip) · [分工五实验材料](evidence/D7/README.md) · [报告索引](deliverables/README.md)

黄博宇 · 24020036026 · 2024级计算机科学与技术（中外合作办学）1班 · 第 8 组

[中文报告](deliverables/LAB9_视觉SLAM实验报告.pdf) · [English report](deliverables/LAB9_Visual_SLAM_Experiment_Report_EN.pdf) · [English guide](README_EN.md) · [复算说明](team/README.md) · [现场演示](演示说明.md)

**我的分工是成员 5，负责两项团队附加任务。** 第 1 页列出评分要求和分工，第 14 页给出 LDSO 运行记录、三系统对比图及分析。两份报告各 15 页。以下分值为老师公布的评分标准。

## 个人部分

| 类别 | 交付内容 | 报告页 |
| --- | --- | --- |
| 必做 | [D1 信息矩阵与边缘化](deliverable_1.pdf) | 2–4 |
| 必做 | [D2 位姿图初始化](deliverable_2.pdf) | 4 |
| 必做 | [D3 特征法与闭环验证](deliverable_3.pdf) | 5 |
| 选做 | [D4 直接法与鲁棒性](deliverable_4.pdf) | 6 |
| 选做 | [D5 旋转优化证明](deliverable_5.pdf) | 7 |

## 团队必做 · 100 分

| 项目 | 分值 | 报告页 | 本地材料 |
| --- | ---: | --- | --- |
| Docker 安装与构建 | 10 | 8、15 | [Docker 版本](team/output/logs/docker-version.txt) · [构建摘要](team/output/logs/build-summary.txt) · [运行脚本](team/run_full.sh) |
| Kimera 全序列运行 | 20 | 8 | [运行记录](team/output/logs/run-summary.txt) · [原始轨迹](team/output/kimera/traj_vio.csv) |
| ORB-SLAM3 时间戳修复 | 10 | 9 | [转换代码](team/fix_timestamps.py) · [原始轨迹](team/output/orbslam/CameraTrajectory.txt) |
| 双轨迹绘图与差异分析 | 30 | 10 | [原始轨迹图](team/output/analysis/unaligned.png) · [绘图代码](team/evaluate.py) |
| 真值比较与姿态对齐 | 30 | 9、11–13 | [对齐图](team/output/analysis/aligned.png) · [配对位置与角度误差](team/output/analysis/paired_pose_error.csv) · [汇总](team/summary.json) |

## 团队附加项 · 分工五 · 共 20 分

| 项目 | 分值 | 交付证据 |
| --- | ---: | --- |
| 附加项 1　运行 LDSO | +5 | [构建配置](team/Dockerfile_LDSO) · [707 个关键帧](evidence/D7/results.txt) · [日志](evidence/D7/run-summary.txt) |
| 附加项 2　三系统对比分析 | +15 | [图 10](evidence/D7/10_Three_systems.png) · [误差数据](evidence/D7/ldso_position_error.csv) · [分工说明](evidence/D7/README.md) |

我使用成员 3 整理的真值及成员 4 的双系统对齐结果，处理单目尺度和相机外参，绘制三系统对比图。692 个匹配关键帧的尺度系数为 1.51969，位置 RMSE 为 2.80 cm。双目系统的采样、原点与尺度约束不同，不能仅按这三个数值排名。

## 复算入口

在 team 目录安装依赖后执行 python reproduce.py。包内已提供原始轨迹、真值、标定和完整评估代码，复算无需下载图像。若要重新运行三个 SLAM 系统，需要 Docker 和 EuRoC MH_01_easy 原始图像、IMU 数据。详见[复算与运行说明](team/README.md)。

[团队实验原始版本](https://github.com/hbyhby123/vnav-codes/tree/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9) · [个人仓库](https://github.com/hbyhby123/vnav-personal/tree/master/lab9)
