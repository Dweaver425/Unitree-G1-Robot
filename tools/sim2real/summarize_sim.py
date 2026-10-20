#!/usr/bin/env python3
"""Read-only simulation diagnostics; no robot dependencies or connections."""
import argparse
import json
from pathlib import Path
import numpy as np
from compare_sim_robot import load_csv, dancing_rows, dcol, JOINT_NAMES


def summarize(source, out):
    header, data, phases = load_csv(source)
    t, rows = dancing_rows(data, phases)
    indices = {name: i for i, name in enumerate(header)}
    tilt = np.max(np.abs(rows[:, [dcol(indices, "roll"), dcol(indices, "pitch")]]), axis=1)
    exceed = np.flatnonzero(tilt > np.radians(35))
    errors = np.column_stack([np.abs(rows[:, dcol(indices, f"{j}_cmd")] - rows[:, dcol(indices, f"{j}_q")]) for j in JOINT_NAMES])
    result = {
        "source": str(source), "samples": len(t), "sample_span_seconds": float(t[-1]),
        "max_abs_roll_deg": float(np.degrees(np.abs(rows[:, dcol(indices, "roll")]).max())),
        "max_abs_pitch_deg": float(np.degrees(np.abs(rows[:, dcol(indices, "pitch")]).max())),
        "tilt_threshold_deg": 35, "tilt_threshold_exceeded": bool(len(exceed)),
        "first_tilt_exceedance_seconds": float(t[exceed[0]]) if len(exceed) else None,
        "max_command_tracking_error_rad": float(errors.max()),
        "hardware_validated": False,
        "interpretation": "Simulation diagnostics only. Tilt threshold is a review trigger; successful execution is not stable motion or hardware clearance.",
    }
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "sim_summary.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    (out / "sim_summary.md").write_text(
        "# Simulation diagnostics\n\n" + "\n".join(f"- {key}: {value}" for key, value in result.items()) + "\n", encoding="utf-8")
    print("Simulation tilt review trigger:", "EXCEEDED" if len(exceed) else "not exceeded")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    summarize(args.sim, args.out)
