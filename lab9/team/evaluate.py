"""Evaluate Lab 9 trajectories and generate the team PDF with evo."""
import argparse
import copy
import csv
from html import escape
from pathlib import Path

import evo
from evo.core import sync, trajectory
from evo.tools import file_interface
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, PageBreak, Table, TableStyle

from fix_timestamps import convert

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"


def validate(estimate, name):
    timestamps = estimate.timestamps
    if len(timestamps) < 3 or not np.all(np.isfinite(timestamps)):
        raise ValueError(f"{name}: fewer than three poses or non-finite timestamps")
    if not np.isfinite(estimate.positions_xyz).all():
        raise ValueError(f"{name}: non-finite position")
    orientations = estimate.orientations_quat_wxyz
    norms = np.linalg.norm(orientations, axis=1)
    if not np.all(np.isfinite(norms) & (np.abs(norms - 1) <= .01)):
        raise ValueError(f"{name}: non-finite quaternion or norm too far from one")
    # EuRoC and Kimera log slightly non-unit quaternions. Normalize direction before constructing SO(3).
    normalized = trajectory.PoseTrajectory3D(
        positions_xyz=estimate.positions_xyz,
        orientations_quat_wxyz=orientations / norms[:, None],
        timestamps=timestamps,
    )
    valid, details = normalized.check()
    if not valid:
        raise ValueError(f"{name}: invalid pose trajectory {details}")
    return normalized


def plot(paths, title, destination):
    figure, axes = plt.subplots(1, 2, figsize=(9, 3.65), layout="constrained")
    for name, trajectory, color in paths:
        points = trajectory.positions_xyz
        for ax, dim, label in zip(axes, (1, 2), ("Y", "Z")):
            ax.plot(points[:, 0], points[:, dim], label=name, color=color,
                    ls="--" if name == "Ground truth" else "-", lw=1.3)
            ax.scatter(points[0, 0], points[0, dim], color=color, s=10)
            ax.set(xlabel="X (m)", ylabel=f"{label} (m)", aspect="equal")
            ax.grid(alpha=.2)
    axes[0].legend(fontsize=8)
    figure.suptitle(title)
    figure.savefig(destination, dpi=190)
    plt.close(figure)


def rmse(errors):
    return float(np.sqrt(np.mean(np.square(errors))))


def fit(estimate, reference, tolerance, correct_scale):
    matched_ref, matched_est = sync.associate_trajectories(reference, estimate, max_diff=tolerance)
    if matched_est.num_poses < 3:
        raise ValueError("Need at least three synchronized poses for alignment")
    rotation, translation, scale = matched_est.align(matched_ref, correct_scale=correct_scale)
    aligned = copy.deepcopy(estimate)
    aligned.scale(scale)
    transform = np.eye(4)
    transform[:3, :3] = rotation
    transform[:3, 3] = translation
    aligned.transform(transform)
    errors = np.linalg.norm(matched_est.positions_xyz - matched_ref.positions_xyz, axis=1)
    return aligned, matched_ref.timestamps, errors, scale


