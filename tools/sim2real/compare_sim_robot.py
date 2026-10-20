#!/usr/bin/env python3
"""
Compare a sim2real sim CSV against a physical-robot CSV.

Both files use the 218-column schema written by
  scripts/g1_dance_logger.py             (robot, passive logger)
  g1-moves/sim_compare_logger.py --csv   (sim)

Columns: wall_time, elapsed, phase, roll, pitch, yaw, gyro_x..z,
pos_x..z, vel_x..z, then per joint (29 x 7):
<name>_q, _dq, _tau, _cmd, _error, _kp, _kd.

Robot rows are filtered to phase == "DANCING" and elapsed is rebased
so the first DANCING row is t=0 (the robot logger starts before the
dance and records IDLE/ENTER_POSE/RETURN_POSE phases around it).

Both sides are resampled onto a common 50 Hz grid spanning
min(T_sim, T_robot) seconds, then compared column by column.

Outputs in --out:
  report.md    human-readable report with retrain guidance
  report.json  machine-readable metrics
  report.npz   resampled series (grid, sim_q, robot_q, sim_cmd, robot_cmd)

Usage:
  python compare_sim_robot.py --sim sim.csv --robot robot.csv --out OUT
  python compare_sim_robot.py --sim sim.csv --out OUT --selftest

Exit codes: 0 ok, 3 missing/invalid inputs.
"""

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

DT = 0.02
N_JOINTS = 29

JOINT_NAMES = [
    "left_hip_pitch", "left_hip_roll", "left_hip_yaw",
    "left_knee", "left_ankle_pitch", "left_ankle_roll",
    "right_hip_pitch", "right_hip_roll", "right_hip_yaw",
    "right_knee", "right_ankle_pitch", "right_ankle_roll",
    "waist_yaw", "waist_roll", "waist_pitch",
    "left_shoulder_pitch", "left_shoulder_roll",
    "left_shoulder_yaw", "left_elbow",
    "left_wrist_roll", "left_wrist_pitch", "left_wrist_yaw",
    "right_shoulder_pitch", "right_shoulder_roll",
    "right_shoulder_yaw", "right_elbow",
    "right_wrist_roll", "right_wrist_pitch", "right_wrist_yaw",
]

# Verdict thresholds
CMD_BIAS_RAD = 0.05     # mean |cmd offset| above this => export/training bias
Q_RMSE_GOOD_RAD = 0.03  # mean joint q RMSE bands
Q_RMSE_MOD_RAD = 0.10


