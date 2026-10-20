# Unitree G1 Robot

Research project for building a **reproducible 23-DOF motion-tracking pipeline** for Unitree G1 EDU dance motions: source/reference audit → retargeting → kinematic QA → reinforcement learning → simulation evaluation → reviewed real-robot tests.

**Repository status (2026-10-20): Documentation and experimental sim2real comparison tools are present locally; private GitHub home: [Dweaver425/Unitree-G1-Robot](https://github.com/Dweaver425/Unitree-G1-Robot).** The project is **not a deployable robotics controller** at this stage.

The [sim2real suite](tools/sim2real/README.md) includes 28 dance wrappers (two unavailable-policy stubs), an opt-in SSH robot workflow, and a CSV comparator. It depends on external local simulation and robot scripts and is not self-contained. Salsa short and full-duration simulation runs completed on 2026-10-20 but showed severe tilt; see [results](docs/SIMULATION_2026-10-20.md). Synthetic regression checks pass; these do not validate physical deployment. See the [review](docs/REVIEW_2026-10-20.md) for current findings and verification limits.

## Current milestone

- G1 factory dances operate successfully using manufacturer control; robot ROS2 telemetry has been recorded.
- Observed 23 active body joints, `mode_machine=4`.
- The `J_ShortDance13_SingleLadies` reference was converted from 29 DOF/120 Hz to 23 DOF/50 Hz and passed static integrity and joint-limit checks.
- 23-DOF training initialized on RTX 5090 but is blocked on legacy W&B logging; retry with `--agent.logger tensorboard`.
- Previous 29-DOF policies are historical experimental assets, **not compatible drop-in models** for this robot.

## Where to start

- **[HANDOFF.md](HANDOFF.md)** — detailed state, paths, exact commands, timeline, troubleshooting and unresolved risks.
- **[docs/MOTION_CATALOG.md](docs/MOTION_CATALOG.md)** — available factory, existing, and online dance/reference motions, with provenance and compatibility cautions.
- **[docs/ROADMAP.md](docs/ROADMAP.md)** — training/evaluation gates and next tasks.
- **[docs/EXPERIMENTS.md](docs/EXPERIMENTS.md)** — observed experiment ledger and future run-record template.
- **[docs/SAFETY_AND_DATA.md](docs/SAFETY_AND_DATA.md)** — deployment, dataset, and publication guardrails.
- **[manifests/](manifests/)** — metadata templates (not motion binaries).
- **[tools/sim2real/](tools/sim2real/README.md)** — experimental simulation and telemetry comparison workflow.

## Environment and dependencies

Development/training: Windows + WSL2 Ubuntu 24.04, RTX 5090; official `unitree_rl_mjlab` checkout in a *separate* directory, Python 3.11, MJLab 1.2.0, MuJoCo 3.5.0, MuJoCo Warp 3.5.0, Warp 1.12.0. Original MJLab 29-DOF and physical G1 ROS 2 Foxy deployments are **separate environments**. Full setup: [HANDOFF.md](HANDOFF.md#6-software-versions-cuda-and-solved-blockers).

## GitHub and asset policy

Prefer **private** until university/project ownership, release permissions, dataset licenses, and physical test data have been reviewed. Do not check in raw ROS bags, captured network identifiers, access credentials, binary model weights, giant NPZ/CSV collections, or third-party robot models without clear authorization and attribution. No project license is selected yet.

## Disclaimer

Experimental humanoid robotics research. Factory routines do not validate untested custom policies. Only deploy a custom policy after exact observation/action semantics, joint mapping, contact stability, simulator parity, failsafes and supervised stop/recovery procedures are verified.

## Simulation-only testing

For future supervised physical trials and passive capture, see the
[physical testing and log archive runbook](docs/PHYSICAL_TESTING.md).
It includes one-trial commands, failed-trial log preservation and a read-only
backup script. No physical trial has validated that workflow.

In WSL, from `tools/sim2real/`:

```bash
./test_J_Dance2_Salsa.sh                 # full duration, no robot
./test_J_Dance2_Salsa.sh --seconds 15    # short simulation
./test_J_Dance2_Salsa.sh --sim-csv /path/to/sim.csv --robot-csv /path/to/robot.csv
```

The last command compares existing logs without simulation or robot access.
External assets and environment setup: [suite guide](tools/sim2real/README.md).
Offline regression checks: `python -m unittest discover -s tools/sim2real -p 'test_*.py'`.
