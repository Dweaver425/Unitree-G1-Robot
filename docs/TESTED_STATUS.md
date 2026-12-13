# Tested project status

Documentation refreshed December 13, 2026. The latest project-owner update reports multiple technology demos that went extremely well. The latest detailed controller/hardware handoff remains November 23; the offline training stop record is November 26. These dates describe different workstreams. No robot connection, motor command, new training run or fresh hardware rehearsal occurred during this documentation update.

## Latest project-owner update

On December 13, Dylan reported that he has delivered multiple technology demos and that they went extremely well. This adds a successful demonstration milestone. Specific event dates and quantitative measurements were not supplied, so this report does not assign new pass results to individual policies or controller fixes.

Next priorities are developing dances and building a larger gantry-style harness, inspired by a giant 3D printer, to let the robot move more freely while catching falls to reduce damage during testing. The harness is planned and has no construction or catch-test evidence yet. See the [project update](PROJECT_UPDATE_2026-12-13.md) and [concept note](GANTRY_HARNESS_CONCEPT.md).

## Evidence and interpretation

| Area / date | Test or observation | Result and limit |
| --- | --- | --- |
| Factory routines, October 13 | Manufacturer-controlled Welcome and Popping; ROS telemetry recorded | Physical factory motion observed. Baseline and dance captures recorded. See [experiment ledger](EXPERIMENTS.md). Factory success does not qualify custom policies. |
| Single Ladies reference, October 19 | 29-to-23 joint conversion, 50 Hz, finite values and static joint limits | 700 frames, 23 joints, zero position-limit violations. Peak speed 9.317739 rad/s. Static QA only. |
| Salsa simulation, October 20 | 15-second and full-duration runs | Both completed, but approximately 179.5-degree roll failed the stability screen. See [simulation report](SIMULATION_2026-10-20.md). |
| Runtime reset and FK, November 3 | Reset correction and reference parity in the external Unitree runtime | Recorded reset FK discrepancy 1.61e-7 m; reference position discrepancy 1.38e-7 m. Runtime-specific historical integration results, not rerun here. |
| Reference inventory, November 3 | 26 references converted by joint name with FK/velocity rebuild | All 26 passed resulting static schema/position checks after corrections up to 0.0087941 rad. References are not trained policies. Contact feasibility remains separate. |
| Single Ladies nominal policy, November 3 | model_700.pt, seeds 0/7/42 | Full 13.98-second nominal completion recorded; seed 42 joint RMSE 0.18695 rad. Deployment-limited rollout aborted at 0.22 seconds on target-error guard. Not qualified for hardware. |
| Export parity, November 3 | 124-observation / 23-action ONNX vs Torch on 763 real/random observations | Maximum raw-action difference 2.15e-6. Native deployment observation discrepancy 3.04e-7, target-transform discrepancy zero. Parity does not establish physical stability. |
| High-level CLI, November 22 | Operator-confirmed Mac walk/run and app coexistence | Recorded actual walking/running and stand/balance use. Wave did not work; shake fix had no operator confirmation. Other state-change commands remain unverified. These are historical observations, not a currently qualified complete CLI. |
| Daoma interface, November 22–23 | Deployed policy dimensions, SDK joint map, NPZ/policy hashes | Recorded [1,124] input and [1,23] output, matching 23 motor slots. Asset hashes matched the upstream manifest. Correct dimensions alone do not validate entry, balance or exit. |
| Daoma simulation, November 23 handoff | CPU trained-policy rollout, 6,197 steps at 50 Hz | Finished 123.94 seconds; summary reports no fall. Joint-error fields are null, so no tracking-error claim is available. See [saved summary](evidence/daoma_simulation_summary.json). |
| SDK handoff v3, November 23 | Control switch request followed by FSM read | Switch RPC returned success, but FSM read remained 801 rather than the expected 1000. Launcher exited before dance. Successful v3 physical rehearsal remains unverified. |
| Stable hardware dance build, November 23 | Later handoff reports all nine existing pretrained dances working | Harness-supported demonstration only. Sequence stands up, dances, returns briefly to standing, then releases. End-of-run freeze/app-control recovery still requires a power cycle between dances. No seamless app/dance/app transition or harness-free qualification. |
| Realtime voice, November 18–23 records | Session configuration, text-triggered audio and synthetic-speech response | Service tests returned generated audio. Later operator confirmation records robot-speaker playback after a stale audio process released the device. Full live microphone/reply flow was not freshly verified here. |
| Song cancellation | Local playback/stop path | Local cancellation path tested. Live voice recognition over music remains unconfirmed. Voice chat sends no motor commands and provides no robot emergency stop. |
| Limited training queue, November 19–26 | Fresh constrained holdouts, checkpoint/hash checks | Single Ladies, StepTouch and DWG attempts remained needs_more_training. StepTouch holdouts: 1.28/3.00/1.54 seconds for seeds 42/0/7. DWG: 1.36/3.00/3.00 seconds for its deterministic-start stage. Qualified commissioning prefixes remained zero. |
| Tech demos, reported December 13 | Project owner reports multiple completed technology demos | Dylan reports they went extremely well. Qualitative demonstration milestone; individual dates, metrics and new controller qualification results were not supplied. |
| Offline queue stop, November 26 | Stop flag and process reconciliation | Record states preparation stopped, no remaining training/evaluation process, checkpoints preserved. No new training is authorized by this documentation task. |

