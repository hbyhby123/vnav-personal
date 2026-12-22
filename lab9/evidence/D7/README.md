# 分工五 · LDSO 运行与三系统对比

[返回 Lab 9](../../README.md) · [完整报告](../../deliverables/README.md)

黄博宇 · 第 8 组成员 5 · D7

| 文件 | 对应内容 |
| --- | --- |
| [三系统对比图](10_Three_systems.png) | 中英文报告第 14 页图 10 的中文版原图 |
| [运行摘要](run-summary.txt) | LDSO 日志记录 3,681 帧、707 个关键帧。文件同时保留双目系统的运行摘要。 |
| [关键帧轨迹](results.txt) | LDSO 原始输出，首末时间戳相隔 183.30 秒 |
| [左相机外参](cam0_sensor.yaml) | 将机体真值转换到左相机中心所用的标定 |
| [逐点位置误差](ldso_position_error.csv) | 692 个匹配点，时间戳单位为秒，误差单位为米 |
| [LDSO 构建文件](Dockerfile_LDSO) | 使用团队环境构建，运行命令见完整报告第 15 页 |

在同一组关键帧上，用 Sim(3) 对齐得到的全局尺度为 1.51969，位置 RMSE 为 2.80 cm。双目方法使用其他采样时刻及 SE(3) 对齐，不能按此数值直接排名。

本目录提供核验材料。完整复现实验所用的双目轨迹、真值及脚本见[团队仓库](https://github.com/hbyhby123/vnav-codes/tree/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9)。
