# Demo presentation

**Latest update, December 13, 2026:** Dylan reports that multiple technology demos went extremely well. The next phase is dance development and a larger gantry-style harness for supported testing. Read the [project update](../docs/PROJECT_UPDATE_2026-12-13.md) and [roadmap](../docs/ROADMAP.md).

| File | Use |
| --- | --- |
| [Sharing deck](G1_Technology_Demo_Dance_Share.pptx) | About 7.6 MB. Five editable slides with both embedded videos re-encoded to 960-pixel width. Try this copy for chat uploads. |
| [Original deck](G1_Technology_Demo_Dance.pptx) | About 55.4 MB. Original embedded videos and original presentation package, unchanged. Best for offline presenting at original video quality. |
| [Simulation preview](Daoma_MuJoCo_Dance.png) | Still image from the Daoma simulation, not physical robot footage. |

The five slides introduce the robot, explain voice flow, show the Daoma MuJoCo simulation, show a separately labelled 32-second real-robot clip, and summarize the prototype's next steps. Download the PPTX from GitHub to play embedded videos in a compatible PowerPoint installation. GitHub's file view may not preview the deck or play its videos.

The deck is a historical demonstration. Read the [tested status](../docs/TESTED_STATUS.md) for the later hardware limitations and current offline test results. A short recorded hardware clip does not prove autonomous balance, safe recovery or a complete hardware dance.

## Upload troubleshooting

The original contains approximately 52.7 MB of MP4 payloads. The sharing copy keeps both clips, using smaller H.264/AAC encodings. Slide XML, masters, layouts, notes, images and relationship files remain byte-for-byte unchanged. Lower video resolution and additional video compression are the tradeoff.

Select the main `.pptx` file when uploading. A file whose name starts with `~$` is an Office lock file, often only a few hundred bytes, and is not a presentation. PowerPoint normally removes it after closing the deck. It is excluded from this repository.

The smaller sharing copy uploaded successfully to the project chat on December 13. It is the primary presentation download. The original was removed from the local working presentation folder at Dylan's request; the repository retains its previously published copy for reference.

## Presenting the demo

Use the simulation clip as the fallback demonstration. Keep its simulation label visible. Historical harness-supported robot footage can illustrate progress while the operator explains the unresolved handoff/recovery issue.

For a live voice session, use the separately maintained local demo app and verify microphone permissions, audio output and network/API access before presenting. Default feedback protection pauses microphone capture during replies. Interruption requires the app's barge-in option and suitable audio setup. Voice chat provides no motor control or hardware emergency stop.

Live hardware rehearsal requires the operator, harness/support and the robot's independent stop procedure. The latest stable handoff requires power cycling between dances after release. A slide or software holding message does not establish balanced standing.

The older local Word runbook is excluded because it references a different slide count and contains obsolete holding/harness instructions. This page and the tested-status document provide the accompanying GitHub notes.
