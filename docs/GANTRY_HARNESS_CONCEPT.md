# Gantry harness concept

I recorded this proposed development on December 13, 2026. I am documenting my goals and open design decisions before completing or testing the system.

## Goal

I want to build a large gantry-style harness for my Unitree G1, inspired by the frame and moving carriage of a giant 3D printer. I want my robot to move around a larger test area with support available above it. If it loses balance during dance development, my goal is for the system to catch the fall and reduce the risk of damage.

I show my existing overhead support setup in my [lab dance clip](../presentation/videos/IMG_0215.MP4). I want my proposed gantry to give me a larger useful movement area than that current setup.

## What I want the system to do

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
- How I will record support contact and distinguish assisted motion from independent balance.

I need to resolve these questions during design. I have not selected motor sizes, load ratings, structural dimensions or approved attachment points.

## Planned development sequence

1. I will define the intended robot motions, workspace and fall scenarios.
2. I will develop the frame/support concept and document its design assumptions and limits.
3. I will build and verify the support system through a staged validation plan before relying on it for robot trials.
4. I will record initial supported trials and refine the design using the observed movement and catch behavior.

I will track frame completion and verified fall support as separate milestones. I will record construction and test evidence before treating the system as ready.

## Relationship to dance development

I intend the gantry to make my supported experiments more flexible. I will record when the harness bears load or changes my robot's movement. I will distinguish assisted dance completion from independent balance.

I introduced this idea in my [December 13 project update](PROJECT_UPDATE_2026-12-13.md). I track the next steps in my [roadmap](ROADMAP.md) and the results in my [tested status](TESTED_STATUS.md).
