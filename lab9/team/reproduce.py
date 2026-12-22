"""Re-evaluate the packaged EuRoC trajectories, including both bonus tasks.

Run with python reproduce.py. All generated files are under reproduced/.
The recorded trajectories, calibration and team report remain unchanged.
"""
from pathlib import Path
import csv
import json
import shutil
import subprocess
import sys

import numpy as np
import yaml
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'reproduced'
OUT = DEST / 'output'
ANALYSIS = OUT / 'analysis'
INPUTS = [
    'orbslam/CameraTrajectory.txt',
    'kimera/traj_vio.csv',
    'ldso/results.txt',
    'analysis/ground_truth.tum',
    'analysis/cam0_sensor.yaml',
]


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def match(t, reference, tolerance=0.01):
    """Pair each estimate with its nearest reference sample within 10 ms."""
    right = np.searchsorted(reference, t).clip(1, len(reference) - 1)
    left = right - 1
    ix = np.where(abs(reference[left] - t) <= abs(reference[right] - t), left, right)
    valid = abs(reference[ix] - t) <= tolerance
    return valid, ix[valid]


def refit(points, reference, scale_allowed=False):
    """Fit a proper rotation and translation, with an optional global scale."""
    x = points - points.mean(axis=0)
    y = reference - reference.mean(axis=0)
    u, singular, vt = np.linalg.svd(x.T @ y)
    correction = np.array([1., 1., np.sign(np.linalg.det(u @ vt))])
    scale = float((singular @ correction) / np.sum(x*x)) if scale_allowed else 1.
    aligned = scale * (x @ u @ np.diag(correction) @ vt) + reference.mean(axis=0)
    return scale, rms(np.linalg.norm(aligned - reference, axis=1) * 100)


def analyze():
    gt = np.loadtxt(ANALYSIS / 'ground_truth.tum')
    gt_rot = Rotation.from_quat(gt[:, 4:8])
    ref_t = gt[:, 0]
    states = {}
    metrics = {}
    for name in ('orb-slam3', 'kimera-vio'):
        z = np.loadtxt(ANALYSIS / (name + '_aligned.tum'))
        valid, j = match(z[:, 0], ref_t)
        # The evaluator has already applied the global SE(3) fit to each pose.
        residual = (z[valid, 1:4] - gt[j, 1:4]) * 100.
        angle = np.degrees((gt_rot[j].inv() * Rotation.from_quat(z[valid, 4:8])).magnitude())
        states[name] = (j, residual, angle)
        metrics[name] = dict(outputs=len(z), matched=len(j),
                             position_rmse_cm=rms(np.linalg.norm(residual, axis=1)),
                             angle_rmse_deg=rms(angle))

    common, oi, ki = np.intersect1d(states['orb-slam3'][0], states['kimera-vio'][0],
                                    return_indices=True)
    table = [ref_t[common]]
    header = ['reference_timestamp_s']
    elapsed = ref_t[common] - 1403636579.763555584
    metrics['shared_count'] = len(common)
    for name, ix in [('orb-slam3', oi), ('kimera-vio', ki)]:
        _, xyz, ang = states[name]
        delta, theta = xyz[ix], ang[ix]
        e = np.linalg.norm(delta, axis=1)
        table.extend([e, theta])
        header.extend([name + '_cm', name + '_deg'])
        original = gt[common, 1:4]
        stats = dict(position_rmse_cm=rms(e), angle_rmse_deg=rms(theta),
                     median_cm=float(np.median(e)), p95_cm=float(np.percentile(e, 95)),
                     axis_rmse_cm=np.sqrt((delta**2).mean(axis=0)).tolist(),
                     refit_rmse_cm=refit(original + delta/100, original)[1])
        intervals = {}
        for lo, hi in [(0, 60), (60, 120), (120, 160), (160, 185)]:
            mask = (elapsed >= lo) & (elapsed < hi)
            intervals[f'{lo}-{hi}s'] = dict(pairs=int(mask.sum()), rmse_cm=rms(e[mask]),
                squared_error_share=float((e[mask]**2).sum() / (e**2).sum()))
        stats['intervals'] = intervals
        lags = {}
        for gap in (1, 5, 10):
            idx = np.searchsorted(elapsed, elapsed + gap - .0001)
            mask = (idx < len(elapsed)) & (abs(elapsed[idx.clip(0,len(elapsed)-1)] - elapsed - gap) < .0001)
            diff = delta[idx[mask]] - delta[mask]
            lags[str(gap)+'s'] = dict(pairs=len(diff), rmse_cm=rms(np.linalg.norm(diff, axis=1)))
        stats['displacement'] = lags
        metrics[name]['shared'] = stats

    with (ANALYSIS / 'paired_pose_error.csv').open('w', newline='', encoding='utf8') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(zip(*table))
    metrics['orb_lower_position_error'] = int((table[1] < table[3]).sum())
    calibration = yaml.safe_load((ANALYSIS/'cam0_sensor.yaml').read_text(encoding='utf8'))
    T_BC = np.array(calibration['T_BS']['data']).reshape(4, 4)
    z = np.loadtxt(ANALYSIS / 'ldso.tum')
    valid, j = match(z[:, 0], ref_t)
    positions = z[valid, 1:4]
    body = gt[j, 1:4]
    camera = body + gt_rot[j].apply(T_BC[:3, 3])
    scale, sim = refit(positions, camera, True)
    body_scale, diagnostic = refit(positions, body, True)
    metrics['ldso'] = dict(outputs=len(z), matched=len(j), fitted_scale=scale,
        camera_se3_rmse_cm=refit(positions, camera)[1], camera_sim3_rmse_cm=sim,
        body_scale=body_scale, body_sim3_rmse_cm=diagnostic,
        keyframe_span_s=float(np.ptp(z[:, 0])))
    (DEST/'summary.json').write_text(json.dumps(metrics, indent=2, allow_nan=False)+'\n', encoding='utf8')
    print('Shared timestamps:',len(common))
    for name in states:
        values = metrics[name]['shared']
        print(name, 'paired position RMSE %.2f cm, angle RMSE %.2f deg' %
              (values['position_rmse_cm'], values['angle_rmse_deg']))
    print('LDSO: %d keyframes, %d matches, scale %.5f, RMSE %.2f cm' % (len(z), len(j), scale, sim))


def main():
    for rel in INPUTS:
        target = OUT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'output' / rel, target)
    for script in ('evaluate.py', 'fix_timestamps.py'):
        shutil.copyfile(ROOT / script, DEST / script)
    subprocess.run([sys.executable, 'evaluate.py', 'output/analysis/ground_truth.tum',
                    '--ldso', 'output/ldso/results.txt', '--camera-calibration',
                    'output/analysis/cam0_sensor.yaml', '--provenance',
                    'Evaluation of recorded MH_01_easy trajectories with IMU-initialized Kimera from frame zero.'],
                   cwd=DEST, check=True)
    analyze()


if __name__ == '__main__':
    main()
