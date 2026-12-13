# Development roadmap

Updated December 13, 2026. Multiple technology demos have been completed and, according to Dylan, went extremely well. The project now moves toward developing dances and building a larger gantry-style harness for more flexible supported testing.

## Completed milestones

- [x] Deliver technology demos with a very positive outcome, as reported by the project owner.
- [x] Publish the demo PowerPoint, including a smaller sharing copy with both videos.
- [x] Consolidate the available test history, measured results and known limitations in the [tested-status report](TESTED_STATUS.md).

These checkmarks describe project milestones. Policy qualification remains tied to each exact policy, controller and test result.

## 1. Develop dances for the 23-DOF robot

- [ ] Select the next dance references and define the intended motion and evaluation goals.
- [ ] Confirm provenance, joint mapping and compatibility with the 23-DOF controller.
- [ ] Develop or train the required policies and preserve the configurations/checkpoints.
- [ ] Evaluate complete motions in simulation, including entry, exit and controller limits.
- [ ] Record supported hardware trials and compare actual behavior with the reference.
- [ ] Update the motion catalogue and test history for each completed attempt.

A successful nominal simulation does not replace deployment-limited evaluation or a reviewed hardware result. The earlier custom training queue stopped on November 26 with zero qualified commissioning prefixes. This roadmap does not restart that queue.

## 2. Design and build the gantry harness

- [ ] Define the test-area size, travel, clearance and intended fall-support behavior.
- [ ] Select the support/carriage approach and document how it will follow the robot.
- [ ] Resolve frame, attachment and fall-arrest design requirements.
- [ ] Build the frame and harness system.
- [ ] Verify the support/catch behavior before relying on it during dance testing.
- [ ] Document recovery, inspection and trial-record procedures.

The concept resembles a giant 3D-printer gantry carrying the robot's support connection. The goal is to allow more movement and catch falls to reduce damage. It is a planned system, not an already validated capability. See the [concept note](GANTRY_HARNESS_CONCEPT.md).

## 3. Integrate the next supported test workflow

- [ ] Establish the usable motion envelope of the completed support system.
- [ ] Recheck control ownership, dance completion, stopping and app-control recovery.
- [ ] Begin with reviewed motions within that envelope and record when support carries load.
- [ ] Preserve each attempt's results, including failed trials, and publish the reviewed summary.

The November 23 stable-build records require harness support and reboot recovery between dances. The December demo success report does not supply a new controller recovery test; retain those historical limits until newer evidence supersedes them.

## Continuing research gates

Reference feasibility, exact observation/action semantics, export parity and deployment-limited simulation remain requirements for new policies. Hardware trials also need an operator, suitable support and verified stop/recovery procedures. See [physical testing](PHYSICAL_TESTING.md), [safety and data](SAFETY_AND_DATA.md), and the [test report](TESTED_STATUS.md).

The previous roadmap's opening W&B blocker described October work. Later records show training and nominal evaluation progressed beyond it; it is no longer the current project summary. Earlier milestones and unsuccessful attempts remain in the [experiment ledger](EXPERIMENTS.md) and [historical handoff](../HANDOFF.md).
