# Unitree G1 Robot

Research project for building a **reproducible 23-DOF motion-tracking pipeline** for Unitree G1 EDU dance motions: source/reference audit → retargeting → kinematic QA → reinforcement learning → simulation evaluation → reviewed real-robot tests.

**Project update — December 13, 2026:** Dylan has delivered multiple technology demos and reports that they went extremely well. The next phase focuses on developing dances and building a larger gantry-style robot harness, inspired by the motion frame of a giant 3D printer. The goal is to give the robot more freedom to move during testing while catching falls to reduce the risk of damage.

Read the [latest project update](docs/PROJECT_UPDATE_2026-12-13.md), [development roadmap](docs/ROADMAP.md), and [gantry harness concept](docs/GANTRY_HARNESS_CONCEPT.md). The [tested-status report](docs/TESTED_STATUS.md) records historical measurements, known failures and qualification limits.

**Demo presentation:** [current sharing PowerPoint, 7.6 MB](presentation/G1_Technology_Demo_Dance_Share.pptx), [original with embedded videos, 55.4 MB](presentation/G1_Technology_Demo_Dance.pptx), and [presentation notes](presentation/README.md). The clips distinguish simulation from physical robot footage.

The successful demos are the latest project milestone. Detailed engineering records still describe November 23 control handoff/recovery limitations and a November 26 custom training queue with **zero qualified commissioning prefixes**. The new demo report does not provide new per-policy qualification results or establish that those issues are resolved; see the [dated test history](docs/TESTED_STATUS.md).

The [sim2real suite](tools/sim2real/README.md) includes 28 dance wrappers (two unavailable-policy stubs), an opt-in SSH robot workflow, and a CSV comparator. It depends on external local simulation and robot scripts and is not self-contained. Salsa short and full-duration simulation runs completed on 2026-10-20 but showed severe tilt; see [results](docs/SIMULATION_2026-10-20.md). The [October review](docs/REVIEW_2026-10-20.md) is historical; [fresh offline check results](docs/TESTED_STATUS.md#fresh-offline-checks-december-13) include failures and Windows-specific limitations. None validates physical deployment.

## Research milestones and later results

- Multiple technology demos completed with an extremely positive outcome, reported by Dylan on December 13.
- Next priorities: develop dances and design/build the larger gantry harness for more flexible, supported testing.

- G1 factory dances operate successfully using manufacturer control; robot ROS2 telemetry has been recorded.
- Observed 23 active body joints, `mode_machine=4`.
- The `J_ShortDance13_SingleLadies` reference was converted from 29 DOF/120 Hz to 23 DOF/50 Hz and passed static integrity and joint-limit checks.
- Later Single Ladies training reached full nominal simulation completion, but deployment-limited evaluation failed; the November training queue still had zero qualified commissioning prefixes when stopped. See the [dated results](docs/TESTED_STATUS.md).
- Daoma simulation completed 6,197 frames (123.94 s), with no fall reported in its saved summary. Later hardware demonstration records require harness support and reboot recovery.
- Recorded voice tests include generated API audio and operator-confirmed robot-speaker playback; live recognition over music remains unverified.
- Previous 29-DOF policies are historical experimental assets, **not compatible drop-in models** for this robot.

## Where to start

- **[Latest project update](docs/PROJECT_UPDATE_2026-12-13.md)** — successful demos and the next development phase.
- **[Gantry harness concept](docs/GANTRY_HARNESS_CONCEPT.md)** — the proposed testing frame, its goals and open design decisions.

- **[docs/TESTED_STATUS.md](docs/TESTED_STATUS.md)** — latest consolidated test history, qualification limits and December 13 check results.
- **[presentation/README.md](presentation/README.md)** — demo downloads and presenting/upload notes.
- **[HANDOFF.md](HANDOFF.md)** — historical October state, paths and commands; use the tested-status report for later observations.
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