def make_report(path, raw_path, aligned_path, args, stats, shared, raw_sizes):
    styles = getSampleStyleSheet()
    styles["Normal"].leading = 15
    styles["Title"].textColor = colors.HexColor("#183349")
    styles["Heading2"].textColor = colors.HexColor("#126d72")
    def paragraph(value, style="Normal"):
        return Paragraph(value, styles[style])
    def picture(location):
        return Image(str(location), width=500, height=203)
    def table(values, widths):
        return Table(values, colWidths=widths, style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e4f0f1")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("LINEBELOW", (0, 0), (-1, 0), .5, colors.HexColor("#126d72")),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
    orb_raw, kim_raw = raw_sizes[:2]
    story = [
        paragraph("VNAV 16.485 / LAB 9 / TEAM", "Heading2"),
        paragraph("Visual-inertial SLAM on EuRoC", "Title"),
        paragraph(f"<b>Sequence</b> MH_01_easy &nbsp;&nbsp; <b>evo</b> {evo.__version__}"),
        paragraph(f"<b>Run provenance</b> {escape(args.provenance)}"),
        Spacer(1, 12),
        paragraph("<b>Required setup.</b> Docker and image builds (10 points), Kimera-VIO execution (20 points) and ORB-SLAM3 timestamp correction (10 points). See output/logs/ and fix_timestamps.py."),
        paragraph("1. Native trajectories and their differences (30 points)", "Heading2"),
        picture(raw_path),
        paragraph("The dots mark the first available poses. The estimates are displayed in their native coordinate systems. An offset or change in orientation in this overlay can arise from different coordinate origins or axes."),
        Spacer(1, 8),
        table([["Method", "Output poses", "Span (s)", "XYZ extent (m)"]] + [
            [name, str(count), f"{duration:.2f}", ", ".join(f"{value:.2f}" for value in extent)]
            for name, count, duration, extent in raw_sizes[:2]
        ], [120, 90, 90, 175]),
        Spacer(1, 10),
        paragraph("The XZ panel highlights different native axis conventions. The two paths leave nearby origins and spread along different directions. Coordinate-wise extents depend on axis orientation. The output pose count depends on the logging rate as well as tracking availability."),
        paragraph(f"ORB-SLAM3 and Kimera-VIO save {orb_raw[1]} and {kim_raw[1]} poses, respectively. Their trajectory spans differ by {abs(orb_raw[2]-kim_raw[2]):.2f} s."),
        PageBreak(),
        paragraph("2. Ground truth and pose alignment (30 points)", "Heading2"),
        picture(aligned_path),
        paragraph(f"Each estimate is synchronized to the EuRoC reference with a {args.tolerance * 1000:g} ms tolerance. evo fits a least-squares rigid transformation for both stereo-inertial methods. Position error is the Euclidean distance for each associated pair."),
        Spacer(1, 8),
        table([["Method", "Matched", "RMSE (m)", "Median (m)", "Max (m)", "Scale"]] + [
            [name, str(len(errors)), f"{rmse(errors):.3f}", f"{np.median(errors):.3f}",
             f"{np.max(errors):.3f}", f"{scale:.3f}"]
            for name, (timestamps, errors, scale) in stats.items()
        ], [116, 73, 76, 76, 68, 65]),
        Spacer(1, 10),
    ]
    if shared:
        count, orb, kimera = shared
        order = "ORB-SLAM3" if orb < kimera else "Kimera-VIO"
        if np.isclose(orb, kimera, atol=.0005):
            comparison = "The two systems have similar position RMSE within 0.5 mm."
        else:
            comparison = f"{order} has the lower position RMSE on the shared timestamps in this run."
        story.append(paragraph(f"On {count} shared reference timestamps after the separate fits, the position RMSE is {orb:.3f} m for ORB-SLAM3 and {kimera:.3f} m for Kimera-VIO. {comparison}"))
    else:
        story.append(paragraph("The associations have no common reference timestamps, so only the per-method errors are reported."))
    for name, (timestamps, errors, _) in stats.items():
        worst = int(np.argmax(errors))
        elapsed = timestamps[worst] - timestamps[0]
        story.append(paragraph(f"{name} reaches its largest associated position error of {errors[worst]:.3f} m at {elapsed:.1f} s after its first matched pose."))
    story.append(paragraph("The aligned paths follow the same large loops. The XZ projection reveals a larger late departure for Kimera. The last stretch shows a larger separation in height than the XY projection alone suggests."))
    if args.ldso:
        story.extend([PageBreak(), paragraph("Team bonus  |  Member 5  |  LDSO and three-system comparison", "Heading2"),
                      paragraph(f"<b>Bonus 1. Run LDSO (+5 points).</b> The left-camera run produced {raw_sizes[2][1]} keyframes. Of these, {len(stats['LDSO'][1])} matched the reference. See output/ldso/results.txt."),
                      Spacer(1,8),
                      paragraph("<b>Bonus 2. Compare ORB-SLAM3, Kimera-VIO and LDSO (+15 points).</b>"),
                      picture(aligned_path.parent / "aligned_with_ldso.png")])
        camera_note = "LDSO is evaluated against the reference camera center computed using EuRoC body-to-camera calibration." if args.camera_calibration else "LDSO estimates the camera center. Its error against the body reference may include the camera-to-body lever arm."
        story.append(paragraph(f"LDSO uses Sim(3) alignment because monocular estimation leaves global scale unobservable. The preceding table reports the fitted scale. {camera_note} On this run, the corrected LDSO and ORB-SLAM3 paths follow the main loops closely. Kimera departs more visibly in height near the end. Its error uses a sparser set of keyframes and an additional fitted scale, which changes the basis for comparison with the stereo-inertial estimates."))
    story.extend([
        Spacer(1, 8),
        paragraph("A single run combines the effects of initialization, tracking and back-end settings. Kimera starts at frame zero, initializes from IMU data, uses stereo between-factors and has loop closure disabled. ORB-SLAM3 initializes its own state. The association window and output spans limit which samples enter each error statistic."),
        paragraph('<link href="https://vnav.mit.edu/labs_2023/lab9/exercises.html">MIT VNAV Lab 9</link> · <link href="https://doi.org/10.3929/ethz-b-000690084">EuRoC MAV Dataset</link> · <link href="https://github.com/MichaelGrupp/evo">evo</link>'),
    ])
    SimpleDocTemplate(str(path), pagesize=(595.28, 841.89), rightMargin=46, leftMargin=46, topMargin=42).build(story)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ground_truth", type=Path, help="EuRoC ground-truth CSV or TUM file")
    parser.add_argument("--ldso", type=Path, help="LDSO TUM results.txt with timestamps in seconds")
    parser.add_argument("--camera-calibration", type=Path, help="optional EuRoC cam0/sensor.yaml for LDSO")
    parser.add_argument("--tolerance", type=float, default=.01, help="association tolerance in seconds")
    parser.add_argument("--provenance", default="Supplied trajectory files. See the corresponding run records.")
    args = parser.parse_args()
    if not np.isfinite(args.tolerance) or args.tolerance <= 0:
        parser.error("--tolerance must be positive and finite")
    convert(OUTPUT)
    read_tum = file_interface.read_tum_trajectory_file
    reference = validate((file_interface.read_euroc_csv_trajectory if args.ground_truth.suffix.lower() == ".csv" else read_tum)(args.ground_truth), "ground truth")
    analysis = OUTPUT / "analysis"
    analysis.mkdir(parents=True, exist_ok=True)
    file_interface.write_tum_trajectory_file(analysis / "ground_truth.tum", reference)
    methods = [
        ("ORB-SLAM3", OUTPUT / "orbslam/orb_slam3.txt", "#176bb1"),
        ("Kimera-VIO", OUTPUT / "kimera/kimera.txt", "#db6b13"),
    ]
    if args.ldso:
        cleaned = analysis / "ldso.tum"
        lines = args.ldso.read_text(encoding="utf-8").replace("\x08", "").splitlines()
        cleaned.write_text("".join(" ".join(line.split()) + "\n" for line in lines if line.strip()), encoding="utf-8")
        methods.append(("LDSO", cleaned, "#167d68"))
    camera_reference = reference
    if args.ldso:
        default_calib = args.ground_truth.parent.parent / "cam0/sensor.yaml"
        if args.camera_calibration is None and default_calib.is_file():
            args.camera_calibration = default_calib
        if args.camera_calibration:
            calibration = yaml.safe_load(args.camera_calibration.read_text(encoding="utf-8"))
            body_to_camera = np.asarray(calibration["T_BS"]["data"]).reshape(4, 4)
            camera_reference = trajectory.PoseTrajectory3D(
                poses_se3=[pose @ body_to_camera for pose in reference.poses_se3],
                timestamps=reference.timestamps,
            )
    raw_paths, raw_sizes = [], []
    aligned_paths = [("Ground truth", reference, "#515963")]
    stats = {}
    for name, path, color in methods:
        estimate = validate(read_tum(path), name)
        target = camera_reference if name == "LDSO" else reference
        aligned, timestamps, errors, scale = fit(estimate, target, args.tolerance, name == "LDSO")
        raw_paths.append((name, estimate, color))
        aligned_paths.append((name, aligned, color))
        raw_sizes.append((name, estimate.num_poses, np.ptp(estimate.timestamps), np.ptp(estimate.positions_xyz, axis=0)))
        stats[name] = (timestamps, errors, scale)
        file_interface.write_tum_trajectory_file(analysis / f"{name.lower()}_aligned.tum", aligned)

    orb_t, orb_e, _ = stats["ORB-SLAM3"]
    kim_t, kim_e, _ = stats["Kimera-VIO"]
    common, oi, ki = np.intersect1d(orb_t, kim_t, return_indices=True)
    shared = (len(common), rmse(orb_e[oi]), rmse(kim_e[ki])) if len(common) else None
    with (analysis / "position_error.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("method", "reference_timestamp_s", "position_error_m"))
        for name, (timestamps, errors, _) in stats.items():
            writer.writerows((name, f"{timestamp:.9f}", f"{error:.9f}") for timestamp, error in zip(timestamps, errors))
    raw_path, aligned_path = analysis / "unaligned.png", analysis / "aligned.png"
    plot(raw_paths[:2], "MH_01_easy / native frames", raw_path)
    plot(aligned_paths[:3], "MH_01_easy / rigid alignment to the EuRoC reference", aligned_path)
    if args.ldso:
        plot(aligned_paths, "MH_01_easy / LDSO with scale correction", analysis / "aligned_with_ldso.png")
    make_report(ROOT / "results.pdf", raw_path, aligned_path, args, stats, shared, raw_sizes)


if __name__ == "__main__":
    main()
