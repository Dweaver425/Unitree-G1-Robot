# My project workspaces and verified environment

I checked these files and environments on December 13, 2026. I use this page as my current environment reference; my October handoffs and runbooks preserve earlier states.

## My shared Mac/Windows project and published repository

My Mac workspace is my Shared Documents project folder. I also access it from Windows at:

```text
C:\Users\Dylan\Shared Documents\Projects\G1 Robot
```

| Local path relative to that root | What I have there |
| --- | --- |
| `g1-dance-sim2real/` | My original local Git checkout, including uncommitted pipeline code, documentation and shell-script changes. |
| `g1-dance-sim2real/tools/dance23/` | My newer 23-DOF reference, training, constrained evaluation, export, logging, qualification and session tools. |
| `g1-dance-sim2real/tests/` | My offline trial/session tests using fake transport. |
| `g1-dance-sim2real/logs/dance23/` | My recorded evaluations, training queue state and qualification reports. |
| `scripts/dance_runner.py` | My shared nine-dance launcher; individual dance scripts wrap this runner. |
| `demo_v2/` | My shared-workspace voice app, read-only inspection helpers, motion screens, tests, simulation capture tools and stable snapshot. |
| `demo_v2/presentation/` | My working sharing PowerPoint and associated demo media. I removed the original large working deck after creating the sharing copy. |
| `archives/imports/g1_mac_mirror.tgz` | My preserved mirror archive, containing 143 regular files. It includes pipeline, documentation and logging records; it is not a live Mac inventory. |
| `archives/github-docs-2026-12-13/` | The clean publication checkout I use for the recent GitHub updates, preserving the original checkout's uncommitted work. |

My published GitHub repository contains my [voice chatbot and its offline tests](../demo_v2/README.md), the documentation, older comparison suite, presentation and selected videos. It does not contain every local pipeline source, model, environment or captured log. I distinguish published files from local-only paths in this map rather than treating all working copies as synchronized.

## My WSL and RTX 5090 training environment

I verified Ubuntu-24.04 on WSL2 and the following native root:

```text
/home/dylan/projects/G1 Robot
```

I found `unitree_rl_mjlab`, `g1-dance-sim2real`, `g1-moves`, `scripts`, `sim2sim_out`, `g1-assets`, `mjlab-gui`, `g1-dance-rl`, `g1-23dof-template` and `mjlab-upstream` beneath it. I did not find a native `demo_v2` directory there.

My `unitree_rl_mjlab` checkout is at `1425b15`, with local generated/untracked reference and deployment files. I verified the following installed environment through `.venv-unitree/bin/python` package metadata:

| Component | Verified value |
| --- | --- |
| GPU | NVIDIA GeForce RTX 5090 |
| GPU memory reported by `nvidia-smi` | 32,607 MiB |
| NVIDIA driver | 621.47, reported in both Windows and WSL |
| Python | 3.11.17 |
| MJLab | 1.2.0 |
| MuJoCo | 3.5.0 |
| MuJoCo Warp | 3.5.0 |
| Warp (`warp-lang`) | 1.12.0 |
| Torch | 2.14.1 |
| RSL-RL (`rsl-rl-lib`) | 5.0.1 |
| ONNX Runtime / ONNX Runtime GPU | Neither distribution is installed in this specific environment. My earlier export-parity results are historical and do not establish that this environment can currently run ONNX inference. |

I keep my newer `tools/dance23/` code in the Windows checkout, accessible in WSL at:

```text
/mnt/c/Users/Dylan/Shared Documents/Projects/G1 Robot/g1-dance-sim2real
```

The native WSL `g1-dance-sim2real/` directory is a different copy with older documentation, `deploy_bundles/`, configuration entries and export helpers. It has no `tools/dance23/` directory. I do not substitute that path when running the newer pipeline tests.

## My verified references, deployment assets and saved training state

I found 26 NPZ references in each of these native Unitree-runtime directories:

```text
src/assets/motions/g1_23dof/generated_20261103/
src/assets/motions/g1_23dof/generated_20261103_limited/
```

