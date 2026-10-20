# Tools

## `sim2real/` — per-dance sim → robot → compare test suite

Runs one dance in MuJoCo with the exported ONNX policy (sim log), optionally
runs the same dance on the physical robot (opt-in `--robot`), then compares
the two 50 Hz CSV logs into a sim2real gap report.

Contents:

- `test_<Dance>.sh` — one wrapper per dance (28 total; `J_Dance18_TikTok`
  and `J_Dance19_LetsGO` are stubs — no trained policy, exit 2).
- `run_sim2real_test.sh` — orchestrator: sim → (optional) robot → compare.
- `compare_sim_robot.py` — log comparison; writes `report.md` / `report.json`
  / `report.npz`; `--selftest` verifies the pipeline with synthetic data.
- `summarize_sim.py` ? automatic simulation tilt/tracking diagnostics.
- `remote_trial.py` ? optional owned-process physical-trial supervisor; not physically tested.
- `test_comparison.py` ? offline regression tests.
- `README.md` (inside `sim2real/`) — usage, safety checklist, per-dance
  status, metric definitions.

Notes:

- The simulation logger `sim_compare_logger.py` is NOT duplicated here; the
  operational copy lives in the sibling `g1-moves/` project (WSL canonical).
- Robot runs are user-supervised only — read the safety checklist in
  `sim2real/README.md` before using `--robot`.
- Logs land in `g1-dance-sim2real/logs/sim2real/` (gitignored).

## Future tools (not yet ported)

This directory holds no unreviewed physical control scripts. Existing work is
under `mjlab-upstream`, `unitree_rl_mjlab`, `g1-moves`, the Mac source tree
and the G1's onboard directories. **Do not copy old physical motor-command
scripts into this new project without an explicit audit.**

Suggested, separately reviewed additions:

- `audit_motion.py`: read-only NPZ/CSV schema, quaternion, joint mapping, model limits, accelerations, hashes.
- `retarget_29_to_23.py`: verified name-based mapping, root-frame conversion, output manifest, leave original untouched.
- `batch_convert.py`: fault-tolerant conversion to 23-DOF, per-motion statuses and checksums.
- `train_queue.py`: isolated, sequential queued training with exact command, checkpoint and metrics provenance, resumable status.
- `evaluate_policy.py`: reference-vs-observation tracking errors, slips, contact/collision events, termination statistics on held-out seeds.
- `validate_export.py`: checkpoint/ONNX action parity, observation schema, joint ID mapping, processed targets for sim-to-sim.

Consider reusing reviewed upstream code rather than duplicating external packages. Validate external licensing before importing source files.
