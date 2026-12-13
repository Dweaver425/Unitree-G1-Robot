# Gantry harness concept

Status: proposed future development, recorded December 13, 2026. This document captures project intent and open design decisions. It is not a completed design or a tested fall-protection system.

## Goal

Build a large gantry-style harness for the Unitree G1, inspired by the frame and moving carriage of a giant 3D printer. The robot should be able to move around a larger test area with support available above it. If it loses balance during dance development, the intended system would catch the fall and reduce the risk of robot damage.

## Intended behavior

| Need | Intended outcome | Evidence still needed |
| --- | --- | --- |
| Movement around the test area | Overhead support follows the robot across the useful workspace. | Travel requirements and demonstration of coverage. |
| Natural movement during a dance | The harness allows the planned movement without unnecessarily pulling on the robot. | Measurements of support interaction during representative motion. |
| Fall support | The system arrests a fall before damaging contact occurs. | Defined fall envelope and verified catch behavior. No damage-free outcome is established yet. |
| Recovery between attempts | The operator can support and reset the robot after a stopped or failed trial. | A documented and rehearsed recovery process. |
| Repeatable experiments | Each trial records the harness configuration and whether support affected the result. | Trial record fields and review of resulting data. |

## Open design decisions

- Required test-area footprint, overhead clearance and carriage travel.
- Passive carriage motion versus powered tracking of the support connection.
- Harness attachment, tether routing and allowable movement, including turns.
- Loads from normal support and fall arrest, frame anchoring and energy management.
- How support behavior interacts with a robot stop or loss of power.
- How the operator records support contact and distinguishes assisted motion from independent balance.

These are questions to resolve during design. No motor sizes, load ratings, structural dimensions or approved attachment points have been selected in this concept note.

## Planned development sequence

1. Define the intended robot motions, workspace and fall scenarios.
2. Develop the frame/support concept and document its design assumptions and limits.
3. Build and verify the support system through a staged validation plan before relying on it for robot trials.
4. Record initial supported trials and refine the design using the observed movement and catch behavior.

A completed frame and a verified fall-support capability are separate milestones. The new system remains proposed until the project records construction and test evidence.

## Relationship to dance development

The gantry is intended to make supported experimentation more flexible. Results must still identify when the harness bears load or changes the robot's movement. A dance completed with assistance does not establish independent balance.

Source: Dylan Weaver's December 13 project update. See the [project update](PROJECT_UPDATE_2026-12-13.md), [roadmap](ROADMAP.md) and [tested status](TESTED_STATUS.md).