I found 14 saved run directories in `unitree_rl_mjlab/logs/rsl_rl/g1_23dof_tracking/`, including November 19 Single Ladies and November 25–26 StepTouch, DWG and DadDance attempts. File presence does not establish successful qualification.

I verified all nine named demo deployment directories under `unitree_rl_mjlab/deploy/robots/g1_23dof/config/policy/mimic/`: `Charleston_dance`, `Andria_Happy_v1_C3D`, `dahuajiao_even_23dof_modified`, `ANDREAS_Tatsia`, `daoma_23dof_gmr`, `dance1_subject1`, `dance1_subject2`, `Lucifer_23dof_new` and `huhuashizhe_23dof_omni`. My native WSL `g1-dance-sim2real/deploy_bundles/` also holds additional exported motion bundles. I have not promoted those additional bundles to hardware-tested status.

I read the actual saved queue state from the Windows project's `g1-dance-sim2real/logs/dance23/queue_20261119/state.json`:

- My queue contains 26 dance entries.
- Its phase is `stopped_by_stop_flag`, with `active: null` and `qualified_prefix_count: 0`.
- Its saved stop time is November 26 at 07:30:29 UTC, or 2:30:29 AM Eastern. My earlier prose describes the stop flag appearing at 2:27 AM; the JSON records the later acknowledgment.
- I found seven saved `pipeline_status.json` files under the inspected local `logs/dance23/` tree; all report `needs_more_training`.
- I found no matching `tools/dance23/train`, `evaluate`, `finish_run` or `offline_queue` process during the WSL audit. This was a process-name check, not a claim that every possible compute job was inspected.

I started WSL to read these records and run offline tests. I did not restart the training queue, launch a simulation dance or contact the robot.

## My Mac workspace and runtime verification

My Mac workspace is the Shared Documents project folder, which I access here through the Windows path shown above. I confirmed this workspace identity in my December 13 project update. I use the inspected shared source files as my project files, rather than labeling them as an old Mac snapshot.

My shared source contains the nine-dance runner, thin per-dance wrappers, `demo_v2/realtime_chat.py`, inspection helpers and the November 23 stable snapshot. My voice app uses the Mac microphone and can route playback locally or through SSH; its source explicitly has no motor control.

My older handoffs record `/Users/dylanweaver/Documents/Projects/G1 Robot` as a Mac-side path. I retain that as historical context, rather than assuming it is the current path to Shared Documents on the Mac.

I have inspected the shared files, but I have not checked the running Mac environment, installed packages, microphone or audio devices in this audit. A direct SSH attempt failed authentication; that limits runtime verification, not access to my shared project source.

My `archives/imports/g1_mac_mirror.tgz` is a separate historical archive. Of its 143 regular files with corresponding shared-workspace paths, 132 matched the current bytes and 11 differed. I keep that archive distinction separate from my current Shared Documents workspace.

## My fresh offline test results in WSL

I ran these against the Windows-mounted working checkout using the native `.venv-unitree/bin/python` interpreter above:

| Suite | Result on December 13 |
| --- | --- |
| `python -m unittest discover -s tools/dance23 -p 'test_*.py'` | 36 passed, no skips. This resolves the five Windows-host errors for this suite when run in WSL. |
| `python -m unittest discover -s tests -p 'test_*.py'` | 42 passed, no skips. Transport remains fake/offline. |
| `python -m unittest discover -s tools/sim2real -p 'test_*.py'` | 12 discovered: 10 passed, 1 failure and 1 error. The offline-mode test expects a successful cancellation but the modified local legacy runner rejects its 29-joint physical path for the confirmed 23-DOF robot. The shell syntax test fails on the local `dryrun_all.sh`. |

My earlier Windows voice-demo run still has 20 passing tests and two stale interface-test errors. I did not rerun live audio or API sessions during this environment audit.

I have changed documentation only. I have not changed the runner, tests, training code, environment packages or deployment assets to alter these results.
