# 分工五 · 团队附加项 20 分

[返回提交目录](../../README.md) · [完整实验报告第 14 页](../../deliverables/LAB9_视觉SLAM实验报告.pdf)

## 附加项 1　运行 LDSO（+5 分）

黄博宇使用 [Dockerfile_LDSO](Dockerfile_LDSO) 构建单目环境。完整 cam0 序列输入共 3,682 幅图像，[运行摘要](run-summary.txt) 记录 3,681 帧。[关键帧轨迹](results.txt) 有 707 行，时间戳严格递增，跨度 183.30 s。按 10 ms 关联窗口匹配到 692 个真值时刻。

## 附加项 2　Kimera、ORB-SLAM3 与 LDSO 对比分析（+15 分）

使用成员 3 的[机体真值](../../team/output/analysis/ground_truth.tum)与成员 4 的[双目结果](../../team/output/analysis/aligned.png)。用[左目外参](cam0_sensor.yaml)计算相机中心，针对 LDSO 拟合全局尺度 1.51969。对同一组 692 个关键帧，仅做刚体对齐时位置 RMSE 为 156.98 cm，Sim(3) 对齐后为 2.80 cm。

[三系统对比图](10_Three_systems.png)中，校正后的 LDSO 与 ORB-SLAM3 贴近主要环路，Kimera 末段高度偏差更大。LDSO 另拟合了尺度，且使用不同的采样时刻和参考原点，不能用一个 RMSE 直接排名。

[逐点误差（秒、米）](ldso_position_error.csv) · [复算程序](../../team/reproduce.py) · [全部指标](../../team/summary.json)
