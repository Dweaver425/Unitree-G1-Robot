# Gantry harness concept

**December 13, 2026 · Proposed design.** The gantry hasn’t been built or tested.

The [lab dance clip](../presentation/videos/IMG_0215.MP4) shows my current overhead harness. I want the G1 to have more room to travel during a dance. A moving carriage, like the one on a large 3D printer, could carry the support point across the test area. The open question is whether it can catch a fall without pulling the robot off balance during normal movement.

## What the tests need to show

| Need | Intended outcome | Evidence still needed |
| --- | --- | --- |
| Movement around the test area | Overhead support follows the robot across the useful workspace. | Travel requirements and demonstration of coverage. |
| Natural movement during a dance | The harness allows the planned movement without unnecessarily pulling on the robot. | Measurements of support interaction during representative motion. |
| Fall support | The system arrests a fall before damaging contact occurs. | Defined fall envelope and verified catch behavior. No damage-free outcome is established yet. |
| Recovery between attempts | I can support and reset my robot after a stopped or failed trial. | A documented and rehearsed recovery process. |
| Repeatable experiments | Each trial records the harness configuration and whether support affected the result. | Trial record fields and review of resulting data. |

## Design decisions I still need to make

- Required test-area footprint, overhead clearance and carriage travel.
- Passive carriage motion versus powered tracking of the support connection.
- Harness attachment, tether routing and allowable movement, including turns.
- Loads from normal support and fall arrest, frame anchoring and energy management.
- How support behavior interacts with a robot stop or loss of power.
- How to tell when the harness carries weight and when the robot balances independently.

Motor sizes, load ratings, structural dimensions and attachment points remain open.

## Planned development sequence

1. Define the motions, workspace and possible falls.
2. Document the frame and support design, assumptions and limits.
3. Build the system and verify its behavior in stages before relying on it during robot trials.
4. Record the first supported trials and use the results to refine the design.

Finishing the frame and verifying fall support are separate milestones. I need construction records and test evidence for both.

## How I’ll report a dance

A completed routine tells me only part of the story. Each trial record needs to show when the harness carried weight or changed the robot’s movement. That’s how I’ll distinguish assisted completion from independent balance.

[December 13 update](PROJECT_UPDATE_2026-12-13.md) · [Roadmap](ROADMAP.md) · [Test results](TESTED_STATUS.md)
