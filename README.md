# Unitree G1 Robot

I am building a **reproducible 23-DOF motion-tracking pipeline** for Unitree G1 EDU dance motions: source/reference audit → retargeting → kinematic QA → reinforcement learning → simulation evaluation → reviewed real-robot tests.

**Project update — December 13, 2026:** I have delivered multiple technology demos, and they went extremely well. My next steps are to develop dances and build a larger gantry-style harness, inspired by the motion frame of a giant 3D printer. I want to give my robot more freedom to move during testing while catching falls to reduce the risk of damage.

I describe my progress in the [latest project update](docs/PROJECT_UPDATE_2026-12-13.md), [development roadmap](docs/ROADMAP.md), and [gantry harness concept](docs/GANTRY_HARNESS_CONCEPT.md). I keep historical measurements, known failures and qualification limits in my [tested-status report](docs/TESTED_STATUS.md).

**[My voice chatbot](demo_v2/README.md)** uses my Mac microphone and plays replies through the Mac or G1 speaker. I included the [Python script](demo_v2/realtime_chat.py), setup instructions and offline tests.

**Demo presentation:** [current sharing PowerPoint, 7.6 MB](presentation/G1_Technology_Demo_Dance_Share.pptx), [original with embedded videos, 55.4 MB](presentation/G1_Technology_Demo_Dance.pptx), and [presentation notes](presentation/README.md). I label the clips to distinguish simulation from physical robot footage.

The successful demos are my latest project milestone. My detailed engineering records still describe November 23 control handoff/recovery limitations and a November 26 custom training queue with **zero qualified commissioning prefixes**. I track individual policy qualification and unresolved controller issues separately in my [dated test history](docs/TESTED_STATUS.md).

My [sim2real suite](tools/sim2real/README.md) includes 28 dance wrappers (two unavailable-policy stubs), an opt-in SSH robot workflow, and a CSV comparator. It depends on external local simulation and robot scripts and is not self-contained. My short and full-duration Salsa simulation runs completed on October 20 but showed severe tilt; I documented the [results](docs/SIMULATION_2026-10-20.md). I preserve my [October review](docs/REVIEW_2026-10-20.md) as history and list failures and Windows-specific limitations in my [December offline check results](docs/TESTED_STATUS.md#fresh-offline-checks-december-13). My latest WSL audit passes all 36 pipeline tests and 42 session tests, but still finds two legacy comparison-suite problems. I do not treat these checks as physical deployment validation.

## My demo videos

I have added my [harness-supported dance demo (32.14 s)](presentation/videos/IMG_0215.MP4) and [hallway walking demo (11.13 s)](presentation/videos/54cab00ffd7a4885bc1449ca896e49a2.MP4). I describe the footage and preserve the original files in my [video gallery](presentation/videos/README.md).

## Research milestones and later results

- I have delivered multiple technology demos that went extremely well, as of my December 13 update.
- My next priorities are developing dances and designing/building the larger gantry harness for more flexible, supported testing.
- I have observed successful G1 factory dances using manufacturer control and recorded ROS2 telemetry.
- I observed 23 active body joints, `mode_machine=4`.
- My `J_ShortDance13_SingleLadies` reference was converted from 29 DOF/120 Hz to 23 DOF/50 Hz and passed static integrity and joint-limit checks.
- My later Single Ladies training reached full nominal simulation completion, but deployment-limited evaluation failed; the November training queue still had zero qualified commissioning prefixes when stopped. See the [dated results](docs/TESTED_STATUS.md).
- My Daoma simulation completed 6,197 frames (123.94 s), with no fall reported in its saved summary. Later hardware demonstration records require harness support and reboot recovery.
- My recorded voice tests include generated API audio and operator-confirmed robot-speaker playback; live recognition over music remains unverified.
- My previous 29-DOF policies are historical experimental assets, **not compatible drop-in models** for this robot.

## Where to start

- **[My workspace map](docs/WORKSPACE_MAP.md)** — my shared Mac/Windows workspace, native WSL/RTX 5090 paths and environment-specific tests.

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

## My project environments

My Mac workspace is the Shared Documents project folder, which I also access from Windows. I use a separate native WSL training/runtime directory and a separate GitHub publication checkout. I verified the shared project files, WSL files and RTX 5090 on December 13; I have not checked the running Mac environment or its installed package versions.

| Environment | What I use it for | Verified files / status |
| --- | --- | --- |
| Shared Mac/Windows project | My pipeline tools, saved qualification results, demo files and presentations | `g1-dance-sim2real/tools/dance23/`, `g1-dance-sim2real/tests/`, `scripts/`, `demo_v2/` and the stopped queue records are present. |
| WSL2 Ubuntu 24.04 | My native Unitree runtime, generated references, training runs and deployment bundles | `~/projects/G1 Robot/unitree_rl_mjlab/` exists at Git commit `1425b15`, with local generated/untracked assets. My newer pipeline tools execute from the Windows project mounted under `/mnt/c/`. |
| RTX 5090 | My training GPU, accessed from Windows and WSL on the same PC | NVIDIA GeForce RTX 5090, 32,607 MiB reported memory, driver 621.47. My training environment uses Python 3.11.17, MJLab 1.2.0, MuJoCo/MuJoCo Warp 3.5.0, Warp 1.12.0 and Torch 2.14.1. |
| Mac | My demo/operator workflow: microphone, voice app and SSH dance launchers | My workspace is the Shared Documents project folder, accessible here on Windows. I inspected those shared source files; Mac runtime/package verification remains separate. |
| GitHub | My published documentation, voice chatbot, comparison tools, presentation and selected videos | This checkout is a curated subset of my working project, not a full synchronized copy of the Windows, WSL or Mac directories. |

I describe the actual paths, environment differences, source evidence and current test results in my [workspace map](docs/WORKSPACE_MAP.md). My older [handoff](HANDOFF.md) records historical setup details.

## Disclaimer

I treat this as experimental humanoid robotics research. I do not use successful factory routines to qualify custom policies. Before deploying a custom policy, I need verified observation/action semantics, joint mapping, contact stability, simulator parity, failsafes and supervised stop/recovery procedures.

## Legacy simulation/comparison tools

I document my planned supervised physical trials and passive capture in the
[physical testing and log archive runbook](docs/PHYSICAL_TESTING.md).
It includes one-trial commands, failed-trial log preservation and a read-only
backup script. I have not validated that workflow through a physical trial.

I retain these older simulation/comparison examples for the separate `g1-moves` runtime. They require its external assets and compatible environment; I have not rerun the dance simulation in this audit. My current 23-DOF work uses the pipeline described in my [workspace map](docs/WORKSPACE_MAP.md). From `tools/sim2real/`:

```bash
./test_J_Dance2_Salsa.sh                 # full duration, no robot
./test_J_Dance2_Salsa.sh --seconds 15    # short simulation
./test_J_Dance2_Salsa.sh --sim-csv /path/to/sim.csv --robot-csv /path/to/robot.csv
```

The last command compares existing logs without simulation or robot access.
External assets and environment setup: [suite guide](tools/sim2real/README.md).
Offline regression checks: `python -m unittest discover -s tools/sim2real -p 'test_*.py'`.