The November 22 handoff claimed recovery was fixed, but the later November 23 stable handoff again requires rebooting between dances. This document uses the later, more restrictive observation. The notes disagree about the root cause, so no root-cause conclusion is promoted. A task name containing “No-State-Estimation” does not by itself establish the controller's balancing behavior.

## Nine recorded hardware demo dances

These are the names and durations in the November 23 stable handoff. They are separate from the custom training queue's unqualified packages.

| Dance | Recorded length |
| --- | --- |
| Charleston | 20.3 s |
| Andria Happy | 26.8 s |
| Dahuajiao | 46.6 s |
| Tatsia | 108.2 s |
| Daoma | 123.9 s |
| Dance 1, subject 1 | 131.5 s |
| Dance 1, subject 2 | 131.5 s |
| Lucifer | 164.6 s |
| Huhuashizhe | 194.0 s |

## Fresh offline checks, December 13

Host: Windows PowerShell, Python 3.12.10. The following tests ran against the existing local project workspace, including uncommitted pipeline/demo files. This documentation-only commit does not publish that entire application or those uncommitted tools. The historical runtime/GPU integration checks were not repeated. Explicit ERROR messages printed by passing rejection tests are expected diagnostics; the counts below use unittest's final results.

| Command / working directory | Result |
| --- | --- |
| `python -m unittest discover -s tools/sim2real -p 'test_*.py' -v` / repository | 12 discovered: 10 passed, 2 skipped (POSIX Bash required). |
| `python -m unittest discover -s tools/dance23 -p 'test_*.py' -v` / repository | 36 discovered: 30 passed, 5 errors, 1 skipped. Four errors depend on unavailable Windows signal.SIGKILL; one controller-proof fixture reports an identity mismatch for a POSIX path. The skipped ownership test requires WSL procfs. |
| `python -m unittest discover -s tests -p 'test_*.py' -v` / repository | 42 passed. CPU/fake-transport operator gates, package integrity and trial/session logging. No real SDK or robot transport. |
| `python -m unittest discover -s demo_v2/tests -v` / parent workspace | 22 discovered: 20 passed, 2 errors. Both DaomaInterfaceTests reference find_control_interface, absent from the current thin launcher wrapper after the runner refactor. |
| Original presentation package | ZIP CRC check, all XML parsing and all internal relationship targets passed. Five slides and two embedded MP4s. |
| Sharing presentation package | Package integrity passed; only the two MP4 payloads changed. PowerPoint opened and rendered all five slides; each render was visually inspected. Embedded playback was not interactively tested. See [presentation notes](../presentation/README.md). |

These results are not an all-green regression run. No source/controller code changed to conceal or bypass the failures. Re-run platform-dependent tests in their documented WSL environment before treating the pipeline as qualified.

## Source records consulted

The following local project records supplied the historical observations; their raw captures, private network identifiers and full machine paths are intentionally excluded from this documentation export:

- `docs/handoffs/HANDOFF_2026-11-23_STABLE.md` (later stable hardware state).
- `docs/handoffs/HANDOFF_2026-11-23_DAOMA.md` (v3 failure, asset verification and voice confirmation).
- `docs/handoffs/HANDOFF_2026-11-22.md` (CLI observations; superseded recovery claim).
- `demo_v2/README.md`, `demo_v2/START_HERE.md` and `demo_v2/tests/test_demo.py`.
- Local repository `docs/DANCE23_PROGRESS_2026-11-03.md` and `docs/OFFLINE_PREP_STATUS.md` (November 26 stop record).
- Existing published [experiment ledger](EXPERIMENTS.md), [October simulation](SIMULATION_2026-10-20.md) and [review](REVIEW_2026-10-20.md).

The two JSON evidence files are copies of the saved summaries, not newly computed evaluations. Recording metadata identifies a 1920 × 1080, approximately 124-second simulation capture with no robot connections. The deck also contains a separately labelled 32-second real-robot clip; its presence does not validate a full-duration hardware trial.
