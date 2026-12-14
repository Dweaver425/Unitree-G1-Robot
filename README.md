# Unitree G1 Robot

I’m teaching my Unitree G1 to dance. The tricky part is getting a motion that looks right in simulation to work within the limits of the real robot. For example, *Single Ladies* ran all the way through in simulation, then failed when I applied the controller’s deployment limits.

[Watch the supported dance (32 seconds)](presentation/videos/IMG_0215.MP4) · [Watch the hallway walk (11 seconds)](presentation/videos/54cab00ffd7a4885bc1449ca896e49a2.MP4) · [Browse the footage](presentation/videos/README.md)

## Videos, voice and simulation

- **Movement.** In the lab clip, the G1 rises from a low stance and dances with an overhead harness attached. The hallway clip shows it walking alongside an operator.
- **Voice.** My [chatbot](demo_v2/README.md) listens through the Mac microphone and plays replies through the Mac or the robot. The voice tests produced audio, and the operator confirmed playback through the robot’s speaker. Speech recognition over music still needs testing. [Python source](demo_v2/realtime_chat.py)
- **Simulation.** The presentation includes a MuJoCo run of *Daoma* alongside separately labeled physical footage.

[Download the smaller presentation (7.6 megabytes)](presentation/G1_Technology_Demo_Dance_Share.pptx) · [Original presentation (55.4 megabytes)](presentation/G1_Technology_Demo_Dance.pptx) · [Presentation notes](presentation/README.md)

## How I test a dance

My G1 EDU has 23 active body joints. I check where a motion came from, adapt it to those joints, then check the joint limits before training a policy with reinforcement learning. The older policies for 29 degrees of freedom are incompatible with this controller.

| Motion | What happened |
| --- | --- |
| Factory dances | The manufacturer’s controller completed the routines. I recorded telemetry through Robot Operating System 2 and observed `mode_machine=4`. |
| Single Ladies | I converted `J_ShortDance13_SingleLadies` from 29 degrees of freedom at 120 hertz to 23 at 50 hertz. The reference passed integrity and joint checks. The policy failed the deployment-limited test described above. |
| Daoma | The saved simulation summary reported no fall over 6,197 frames (123.94 seconds). The later physical demonstrations required support. |
| Salsa | Both the short and full [October 20 simulations](docs/SIMULATION_2026-10-20.md) finished with severe tilt. |

**Where testing stopped.** The November 23 hardware record still calls for harness support and a reboot between dances to regain control. When I stopped the training queue on November 26, no opening segment of a custom dance had qualified for a hardware trial. The successful demos don’t settle either issue. [Dated test history](docs/TESTED_STATUS.md)

## What’s next

I’m developing new dances and planning a [larger overhead harness](docs/GANTRY_HARNESS_CONCEPT.md) so the G1 has more room to move. The frame is still a concept. For each trial, I want to know when the harness carried weight and when the robot balanced on its own.

[December 13 update](docs/PROJECT_UPDATE_2026-12-13.md) · [Development checklist](docs/ROADMAP.md) · [Motion catalog](docs/MOTION_CATALOG.md) · [Experiment log](docs/EXPERIMENTS.md)

## My project environments

I share the project files between Mac and Windows, run training in Ubuntu through Windows Subsystem for Linux on an NVIDIA GeForce RTX 5090, and use the Mac for demos. This repository contains selected tools and records. The [workspace map](docs/WORKSPACE_MAP.md) lists paths, installed versions and dependencies.

On December 13, all 36 pipeline tests and 42 session tests passed in Linux. The legacy comparison suite still had one failing test and a shell syntax error. I checked the shared Mac files only. See the [offline results](docs/TESTED_STATUS.md#fresh-offline-checks-december-13), [October review](docs/REVIEW_2026-10-20.md) and [historical handoff](HANDOFF.md).

## Before a hardware trial

Each custom policy needs its own review of observation and action definitions, joint mapping, contact stability, simulator agreement, failsafes and supervised stop and recovery procedures. [Safety and data requirements](docs/SAFETY_AND_DATA.md) · [Metadata templates](manifests/)

## Legacy simulation/comparison tools

The [physical testing guide](docs/PHYSICAL_TESTING.md) covers passive capture, individual supervised trials and preserving failed attempts. I haven’t validated that workflow in a physical trial.

The [comparison suite](tools/sim2real/README.md) includes 28 dance wrappers, two of which are placeholders for missing policies. It also includes an optional Secure Shell workflow and a tool for comparing saved logs. The simulation examples require the external `g1-moves` runtime and assets. I didn’t rerun them during the December review.

Run these examples from `tools/sim2real/`.

```bash
./test_J_Dance2_Salsa.sh                 # full duration, no robot
./test_J_Dance2_Salsa.sh --seconds 15    # short simulation
./test_J_Dance2_Salsa.sh --sim-csv /path/to/sim.csv --robot-csv /path/to/robot.csv
```

The last command compares existing logs without simulation or robot access.
External assets and environment setup: [suite guide](tools/sim2real/README.md).
Offline regression checks: `python -m unittest discover -s tools/sim2real -p 'test_*.py'`.
