# Simulation and telemetry comparison

I document this published legacy comparison suite here. My original working checkout also contains local changes that disable the legacy 29-joint physical path, plus a newer `tools/dance23/` pipeline that is not published in this checkout. I record those differences and current WSL test results in my [workspace map](../../docs/WORKSPACE_MAP.md).

Default execution is simulation only. No SSH/SCP command runs unless `--robot`
is explicitly supplied. A completed script does not establish stable motion.

## Simulation today

Run from this directory in WSL/Linux:

```bash
./test_J_Dance2_Salsa.sh                     # full source-motion duration
./test_J_Dance2_Salsa.sh --seconds 15        # short simulation, no robot
```

The external project root defaults to `$HOME/projects/G1 Robot`; override it
with `--root DIR` or `G1_PROJECT_ROOT`. The Python interpreter defaults to
`<root>/g1-moves/.venv/bin/python`; override it with `G1_PYTHON`.

Required external files:

- `<root>/g1-moves/sim_compare_logger.py` (the locally patched simulator)
- `<root>/g1-moves/dance/<Dance>/training/<Dance>.npz`
- `<root>/g1-moves/dance/<Dance>/policy/<Dance>_policy.onnx`
- MuJoCo XML with its meshes, resolved by the external simulator
- The simulator's compatible MuJoCo, ONNX Runtime, NumPy and SciPy environment

These assets are deliberately outside Git. This repository is not a standalone
policy distribution. Preserve their hashes and versions in experiment records.
Do not assume a newly exported policy has matching action semantics.

Outputs go into this checkout's `logs/sim2real/<Dance>/<timestamp>_<pid>/`:
`sim.csv`, `sim.log`, and automatic `sim_summary.json`/`sim_summary.md`.
Summaries report sample count, tilt, first threshold exceedance and command
tracking error. The 35 degree tilt threshold is a diagnostic review trigger,
not a hardware clearance. Simulation may finish with exit 0 while falling.

## Compare existing data without simulation

```bash
./test_J_Dance2_Salsa.sh --sim-csv /path/to/sim.csv --robot-csv /path/to/robot.csv
python compare_sim_robot.py --sim /path/to/sim.csv --robot /path/to/robot.csv --out /path/to/report
```

Both commands avoid simulator assets and robot connections; only Python and
NumPy are required (`python -m pip install -r ../../requirements-analysis.txt`).
`--robot-csv` alone still runs a new simulation and skips only robot execution.
`--sim-csv` requires `--robot-csv` and rejects `--robot` and `--seconds`.

```bash
python compare_sim_robot.py --sim /path/to/sim.csv --selftest --out /path/to/selftest
python -m unittest discover -s . -p 'test_*.py'
```

The seeded selftest injects synthetic noise and IDLE pre-roll; its output is
synthetic telemetry, never a real robot result. It checks recovered noise.

## Comparison interpretation

The 218-column schema contains 29 slots. Both recordings must have one continuous
DANCING segment, strictly increasing elapsed time and finite numeric values.
Sampling gaps greater than 0.1 s are rejected instead of silently interpolated.
Both segments are independently rebased to their first DANCING sample and
resampled at 50 Hz inside their shared time span. This does not establish clock
synchronization, latency parity or matching command/reference timelines.

Reports include per-joint q/command/torque metrics, coverage fractions, tilt and
interpretation warnings. Mean q RMSE bands are <=0.03 rad good, <=0.10 moderate,
otherwise large. These are descriptive heuristics. Any joint's absolute mean
command offset >0.05 rad triggers investigation, without diagnosing its cause.
Low mean error can coexist with falls or inactive channels. Torque estimates and
position ranges require verified sensor/frame provenance.

## Optional physical workflow (not exercised in this review)

For commands that save all telemetry, controller console output and aborted-run
artifacts, see the [physical testing runbook](../../docs/PHYSICAL_TESTING.md).
`run_physical_trial.sh` starts one supervised trial without simulating first;
`archive_robot_logs.sh` only retrieves existing logs and never invokes a controller.

`--robot` can invoke an external controller and must only be used for a separately
reviewed, supervised trial. Both typed confirmations remain: ROBOT in the wrapper,
ARM in the external controller. Whitelist membership is not deployment clearance.
Only Salsa, Party, Gnarly and Blunt are accepted, before any SSH connection.

Host arguments and remote paths are restricted before shell interpolation.
A per-run supervisor holds an advisory lock, owns its logger subprocess, checks
startup, retains the controller exit status and copies exactly one newly created
CSV. Broad process-name kills and latest-log selection are no longer used.
Failures return exit 5 and retain run-specific status/logs on the remote host.
Cleanup on interruption is best effort; SSH/Ctrl+C is not a hardware emergency stop.

The historical logger hardcodes `/home/unitree/g1_dance` (including phase and CSV
paths). Alternate robot directories are rejected until that logger is audited
and made configurable. Existing unmanaged logging sessions remain the operator's
responsibility. No physical workflow was run or validated here.

## Availability

There are 28 wrappers; TikTok and LetsGO are unavailable-policy stubs (exit 2).
Availability of other ONNX files is environment-specific and checked at runtime.
On 2026-10-20 Salsa's existing Windows ONNX was copied to WSL for simulation.
Its 15-second and full-duration runs completed but showed large tilt. See
[simulation results](../../docs/SIMULATION_2026-10-20.md).

WSL contains the external operational dependencies. This Windows checkout is the
Git working tree and can be run through its `/mnt/c/...` path from WSL; do not
blindly overwrite the separate historical WSL repository copy.
