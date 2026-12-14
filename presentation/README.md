# Demo presentation

For my demos, I used five slides to introduce the G1, explain the voice system and show two different kinds of movement. The Daoma clip comes from MuJoCo. The 32-second clip shows the physical robot under support.

Download a deck and open it in PowerPoint to play the videos. [Project update](../docs/PROJECT_UPDATE_2026-12-13.md) · [Roadmap](../docs/ROADMAP.md)

| File | Use |
| --- | --- |
| [Sharing deck](G1_Technology_Demo_Dance_Share.pptx) | About 7.6 MB. Five editable slides with both embedded videos re-encoded to 960-pixel width. Try this copy for chat uploads. |
| [Original deck](G1_Technology_Demo_Dance.pptx) | About 55.4 MB. Original embedded videos and original presentation package, unchanged. Best for offline presenting at original video quality. |
| [Simulation preview](Daoma_MuJoCo_Dance.png) | Still image from the Daoma simulation, not physical robot footage. |

The hardware clip shows part of a supported routine. Independent balance, safe recovery and a full hardware performance each need separate evidence. [Test history](../docs/TESTED_STATUS.md)

## Standalone video gallery

- [Harness-supported dance, 32.14 seconds](videos/IMG_0215.MP4)
- [Hallway walk, 11.13 seconds](videos/54cab00ffd7a4885bc1449ca896e49a2.MP4)
- [Clip descriptions and recording details](videos/README.md)

## Upload troubleshooting

The original contains approximately 52.7 MB of MP4 payloads. The sharing copy keeps both clips, using smaller H.264/AAC encodings. Slide XML, masters, layouts, notes, images and relationship files remain byte-for-byte unchanged. Lower video resolution and additional video compression are the tradeoff.

I select the main `.pptx` file when uploading. A file whose name starts with `~$` is an Office lock file, often only a few hundred bytes, and is not a presentation. PowerPoint normally removes it after closing the deck. It is excluded from this repository.

I successfully uploaded the smaller sharing copy to my project chat on December 13 and use it as my primary presentation download. I removed the original from my local working presentation folder, while keeping its previously published copy in this repository for reference.

## Presenting the demo

My fallback is the simulation clip, with its label visible. The supported dance footage gives me a chance to explain why returning control to the operator still needs work.

For a live voice session, I use my [Realtime voice chatbot](../demo_v2/README.md) and check microphone permissions, audio output and network/API access before presenting. Default feedback protection pauses microphone capture during replies. Interruption requires the app's barge-in option and suitable audio setup. Voice chat provides no motor control or hardware emergency stop.

For live hardware rehearsals, I need an operator, harness/support and my robot's independent stop procedure. The latest stable handoff requires power cycling between dances after release. A slide or software holding message does not establish balanced standing.

I have excluded my older local Word runbook because it references a different slide count and contains obsolete holding/harness instructions. I use this page and my tested-status document as the accompanying GitHub notes.
