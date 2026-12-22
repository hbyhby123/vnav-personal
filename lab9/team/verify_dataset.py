"""Check that the complete MH_01_easy stereo dataset is available."""
import csv
from pathlib import Path
import sys

FRAMES = 3682
FIRST = 1403636579763555584
LAST = 1403636763813555456


def images(camera):
    with (camera / "data.csv").open(newline="", encoding="utf-8") as file:
        lines = csv.reader(file)
        next(lines)
        timestamps = []
        for stamp, filename in lines:
            if not (camera / "data" / filename).is_file():
                raise FileNotFoundError(camera / "data" / filename)
            timestamps.append(int(stamp))
    if len(timestamps) != FRAMES or timestamps[0] != FIRST or timestamps[-1] != LAST:
        raise ValueError(f"{camera}: expected the full {FRAMES}-frame MH_01_easy sequence")
    return timestamps


def verify(sequence):
    left = images(sequence / "cam0")
    right = images(sequence / "cam1")
    if left != right:
        raise ValueError("Stereo camera timestamps differ")
    for name in ("imu0", "state_groundtruth_estimate0"):
        data = sequence / name / "data.csv"
        if data.stat().st_size == 0:
            raise ValueError(f"Empty file {data}")
    print(f"Verified {FRAMES} synchronized stereo pairs, {(LAST - FIRST) / 1e9:.2f} seconds.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
