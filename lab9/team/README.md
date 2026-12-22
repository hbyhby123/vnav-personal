# Lab 9 · 复算与运行说明

[团队结果 PDF](results.pdf) · [位置和姿态指标](summary.json) · [原始团队版本](https://github.com/hbyhby123/vnav-codes/tree/234f7c886ec000eec85b0f7dc58ca1bb2f641163/lab9)

## 使用提交包中的轨迹复算

在当前目录创建 Python 环境。依赖安装完成后即可离线评估。以下命令适用于 Linux 或 WSL。

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py
~~~

Windows PowerShell 可在此目录执行以下命令。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe reproduce.py
~~~

[reproduce.py](reproduce.py) 把轨迹和标定复制到 reproduced/，调用 [fix_timestamps.py](fix_timestamps.py) 和 [evaluate.py](evaluate.py)，生成三张轨迹图、位置误差、姿态误差与补充统计。新结果在 reproduced/summary.json、reproduced/results.pdf 和 reproduced/output/analysis/。已提交的输入保持不变。

| 核验项 | 对照结果 |
| --- | --- |
| 双目方法的共有真值时刻 | 847 |
| ORB-SLAM3 / Kimera-VIO 配对位置 RMSE | 4.56 / 16.80 cm |
| ORB-SLAM3 / Kimera-VIO 配对姿态角 RMSE | 1.27° / 2.37° |
| 附加项 1（+5 分） | LDSO 707 个关键帧，匹配 692 个 |
| 附加项 2（+15 分） | 三系统对比，LDSO 尺度 1.51969，位置 RMSE 2.80 cm |

双目姿态沿用位置配准得到的 SE(3) 旋转。逐时刻计算真值旋转的逆与对齐后估计旋转的乘积，取最短旋转角，再计算均方根。姿态角误差单位为度。原始轨迹、标定和环境记录分别位于 output/ 下的 orbslam、kimera、ldso、analysis 和 logs 目录。

## 从原始图像运行估计器

请在目录副本中运行，以保留提交时的原始轨迹。需要可用的 Docker Engine、构建依赖所需的网络以及 [EuRoC ASL 数据集](https://doi.org/10.3929/ethz-b-000690084)。数据根目录应含 MH_01_easy/mav0 下的 cam0、cam1、imu0 和 state_groundtruth_estimate0。压缩包不含原始图像或 Docker 镜像。

~~~bash
DATA="$HOME/datasets/vnav"
docker info
bash run_full.sh "$DATA"
docker build -f Dockerfile_LDSO -t ldso:latest .
mkdir -p output/ldso
bash run_docker.sh ldso:latest "$DATA"
python reproduce.py
~~~

run_full.sh 先检查 3,682 对同步图像，再依次构建并运行 ORB-SLAM3 和 Kimera。最后两条 Docker 命令使用 ORB-SLAM3 基础镜像执行分工五的 LDSO 任务。Kimera 从第 0 帧开始，采用 IMU 初始化、双目帧间约束、每次 3 轮后端优化和 0.50 s 关键帧最大间隔，关闭闭环。原课程第 50 帧配置的结果未用于本次报告。

[构建摘要](output/logs/build-summary.txt) · [运行日志](output/logs/run-summary.txt) · [数据来源](output/logs/dataset-source.txt) · [依赖清单](requirements.txt)

## English quick start

From this directory, install requirements.txt and run python reproduce.py. No Docker service or image data is needed for the recorded-trajectory evaluation. Compare reproduced/summary.json against summary.json. Use the image-based commands only in a working copy with the EuRoC ASL archive and Docker. The commands write new estimator trajectories to output/.
