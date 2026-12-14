# Development roadmap

As of my December 13, 2026 update, I’m working on two things in parallel. New dances need to fit the G1’s controller limits, and the robot needs more room to move under support.

## Completed milestones

- [x] Delivered several technology demos.
- [x] Published the [presentation](../presentation/README.md) in two sizes, both with embedded videos.
- [x] Collected measurements, failed tests and qualification limits in the [test report](TESTED_STATUS.md). The [workspace map](WORKSPACE_MAP.md) covers the development environments and offline checks.

## 1. Develop dances for the 23-joint controller

The November 26 training queue remains stopped. None of the opening segments qualified for hardware testing. For each new dance, my checklist is the same.

- [ ] Choose a reference and define what a successful performance looks like.
- [ ] Verify the source, joint mapping and controller compatibility.
- [ ] Train or adapt the policy and save the configuration and checkpoints.
- [ ] Test the entire motion in simulation, including the entry and exit, with deployment limits applied.
- [ ] Compare reviewed, supported hardware trials with the reference.
- [ ] Add each attempt to the motion catalog and test history.

## 2. Design and build the gantry harness

I’m picturing a moving overhead carriage like the one on a large 3D printer. The [concept note](GANTRY_HARNESS_CONCEPT.md) explains what still needs testing.

- [ ] Define the test area, travel, clearance and fall scenarios.
- [ ] Choose how the carriage follows the robot.
- [ ] Resolve frame, attachment and fall-arrest requirements.
- [ ] Build the frame and harness.
- [ ] Verify support and catch behavior before relying on either during a dance.
- [ ] Document inspections, recovery and trial records.

## 3. Test the two together

The November 23 records still require harness support and a reboot between dances. Those limits stay in place until the controller can reliably return control to the operator.

- [ ] Measure the usable movement area under support.
- [ ] Recheck control ownership, dance completion, stopping and recovery through the app.
- [ ] Start with reviewed motions inside the tested area and record when the harness carries weight.
- [ ] Save every attempt, including failures, and publish a reviewed summary.

## What counts as ready

Before a hardware trial, I need a feasible reference, verified observation and action definitions, matching behavior after export and a successful simulation under deployment limits. Physical tests also require an operator, suitable support and verified stop and recovery procedures.

[Physical testing](PHYSICAL_TESTING.md) · [Safety and data](SAFETY_AND_DATA.md)

The October issue with Weights & Biases predates the later training and nominal simulation runs. The [experiment log](EXPERIMENTS.md) and [historical handoff](../HANDOFF.md) preserve that history.
