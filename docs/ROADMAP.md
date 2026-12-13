# Development roadmap

I updated this roadmap on December 13, 2026 after delivering multiple technology demos that went extremely well. I am now focusing on developing dances and building a larger gantry-style harness for more flexible supported testing.

I verified my actual Windows/WSL/RTX 5090 layout and current offline test results in my [workspace map](WORKSPACE_MAP.md). My Mac workspace is the Shared Documents project folder, accessible here on Windows. I have inspected the shared source files; I have not checked the running Mac environment or its installed packages.

## Completed milestones

- [x] I delivered technology demos that went extremely well.
- [x] I published the demo PowerPoint, including a smaller sharing copy with both videos.
- [x] I consolidated the available test history, measured results and known limitations in the [tested-status report](TESTED_STATUS.md).

I use these checkmarks to track my project milestones. I qualify each policy against its exact controller and test results.

## 1. Develop dances for the 23-DOF robot

- [ ] I will select the next dance references and define the intended motion and evaluation goals.
- [ ] I will confirm provenance, joint mapping and compatibility with the 23-DOF controller.
- [ ] I will develop or train the required policies and preserve the configurations/checkpoints.
- [ ] I will evaluate complete motions in simulation, including entry, exit and controller limits.
- [ ] I will record supported hardware trials and compare actual behavior with the reference.
- [ ] I will update the motion catalogue and test history for each completed attempt.

A successful nominal simulation does not replace deployment-limited evaluation or a reviewed hardware result. My earlier custom training queue stopped on November 26 with zero qualified commissioning prefixes. I am documenting my plans here without restarting that queue.

## 2. Design and build the gantry harness

- [ ] I will define the test-area size, travel, clearance and intended fall-support behavior.
- [ ] I will select the support/carriage approach and document how it will follow the robot.
- [ ] I will resolve frame, attachment and fall-arrest design requirements.
- [ ] I will build the frame and harness system.
- [ ] I will verify the support/catch behavior before relying on it during dance testing.
- [ ] I will document recovery, inspection and trial-record procedures.

I picture a giant 3D-printer-style gantry carrying my robot's support connection. I want it to allow more movement and catch falls to reduce damage. I still need to build and validate it; I outline the plan in my [concept note](GANTRY_HARNESS_CONCEPT.md).

## 3. Integrate the next supported test workflow

- [ ] I will establish the usable motion envelope of the completed support system.
- [ ] I will recheck control ownership, dance completion, stopping and app-control recovery.
- [ ] I will begin with reviewed motions within that envelope and record when support carries load.
- [ ] I will preserve each attempt's results, including failed trials, and publish the reviewed summary.

My November 23 stable-build records require harness support and reboot recovery between dances. I will retain those limits until I have newer controller recovery evidence.

## Continuing research gates

I still need to verify reference feasibility, exact observation/action semantics, export parity and deployment-limited simulation for new policies. For hardware trials, I also need an operator, suitable support and verified stop/recovery procedures. I document these requirements in [physical testing](PHYSICAL_TESTING.md), [safety and data](SAFETY_AND_DATA.md), and the [test report](TESTED_STATUS.md).

My earlier W&B blocker described October work. I have since progressed to training and nominal evaluation. I preserve my earlier milestones and unsuccessful attempts in the [experiment ledger](EXPERIMENTS.md) and [historical handoff](../HANDOFF.md).
