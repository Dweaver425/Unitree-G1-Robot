# Demo presentation

**Latest update, December 13, 2026:** I have delivered multiple technology demos that went extremely well. My next phase is dance development and a larger gantry-style harness for supported testing. I describe my plans in the [project update](../docs/PROJECT_UPDATE_2026-12-13.md) and [roadmap](../docs/ROADMAP.md).

| File | Use |
| --- | --- |
| [Sharing deck](G1_Technology_Demo_Dance_Share.pptx) | About 7.6 MB. Five editable slides with both embedded videos re-encoded to 960-pixel width. Try this copy for chat uploads. |
| [Original deck](G1_Technology_Demo_Dance.pptx) | About 55.4 MB. Original embedded videos and original presentation package, unchanged. Best for offline presenting at original video quality. |
| [Simulation preview](Daoma_MuJoCo_Dance.png) | Still image from the Daoma simulation, not physical robot footage. |

I use these five slides to introduce my robot, explain the voice flow, show the Daoma MuJoCo simulation and a separately labelled 32-second real-robot clip, and summarize my next steps. I download the PPTX to play its embedded videos in PowerPoint. GitHub's file view may not preview the deck or play its videos.

I preserve this deck as a record of my demonstration. I track later hardware limitations and offline test results in my [tested status](../docs/TESTED_STATUS.md). I do not use a short hardware clip to establish autonomous balance, safe recovery or a complete hardware dance.

## My standalone demo videos

I have also included the original clips separately from my PowerPoint:

- [My harness-supported dance demo, 32.14 seconds](videos/IMG_0215.MP4).
- [My hallway walking demo, 11.13 seconds](videos/54cab00ffd7a4885bc1449ca896e49a2.MP4).

I keep descriptions and metadata in my [video gallery](videos/README.md).

## Upload troubleshooting

The original contains approximately 52.7 MB of MP4 payloads. The sharing copy keeps both clips, using smaller H.264/AAC encodings. Slide XML, masters, layouts, notes, images and relationship files remain byte-for-byte unchanged. Lower video resolution and additional video compression are the tradeoff.

I select the main `.pptx` file when uploading. A file whose name starts with `~$` is an Office lock file, often only a few hundred bytes, and is not a presentation. PowerPoint normally removes it after closing the deck. It is excluded from this repository.

I successfully uploaded the smaller sharing copy to my project chat on December 13 and use it as my primary presentation download. I removed the original from my local working presentation folder, while keeping its previously published copy in this repository for reference.

## Presenting the demo

I use the simulation clip as my fallback demonstration and keep its simulation label visible. I use the historical harness-supported footage to illustrate my progress while explaining the unresolved handoff/recovery issue.

For a live voice session, I use my [Realtime voice chatbot](../demo_v2/README.md) and check microphone permissions, audio output and network/API access before presenting. Default feedback protection pauses microphone capture during replies. Interruption requires the app's barge-in option and suitable audio setup. Voice chat provides no motor control or hardware emergency stop.

For live hardware rehearsals, I need an operator, harness/support and my robot's independent stop procedure. The latest stable handoff requires power cycling between dances after release. A slide or software holding message does not establish balanced standing.

I have excluded my older local Word runbook because it references a different slide count and contains obsolete holding/harness instructions. I use this page and my tested-status document as the accompanying GitHub notes.
