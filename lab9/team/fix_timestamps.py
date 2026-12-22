"""Convert ORB-SLAM3 nanoseconds and Kimera EuRoC CSV to TUM in seconds."""
from pathlib import Path

import numpy as np
from evo.tools import file_interface


def convert_orbslam(orb_dir: Path):
    orb = file_interface.read_tum_trajectory_file(orb_dir / "CameraTrajectory.txt")
    if len(orb.timestamps) == 0 or not np.all((orb.timestamps > 1e17) & (orb.timestamps < 1e20)):
        raise ValueError("Expected EuRoC epoch nanoseconds in CameraTrajectory.txt")
    orb.timestamps = orb.timestamps / 1e9
    file_interface.write_tum_trajectory_file(orb_dir / "orb_slam3.txt", orb)


def convert(output: Path):
    convert_orbslam(output / "orbslam")
    kimera_dir = output / "kimera"
    kimera = file_interface.read_euroc_csv_trajectory(kimera_dir / "traj_vio.csv")
    file_interface.write_tum_trajectory_file(kimera_dir / "kimera.txt", kimera)


if __name__ == "__main__":
    convert(Path(__file__).resolve().parent / "output")
