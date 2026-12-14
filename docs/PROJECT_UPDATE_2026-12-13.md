# Project update — December 13, 2026

The technology demos went well. My next challenge is giving the G1 more room to dance while keeping overhead support available if it loses balance.

## Demo footage

- [Supported dance](../presentation/videos/IMG_0215.MP4) — the G1 rises and dances in the lab with the harness attached.
- [Hallway walk](../presentation/videos/54cab00ffd7a4885bc1449ca896e49a2.MP4) — an operator walks alongside the robot.

The [video gallery](../presentation/videos/README.md) has the original clips. I also uploaded the smaller [presentation](../presentation/G1_Technology_Demo_Dance_Share.pptx) to the project chat today. It keeps both embedded videos. [Presentation guide and original deck](../presentation/README.md)

## What’s next

**New dances.** For each motion, I want to be able to trace a hardware result back to the exact reference and policy used in simulation. That means keeping both with the test records for the 23-joint controller.

**More room to move.** I’m exploring a [gantry harness](GANTRY_HARNESS_CONCEPT.md) inspired by the moving frame of a large 3D printer. The dimensions and mechanism are still open. The frame hasn’t been built, and its ability to catch a fall remains untested.

The [roadmap](ROADMAP.md) covers both projects. This update didn’t start a new training run or hardware trial. The [test history](TESTED_STATUS.md) still lists the controller recovery issue as unresolved.

## Environment check

I reviewed the Windows project files, Linux runtime, saved training records and NVIDIA GeForce RTX 5090 setup. The [workspace map](WORKSPACE_MAP.md) lists versions and offline results. The Mac shares its project folder with Windows, so I could check the files there. The running Mac environment and installed packages remain unverified.
