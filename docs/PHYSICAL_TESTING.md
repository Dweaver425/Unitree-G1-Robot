# Supervised trial and log capture runbook

I preserve this document as a historical record. I use my [December 13 workspace map](WORKSPACE_MAP.md) and [tested status](TESTED_STATUS.md) for the current environment and later results. My modified local legacy physical runner now refuses the 29-joint path for the confirmed 23-DOF robot; I do not use this older runbook as the current 23-DOF commissioning procedure.

These are scripts to prepare a later approved trial, not evidence of deployment
readiness. No physical trial was run to validate this workflow. Current Salsa
simulation falls; exact policy action/observation semantics, model compatibility
and the 23-active-joint versus 29-slot interface remain unresolved. Complete that
review with the robot owner/operator before arming a custom policy.

## Files and setup

The repository provides:

- `tools/sim2real/run_physical_trial.sh`: one supervised physical trial, without
  rerunning simulation; captures controller console and all per-trial artifacts.
- `tools/sim2real/remote_trial.py`: uploaded automatically to a unique onboard
  trial directory. Owns the passive logger, records input hashes and controller
  outcome, and retains new CSVs even after failure/abort.
- `tools/sim2real/archive_robot_logs.sh`: retrieves all existing legacy logs and
  trial folders, creates a local tar.gz and SHA-256 checksum, deletes nothing.
- `tools/sim2real/compare_sim_robot.py`: optional offline comparison afterward.

The onboard reviewed controller/logger and their SDK/runtime dependencies must
already be installed. This workflow does not install a controller or policy.
Expected onboard layout:

```text
/home/unitree/g1_dance/
  run_g1_moves.py
  g1_dance_logger.py
  policies/<Dance>/<Dance>_policy.onnx
  policies/<Dance>/<Dance>.npz
  logs/
  trials/                  # created automatically
```

Only Salsa, Party, Gnarly and Blunt are supported by the existing controller.
The other 24 reference wrappers do not imply physical controller support.
Alternate robot directories are unsupported because the legacy logger and
controller hardcode policy, phase and output paths.

## 1. Passive capture first (on robot; no custom policy)

```bash
cd /home/unitree/g1_dance
python3 -u g1_dance_logger.py --interface eth0 --rate 50 --duration 60
```

This records telemetry for 60 seconds without sending motor commands. Any
manufacturer-controlled motion must be operated separately by the approved
operator. The CSV goes to `logs/dance_<timestamp>.csv`. Record the actual routine
and start/stop times separately: the custom controller's phase file does not
automatically label factory dances DANCING. Do not force an offline comparison
to interpret factory telemetry as a synchronized custom-policy reference.

## 2. Check policy files without arming (on robot)

```bash
cd /home/unitree/g1_dance
python3 run_g1_moves.py --dance J_Dance2_Salsa
python3 run_g1_moves.py --dance J_Dance7_Party
python3 run_g1_moves.py --dance J_Dance11_Gnarly
python3 run_g1_moves.py --dance J_Dance21_Blunt
```

Without `--arm`, the inspected controller only loads the files and reports
shapes. This is a compatibility smoke check, not a safety certificate. Check the
actual deployed script matches the reviewed version before relying on behavior.

## 3. One approved trial at a time (from PC, WSL)

Use this Git working tree, rather than the separate historical WSL suite:

```bash
cd "/mnt/c/Users/Dylan/Shared Documents/Projects/G1 Robot/g1-dance-sim2real/tools/sim2real"
```

Choose **one** command after the exact policy's review and operator approval:

```bash
./run_physical_trial.sh J_Dance2_Salsa --seconds 3 --ssh g1
./run_physical_trial.sh J_Dance7_Party --seconds 3 --ssh g1
./run_physical_trial.sh J_Dance11_Gnarly --seconds 3 --ssh g1
./run_physical_trial.sh J_Dance21_Blunt --seconds 3 --ssh g1
```

These are alternatives, not an unattended batch. The operator types ROBOT at
the PC, then ARM at the controller prompt. Use physical support, clear motion
envelope and the manufacturer-approved emergency-stop/recovery procedure. Do not
interpret SSH disconnect or Ctrl+C as a guaranteed hardware stop. Review each
trial before selecting another command. A 3-second default is only a duration
limit; it does not make an unvalidated policy safe.

For a separately approved 15-second trial, change `--seconds 3` to `--seconds 15`.
Do not also start a manual nohup logger; the supervisor owns one per trial.

Each trial retains onboard files in `trials/<Dance>_<unique>/` and retrieves
them into this checkout's `logs/physical/<Dance>/<timestamp>_<unique>/`:

```text
remote_location.txt
ssh_console.out
ssh_exit_code.txt
remote/
  trial.py
  controller.out
  robot_logger.out
  status.json
  robot.csv               # only if exactly one new CSV can be attributed
  captured/dance_*.csv    # all new CSVs, including failed/aborted trials
```

`status.json` includes UTC times, requested duration, controller exit code,
completion/CSV flags, Python version and SHA-256 of controller/logger/policy/motion
files found at trial startup. The advisory lock prevents another instance of this
supervisor, not unrelated manually started loggers. Ambiguous CSVs are preserved
but the trial fails attribution. Cleanup on network/signal failure is best effort.
Power loss or unreachable SSH can prevent retrieval; onboard copies remain.

## 4. Save all existing dance logs (from PC, WSL)

Stop active loggers before taking a consistent snapshot, then:

```bash
./archive_robot_logs.sh g1
```

Copies both legacy `logs/` and available `trials/` into ignored
`logs/robot_backups/`, then writes an archive plus SHA-256 checksum. Keep the
printed archive path in access-controlled storage; raw telemetry remains excluded
from Git. This also captures the original CSV from a failed run whose PC retrieval
was interrupted. No source files are deleted.

## 5. Optional offline comparison

```bash
python3 compare_sim_robot.py \
  --sim /path/to/matching/sim.csv \
  --robot /path/to/trial/remote/robot.csv \
  --out /path/to/comparison --dance J_Dance2_Salsa
```

Use matching policy/motion versions and inspect status/console logs first.
Aborted recordings may have insufficient continuous DANCING data; keep their
raw files even if comparison rejects them. No report establishes physical safety.