def die(msg, code=3):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def load_csv(path):
    """Load a 218-column sim2real CSV. Returns (header, data, phases).

    data columns: 0=wall_time, 1=elapsed, then the 215 numeric columns
    (phase dropped), so header column i (i>=3) is data column i-1.
    """
    path = Path(path)

    if not path.exists():
        die(f"CSV not found: {path}")

    with open(path, newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        rows = list(reader)

    if header is None or len(rows) == 0:
        die(f"CSV empty: {path}")

    if len(header) != 218:
        die(f"{path}: expected 218 columns, got {len(header)}")
    expected = [
        "wall_time", "elapsed", "phase", "roll", "pitch", "yaw",
        "gyro_x", "gyro_y", "gyro_z", "pos_x", "pos_y", "pos_z",
        "vel_x", "vel_y", "vel_z",
    ] + [f"{name}_{kind}" for name in JOINT_NAMES
         for kind in ("q", "dq", "tau", "cmd", "error", "kp", "kd")]
    if header != expected:
        die(f"{path}: header does not match the sim2real schema")

    data = np.empty((len(rows), 217), dtype=np.float64)
    phases = []

    for i, row in enumerate(rows):
        if len(row) != 218:
            die(f"{path}: row {i + 2} has {len(row)} columns, not 218")
        phases.append(row[2])
        try:
            data[i] = [float(value) for value in row[:2] + row[3:]]
        except ValueError:
            die(f"{path}: row {i + 2} contains non-numeric data")
        if not np.isfinite(data[i]).all():
            die(f"{path}: row {i + 2} contains non-finite data")

    if np.any(np.diff(data[:, 1]) <= 0):
        die(f"{path}: elapsed timestamps must be strictly increasing")

    return header, data, phases


def dcol(header_idx, name):
    """Map a header column name to a data-array column index."""
    i = header_idx[name]
    return i if i < 2 else i - 1


def dancing_rows(data, phases):
    """Filter to DANCING rows and rebase elapsed so first row is t=0."""
    mask = np.array([p == "DANCING" for p in phases])

    if not mask.any():
        die("no DANCING rows in CSV (is this a robot log?)")
    indices = np.flatnonzero(mask)
    if np.any(np.diff(indices) != 1):
        die("DANCING rows must form one continuous segment")

    rows = data[mask]
    t = rows[:, 1] - rows[0, 1]

    if t[-1] < 0.5:
        die(f"only {t[-1]:.2f} s of DANCING data")

    return t, rows


def resample_all(t, rows, grid):
    """Resample every numeric column onto the common grid."""
    out = np.empty((len(grid), rows.shape[1]), dtype=np.float64)

    for c in range(rows.shape[1]):
        out[:, c] = np.interp(grid, t, rows[:, c])

    return out


def compare(dance, sim_csv, robot_csv, out_dir):
    """Run the full comparison and write report.md/json/npz."""
    s_header, s_data, s_phases = load_csv(sim_csv)
    r_header, r_data, r_phases = load_csv(robot_csv)

    if s_header != r_header:
        die("sim and robot CSV headers differ")

    s_idx = {name: i for i, name in enumerate(s_header)}

    s_t, s_rows = dancing_rows(s_data, s_phases)
    r_t, r_rows = dancing_rows(r_data, r_phases)

    t_end = min(s_t[-1], r_t[-1])

    if t_end < 1.0:
        die(f"only {t_end:.2f} s of overlap between sim and robot")

    grid = np.arange(int(np.floor(t_end / DT)) + 1) * DT
    grid = grid[grid <= t_end]

    s_r = resample_all(s_t, s_rows, grid)
    r_r = resample_all(r_t, r_rows, grid)

    def series(rows, kind):
        idx = [dcol(s_idx, f"{nm}_{kind}") for nm in JOINT_NAMES]
        return rows[:, idx].T  # (29, n)

    q_s, q_r = series(s_r, "q"), series(r_r, "q")
    c_s, c_r = series(s_r, "cmd"), series(r_r, "cmd")
    t_s, t_r = series(s_r, "tau"), series(r_r, "tau")

    metrics = {
        "dance": dance,
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "sim_seconds": float(s_t[-1]),
        "robot_dancing_seconds": float(r_t[-1]),
        "compared_seconds": float(grid[-1]),
        "samples": int(len(grid)),
        "joints": [],
    }

    for j in range(N_JOINTS):
        dq = q_r[j] - q_s[j]
        dc = c_r[j] - c_s[j]
        dta = t_r[j] - t_s[j]

        metrics["joints"].append({
            "name": JOINT_NAMES[j],
            "q_rmse": float(np.sqrt(np.mean(dq * dq))),
            "q_mae": float(np.mean(np.abs(dq))),
            "q_max_abs": float(np.max(np.abs(dq))),
            "cmd_offset_mean": float(np.mean(dc)),
            "cmd_rmse": float(np.sqrt(np.mean(dc * dc))),
            "tau_rmse": float(np.sqrt(np.mean(dta * dta))),
        })

    def base_col(rows, name):
        return rows[:, dcol(s_idx, name)]

    base = {}

    for name in ("roll", "pitch"):
        base[f"sim_max_abs_{name}_deg"] = float(
            np.degrees(np.max(np.abs(base_col(s_r, name))))
        )
        base[f"robot_max_abs_{name}_deg"] = float(
            np.degrees(np.max(np.abs(base_col(r_r, name))))
        )

    for name in ("pos_x", "pos_y", "pos_z"):
        base[f"sim_range_{name}_m"] = float(
            np.max(base_col(s_r, name)) - np.min(base_col(s_r, name))
        )
        base[f"robot_range_{name}_m"] = float(
            np.max(base_col(r_r, name)) - np.min(base_col(r_r, name))
        )

    metrics["base"] = base

    q_rmse = np.array([m["q_rmse"] for m in metrics["joints"]])
    bias = np.array(
        [abs(m["cmd_offset_mean"]) for m in metrics["joints"]]
    )

    mean_q_rmse = float(q_rmse.mean())

    if mean_q_rmse <= Q_RMSE_GOOD_RAD:
        gap = "good"
    elif mean_q_rmse <= Q_RMSE_MOD_RAD:
        gap = "moderate"
    else:
        gap = "large"

    mean_bias = float(bias.mean())

    metrics["verdict"] = {
        "mean_q_rmse_rad": mean_q_rmse,
        "max_q_rmse_rad": float(q_rmse.max()),
        "max_q_rmse_joint": JOINT_NAMES[int(q_rmse.argmax())],
        "mean_abs_cmd_offset_rad": mean_bias,
        "bias_flag": bool(mean_bias > CMD_BIAS_RAD),
        "gap": gap,
    }

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    np.savez(
        out_dir / "report.npz",
        grid=grid,
        sim_q=q_s,
        robot_q=q_r,
        sim_cmd=c_s,
        robot_cmd=c_r,
    )

    (out_dir / "report.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False), encoding="utf-8"
    )

    write_report_md(out_dir / "report.md", metrics, sim_csv, robot_csv)
    print_verdict(metrics)

    return metrics


def write_report_md(path, m, sim_csv, robot_csv):
    v = m["verdict"]

    lines = [
        f"# Sim vs Robot comparison — {m['dance']}",
        "",
        f"Generated: {m['generated']}",
        "",
        f"- Sim log: `{sim_csv}` ({m['sim_seconds']:.2f} s DANCING)",
        f"- Robot log: `{robot_csv}` ({m['robot_dancing_seconds']:.2f} s DANCING)",
        f"- Compared: {m['compared_seconds']:.2f} s @ 50 Hz ({m['samples']} samples)",
        "",
        "## Verdict",
        "",
        f"- Gap: **{v['gap']}** (mean joint q RMSE {v['mean_q_rmse_rad']:.4f} rad)",
        f"- Worst joint: {v['max_q_rmse_joint']} (q RMSE {v['max_q_rmse_rad']:.4f} rad)",
        f"- Mean |cmd offset|: {v['mean_abs_cmd_offset_rad']:.4f} rad",
    ]

    if v["bias_flag"]:
        lines.append(
            "- **Systematic export bias flagged** (mean |cmd offset| > "
            f"{CMD_BIAS_RAD} rad). The robot is tracking a different target "
            "than the sim. Per HANDOFF §8, the ONNX export is the raw actor "
            "output, NOT the MJLab scaled+offset target (gap up to ~1.59 "
            "rad). Run the parity checker first: "
            "`~/projects/\"G1 Robot\"/mjlab-upstream/mjlab_compare_logger.py` "
            "(hardcoded J_Dance21_Blunt), or re-export with the scaled target."
        )

    lines += ["", "## Per-joint (resampled to common 50 Hz grid)", ""]
    lines.append(
        "| Joint | q RMSE (rad) | q MAE (rad) | q max absolute difference | "
        "cmd offset mean (rad) | cmd RMSE | tau RMSE |"
    )
    lines.append(
        "|---|---|---|---|---|---|---|"
    )

    for j in m["joints"]:
        lines.append(
            f"| {j['name']} | {j['q_rmse']:.4f} | {j['q_mae']:.4f} | "
            f"{j['q_max_abs']:.4f} | {j['cmd_offset_mean']:+.4f} | "
            f"{j['cmd_rmse']:.4f} | {j['tau_rmse']:.2f} |"
        )

    b = m["base"]
    lines += [
        "", "## Base motion", "",
        "| Quantity | Sim | Robot |",
        "|---|---|---|",
        f"| max absolute roll (deg) | {b['sim_max_abs_roll_deg']:.2f} | "
        f"{b['robot_max_abs_roll_deg']:.2f} |",
        f"| max absolute pitch (deg) | {b['sim_max_abs_pitch_deg']:.2f} | "
        f"{b['robot_max_abs_pitch_deg']:.2f} |",
        f"| pos_x range (m) | {b['sim_range_pos_x_m']:.3f} | "
        f"{b['robot_range_pos_x_m']:.3f} |",
        f"| pos_y range (m) | {b['sim_range_pos_y_m']:.3f} | "
        f"{b['robot_range_pos_y_m']:.3f} |",
        f"| pos_z range (m) | {b['sim_range_pos_z_m']:.3f} | "
        f"{b['robot_range_pos_z_m']:.3f} |",
        "", "## How to read this",
        "",
        f"- **q RMSE** — tracking gap: how far the robot's joints lag/differ "
        f"from the sim. Bands: < {Q_RMSE_GOOD_RAD} rad good, "
        f"{Q_RMSE_GOOD_RAD}–{Q_RMSE_MOD_RAD} moderate, > {Q_RMSE_MOD_RAD} large.",
        "- **cmd offset mean** — signed, per joint. Consistent sign across "
        "joints of one leg = the robot is tracking a shifted target (export "
        "bias, HANDOFF §8); scattered signs = dynamics gap (PD gains, friction, "
        "backlash).",
        "- **tau RMSE** — torque mismatch between the sim's PD controller and "
        "the robot's tau estimate. Informative only (different torque "
        "estimation paths).",
        "- **pos range** — how far the base drifts. Sim pos is start-relative; "
        "robot pos is the EKF world frame, so absolute values are not "
        "comparable — compare the RANGES.",
        "", "## If the gap is large",
        "",
        "1. Bias flag set → fix the export first (parity checker / re-export), "
        "then re-run this test.",
        "2. No bias, large q gap → retrain on the robot-relevant task. Use "
        "HANDOFF §7's template, substituting the matching 29-DOF tracking "
        "task for this dance (§7's example is the 23-DOF SingleLadies task — "
        "do NOT fabricate a task name). Keep `--agent.logger tensorboard` "
        "(W&B pydantic crash in RSL-RL 5.0.1).",
        "3. Small q gap, large tau gap → tune sim PD gains toward the robot's "
        "before trusting sim numbers.",
        "",
    ]

    path.write_text("\n".join(lines), encoding="utf-8")


def print_verdict(m):
    v = m["verdict"]
    print()
    print(f"Dance:      {m['dance']}")
    print(f"Compared:   {m['compared_seconds']:.2f} s @ 50 Hz")
    print(f"Gap:        {v['gap'].upper()}  "
          f"(mean q RMSE {v['mean_q_rmse_rad']:.4f} rad, "
          f"worst {v['max_q_rmse_joint']} {v['max_q_rmse_rad']:.4f})")
    print(f"Cmd offset: {v['mean_abs_cmd_offset_rad']:.4f} rad mean |.| "
          f"[bias flag: {'YES' if v['bias_flag'] else 'no'}]")


# Header column indices (218-col schema)
H_ROLL, H_PITCH, H_YAW = 3, 4, 5
H_GYRO = (6, 7, 8)
H_POS_X = 9
PRE_ROLL_S = 0.5


def selftest(sim_csv, out_dir, seed=0):
    """Build a fake 'robot' CSV from the sim CSV and run the compare.

    Seeded perturbations: q += N(0, 0.02); cmd += N(0, 0.015) plus a
    +0.03 bias on joints where j % 7 == 0; error column recomputed;
    rpy += N(0, 0.01); gyro += N(0, 0.05); pos_x += 0.05*t/T drift;
    0.5 s of IDLE rows prepended (exercises the DANCING rebase path).
    """
    rng = np.random.default_rng(seed)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    robot_csv = out_dir / "selftest_robot.csv"

    header, data, _phases = load_csv(sim_csv)
    n = len(data)
    t_max = float(data[-1, 1]) if n else 1.0

    def joint_data_col(j, k):
        # header 15 + 7j + k -> data col 14 + 7j + k
        return 14 + 7 * j + k

    out_rows = []
    first_wall = float(data[0, 0])

    # IDLE pre-roll: 0.5 s at 50 Hz, values from the first data row
    for i in range(int(round(PRE_ROLL_S / DT))):
        pre_t = i * DT
        row = list(data[0])
        row[0] = first_wall - PRE_ROLL_S + pre_t
        row[1] = pre_t
        out_rows.append(("IDLE", row))

    for i in range(n):
        row = data[i].astype(float).tolist()
        t = row[1]

        # base: rpy noise, gyro noise, pos_x drift
        for c in (H_ROLL - 1, H_PITCH - 1, H_YAW - 1):
            row[c] += rng.normal(0.0, 0.01)
        for c in (c_ - 1 for c_ in H_GYRO):
            row[c] += rng.normal(0.0, 0.05)
        row[H_POS_X - 1] += 0.05 * (t / t_max if t_max else 0.0)

        # joints
        for j in range(N_JOINTS):
            q = row[joint_data_col(j, 0)] + rng.normal(0.0, 0.02)
            cmd = row[joint_data_col(j, 3)] + rng.normal(0.0, 0.015)
            if j % 7 == 0:
                cmd += 0.03
            row[joint_data_col(j, 0)] = q
            row[joint_data_col(j, 3)] = cmd
            row[joint_data_col(j, 4)] = abs(cmd - q)

        row[0] += PRE_ROLL_S
        row[1] += PRE_ROLL_S
        out_rows.append(("DANCING", row))

    with open(robot_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for phase, row in out_rows:
            w.writerow(
                [f"{row[0]:.6f}", f"{row[1]:.6f}", phase]
                + [f"{v:.9g}" for v in row[2:]]
            )

    print(f"selftest: wrote {robot_csv} ({len(out_rows)} rows, "
          f"seed={seed})")
    compare("SELFTEST", str(sim_csv), str(robot_csv), out_dir)


def main():
    ap = argparse.ArgumentParser(
        description="Compare sim vs robot 218-col sim2real CSVs."
    )
    ap.add_argument("--sim", required=True, help="sim CSV (218 cols)")
    ap.add_argument("--robot", help="robot CSV (218 cols)")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--dance", default="dance", help="dance name label")
    ap.add_argument(
        "--selftest", nargs="?", const=0, type=int, default=None,
        metavar="SEED",
        help="run self-test: perturb the sim CSV into a fake robot CSV",
    )
    args = ap.parse_args()

    if args.selftest is not None:
        selftest(args.sim, args.out, seed=args.selftest)
        return

    if not args.robot:
        die("--robot is required unless --selftest is used")

    compare(args.dance, args.sim, args.robot, args.out)


if __name__ == "__main__":
    main()
