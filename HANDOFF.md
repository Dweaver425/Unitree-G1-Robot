# Unitree G1 EDU Dance — Project Handoff

I preserve this document as a historical record. I use my [December 13 workspace map](docs/WORKSPACE_MAP.md) and [tested status](docs/TESTED_STATUS.md) for the current environment and later results.

> Historical snapshot from 2026-10-19. Current private repository:
> [Unitree-G1-Robot](https://github.com/Dweaver425/Unitree-G1-Robot).
> Later verified changes: [review](docs/REVIEW_2026-10-20.md) and
> [simulation results](docs/SIMULATION_2026-10-20.md).
> Repository-creation statements below describe the earlier date.

**As-of:** 2026-10-19  
**Proposed repository:** `g1-dance-sim2real` (working name; not created on GitHub)  
**Project state:** motion conversion and static QA working; 23-DOF policy training blocked at optional logging initialization; no validated physical deployment of the new 23-DOF policy.  
**Mission:** build a reproducible, documented pipeline to acquire/retarget dance references, train Unitree G1 EDU 23-DOF motion-tracking controllers on an RTX 5090, benchmark in simulation, and only after safety/compatibility review evaluate on the real G1. Compare against passive physical telemetry from successful factory motions.

> **Handoff principle:** Do not equate a reference motion, a policy that works in MJLab, a factory motion, and a policy proven safe on physical hardware. Their control stacks, observations, action transforms, and validation states differ. Never automatically run unvalidated ONNX models on the physical robot.

## 0. Read this first: what is confirmed vs. unknown

**Confirmed from supplied terminal output**

- G1 `/lowstate` reports `mode_machine: 4`, and a factory-dance recording shows 23 moving body-joint slots; motor indices **13, 14, 20, 21, 27, 28** did not move in that recording. This agrees with Unitree's 23-DOF example. It does **not** prove the absence of every optional actuator or apply to every possible G1 variant.
- Robot executed Welcome Dance successfully via Unitree's app. Other built-in dances were reported to perform smoothly and accurately. Factory mimic-motion catalogue query succeeded with API status `0`, including dance IDs listed in `docs/MOTION_CATALOG.md`.
- Saved passive ROS 2 recordings from the G1; exact paths and counts below.
- Original locally collected G1 Moves dance library has 28 named references; prior 29-DOF training batch was reported as 28/28 successful at saving model checkpoints. Completion is **not** evidence all policies tracked acceptably or were deployable.
- `J_ShortDance13_SingleLadies` was converted from 120 Hz / 29 DOF into a 120-Hz / 23-DOF intermediate CSV, then an official 50-Hz / 23-DOF NPZ. The final NPZ has 700 frames and passes data finiteness and 23 model joint-position limit checks.
- The RTX 5090 works in WSL2 with CUDA when the correct WSL-supplied CUDA driver library is prepended to `LD_LIBRARY_PATH` for the pinned Unitree environment.
- Unitree 23-DOF training built the scene and 124-input/23-output actor and 256-input critic, but **failed before iteration 1** at W&B logger initialization. No successful retry with TensorBoard has been supplied as of this handoff.

**Unknown / not yet verified**

- A completed, healthy training run and numerical tracking evaluation for a 23-DOF policy; a saved 23-DOF checkpoint; a validated ONNX export; independent sim-to-sim deployment; any physical test of a new 23-DOF policy.
- Contact feasibility, foot slip, center-of-mass support, accelerations, actuator thermal/current headroom, and perturbation robustness of the Single Ladies retarget. Passing model joint limits is insufficient.
- Whether the 23-DOF CSV/NPZ coordinate frame, root tracking, body ordering, and reference pose need additional correction; start/end continuity needs review.
- Dataset redistribution permissions, intellectual-property approvals for the university robot/project, exact current installed sources/dirty git state, and my intended public/private GitHub visibility.

### Status board

| Workstream | Status | Evidence / next gate |
|---|---|---|
| Robot ROS2 connectivity | **Observed working** | `/lowstate` ~920 Hz in one test; `/secondary_imu` active |
| Factory dance invocation | **Observed working** | official app and native high-level FSM mimic motions |
| Factory passive telemetry | **Recorded** | 4 ROS bags, details below |
| 29-DOF RL dances | **Prior training completed, readiness unknown** | 28/28 reported runs; do not deploy unchanged |
| Single Ladies 23-DOF CSV | **Produced** | `SingleLadies_23dof_source120.csv`, 1,681 × 30 |
| Single Ladies 23-DOF NPZ | **Produced and statically validated** | 700 × 23, 50 Hz, no joint-limit violations |
| Compatible 23-DOF Python env | **Working** | `mjlab 1.2.0`, `mujoco 3.5.0`, `mujoco-warp 3.5.0`, `warp-lang 1.12.0` |
| Single Ladies 23-DOF training | **Blocked before iteration 1** | fix W&B incompatibility via TensorBoard logger |
| Batch motion conversion | **Planned** | automate and validate inventory, no confirmed run |
| Physical custom 23-DOF policy | **NOT validated** | requires simulation and control interface audit |
| GitHub repository | **Not created** | this handoff/starter is the proposed first commit |

## 1. Systems and directory map

### RTX 5090 Windows PC + WSL2 Ubuntu 24.04 (training host)

```text
/home/dylan/projects/G1 Robot/
├── g1-moves/                     # Existing 28-motion public dance reference library
│   └── dance/J_ShortDance13_SingleLadies/
│       ├── training/J_ShortDance13_SingleLadies.npz           # (841,29) @ 60 Hz
│       ├── training_120hz/J_ShortDance13_SingleLadies.npz     # (1681,29) @120 Hz
│       └── training_120hz_fk/J_ShortDance13_SingleLadies.npz  # (1681,29) @120 Hz; chosen source
├── mjlab-upstream/               # Existing ORIGINAL 29-DOF training environment (.venv)
├── mjlab-gui/                    # Existing GUI tools; inspect before incorporating
├── g1-assets/                    # Existing 29-DOF model/meshes; inspect ownership/license
└── unitree_rl_mjlab/            # Official Unitree fork + new 23-DOF work
    ├── .venv-unitree/           # Isolated working Python environment; never commit
    ├── scripts/csv_to_npz.py
    ├── scripts/train.py
    ├── src/assets/robots/unitree_g1/xmls/g1_23dof.xml
    └── src/assets/motions/g1_23dof/
        ├── SingleLadies_23dof_source120.csv            # Created, ~627 KB
        └── SingleLadies_23dof_50hz.npz                 # Created, 700 frames
```

**RTX 5090:** ~32 GiB VRAM. The PC's WSL2 Ubuntu 24.04 uses the `dylan` account. Shell sessions sometimes begin in `/mnt/c/Users/Dylan`, so explicitly `cd` into the correct Linux project directory. A Mac can SSH into the Windows host and then enter WSL; Mac paths are not interchangeable with WSL paths.

### Physical Unitree G1 EDU (robot onboard computer)

```text
/home/unitree/g1_calibration/
├── baseline_20261013_045303/
├── factory_dance_20261013_050357/
├── physical_dance_20261013_050615/
└── popping_602_20261013_051816/

/home/unitree/ros2_ws/            # ROS 2 Foxy Unitree workspace
/home/unitree/g1_dance/           # Legacy experimental custom-policy control/logging code
/home/unitree/g1_dance/RoboJuDo/  # Legacy physical deployment dependencies
```

G1 ROS examples located at:

```text
/home/unitree/ros2_ws/build/unitree_ros2_example/g1_loco_client_example
/home/unitree/ros2_ws/src/build/unitree_ros2_example/g1_loco_client_example
/home/unitree/ros2_ws/src/install/unitree_ros2_example/bin/g1_loco_client_example
```

The Mac formerly held scripts under `/Users/dylanweaver/Documents/Projects/G1 Robot/scripts/` (e.g., `run_g1_moves.py`, `g1_dance_logger.py`, `g1_voice_assistant_v3.py`). These are historical **independent working copies**; no automatic synchronization should be assumed. Avoid committing saved IP addresses, credentials, controller identities, or nonpublic robot/site data.

## 2. Chronology and decisions

- **2026-10-07 to 10-10:** Ran 29-DOF dance training in MJLab on RTX 5090; reported 28/28 saved runs with 0 failed. Additional 120-Hz Disco and Blunt iterations, evaluations and policy exports were produced. Several policy/motion interfaces differ and require exact pairing.
- **2026-10-08/09:** Historical custom physical G1 policy experiments using a RoboJuDo/Unitree script, including a 5-second `J_Dance21_Blunt` run; significant sim-to-real mismatch / safety stops observed. This code is not a validated deployment pipeline; see §8.
- **2026-10-13:** Recorded `/lowstate` and `/secondary_imu`; analyzed motion in 23 joint slots, with 6 silent slots. Successfully operated manufacturer factory dances, retrieved available mimic-motion catalogue through ROS sport API; `550602` Popping alternate executed.
- **2026-10-13:** Chose Single Ladies as first manageable dance to adapt. Initial source NPZ contained `(1681,29)` at 120 Hz.
- **2026-10-19:** Created 23-DOF CSV (29→23 by joint names), created dedicated `.venv-unitree`, resolved MuJoCo/Warp version mismatch, corrected WSL CUDA driver library lookup, created valid 23-DOF NPZ at 50 Hz. Joint-limit review showed 0 violations, peak joint velocity 9.317739 rad/s, root height ~0.775–0.816 m, quaternion norm error 1.19e-7.
- **2026-10-19:** Started 100-iteration smoke training, but stopped at W&B/Pydantic error in logging **before first iteration**. Most recent proposed fix: `--agent.logger tensorboard`; not yet confirmed executed.
- **2026-10-19:** Began cataloguing publicly available G1 motion references for eventual multi-dance batch conversion/training; see `docs/MOTION_CATALOG.md`.

### Robot type and joint-order change (important correction)

Earlier custom experiments/scripts used **29 command/output slots**, and an older handoff labeled the physical setup "29-joint/mode-15." That historical assumption must **not** be carried into deployment planning. Subsequent direct physical telemetry and the official G1 example indicate **23 active motion joints** in `mode_machine=4` for this robot/session. Unitree's 23-DOF motion-control config uses the following retained 29-slot indices:

```python
G1_23_FROM_29_JOINT_INDICES = [
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12,
    15, 16, 17, 18, 19,
    22, 23, 24, 25, 26,
]
```

The six removed joint **names** are:

```text
waist_roll_joint
waist_pitch_joint
left_wrist_pitch_joint
left_wrist_yaw_joint
right_wrist_pitch_joint
right_wrist_yaw_joint
```

The 29-to-23 motion CSV was mapped using verified **joint names from both model XML files**; do not blindly slice arbitrary files from other sources, because their joint order may differ.

## 3. Factory G1 motion control and observed telemetry

### Firmware dance list query — confirmed

- Unitree's current native SDK2 defines `GetMimicMotion` via high-level sport API ID `7100`, parameter `{"fsm_id":550,"api_id":1}`. The G1 ROS 2 example installed onboard does not expose `--get_mimic_motion`, so a small **read-only ROS 2 Python request/response script** was used instead.
- Robot subscribed to `/api/sport/request` (`unitree_api/msg/Request`), responded on `/api/sport/response` (`unitree_api/msg/Response`), with `Status code: 0` and a structured `motion` map.
- The API listed many gestures as well as the dance and welcome references in `docs/MOTION_CATALOG.md`. These are *firmware routines*, not downloadable trainable reference trajectories.
- Factory dance testing was undertaken only with the physically secured robot and available manufacturer stop procedure. Operator reported visually accurate dance motion; no quantitative reference-vs-actual error can be claimed from visual inspection alone.

### Robot ROS bag inventory — confirmed metadata

| Bag directory under `/home/unitree/g1_calibration` | Duration | Size | `/lowstate` | `/secondary_imu` | Meaning |
|---|---:|---:|---:|---:|---|
| `baseline_20261013_045303` | 59.279 s | 243.6 MiB | 61,641 | 60,971 | stationary baseline |
| `factory_dance_20261013_050357` | 46.934 s | 192.6 MiB | 48,733 | 48,271 | recorded with this name; reportedly stationary |
| `physical_dance_20261013_050615` | 51.380 s | 208.8 MiB | 52,834 | 52,248 | successful factory Welcome Dance |
| `popping_602_20261013_051816` | 48.985 s | 200.0 MiB | 50,606 | 50,135 | recording during factory Popping 602 test; trim idle duration |

The `baseline` bag also registered `/sportmodestate` as a topic with **0 messages**. Do not assume that topic is producing usable body-state data. The sampled physical Welcome Dance `/lowstate` joint velocities reached, for example, 18.8 rad/s at motor 15 and 18.633 rad/s at motor 17; sampled velocities are **observed instantaneous values, not safety limits**. The silent motor slots were `[13,14,20,21,27,28]`. A ~10 s `/lowstate` measurement reported ~920 messages/s; the final bags included hundreds of thousands of readings across experiments.

**Read-only capture recipe** (robot; factory dance controlled separately by approved interface):

```bash
source /opt/ros/foxy/setup.bash
source ~/ros2_ws/install/setup.bash
cd ~/g1_calibration
ros2 bag record -o "factory_motion_$(date +%Y%m%d_%H%M%S)" /lowstate /secondary_imu
# Stop with Ctrl+C and check:
ros2 bag info /home/unitree/g1_calibration/<EXACT_BAG_DIR>
```

Do not treat `/lowstate` recordings as factory controller command references. To derive quantitative tracking error, the reference command timeline or properly synchronized external ground-truth motion is additionally needed. Data collection also must control for stationary lead-in/out and pose estimation drift.

## 4. Training sources and reference motion files

**28 known G1 Moves dance references (29 DOF):** `B_DadDance`, `B_LongDance`, `B_SpiralDance`, `B_StretchDance`, `B_WiggleDance`, `J_Dance0_StepTouch`, `J_Dance1_Modern`, `J_Dance2_Salsa`, `J_Dance3_Woah`, `J_Dance4_Broadway`, `J_Dance5_Hype`, `J_Dance6_Sassy`, `J_Dance7_Party`, `J_Dance8_WestCoast`, `J_Dance9_PeaceMaker`, `J_Dance11_Gnarly`, `J_Dance12_LushLife`, `J_Dance17_Shuffle`, `J_Dance18_TikTok`, `J_Dance19_LetsGO`, `J_Dance20_DWG`, `J_Dance21_Blunt`, `J_Dance22_Thrilling`, `J_Dance23_MidnightSun`, `J_ShortDance13_SingleLadies`, `J_ShortDance14_Disco`, `J_ShortDance15_Nineties`, `J_ShortDance16_JazzWalk`.

The online catalogue separately documents 8 LAFAN1 dance references, 13 DanceDB dance/expressive references, Charleston, and 29-DOF demonstrations. Existing G1 Moves source: <https://huggingface.co/datasets/exptech/g1-moves/tree/main/dance>. Third-party ready-to-retarget 23-DOF asset collection: <https://github.com/awsdkk/Unitree_g1_23dof_Training_Template> (check Git LFS and upstream licensing); another public project: <https://github.com/guoshuhao066-code/g1-dance-pipeline>.

**Catalogue counts are candidates, not safe-to-replay policies**: `28` G1 Moves + `8` LAFAN1 + `13` DanceDB + `1` Charleston + `3` other examples = `53` references or demos, with mixed kinds and possible duplicates, plus `10` firmware routines. Some DanceDB entries are expression rather than dance; do not claim they are 53 unique dance choreographies. No current local download status for the third-party set was verified.

**Licensing:** G1 Moves public source documentation advertises CC BY 4.0; confirm rights of each included asset and commercial/university permissions. An Apache-2.0 license on a training template does **not** automatically relicense LAFAN1 or other underlying motion-capture datasets. For now keep upstream datasets and trained weights outside the GitHub starter until cleared.

## 5. Single Ladies reference: exact conversion and data quality

### Source schema (confirmed)

| Directory/file | FPS | `joint_pos` | Body FK arrays |
|---|---:|---|---|
| `training/J_ShortDance13_SingleLadies.npz` | 60 | `(841,29)` | `(841,30,3/4)` |
| `training_120hz/J_ShortDance13_SingleLadies.npz` | 120 | `(1681,29)` | `(1681,30,3/4)` |
| `training_120hz_fk/J_ShortDance13_SingleLadies.npz` | 120 | `(1681,29)` | `(1681,30,3/4)` |

All three source NPZs contain `fps`, `joint_pos`, `joint_vel`, `body_pos_w`, `body_quat_w`, `body_lin_vel_w`, `body_ang_vel_w`. They contain **no embedded `joint_names`**. The 120-Hz FK variant was selected as source. The original MJLab G1 XML and Unitree 23-DOF G1 XML were parsed for matching joint names. The root position was taken from `body_pos_w[:,0,:]`, and the root quaternion from `body_quat_w[:,0,:]` converted **WXYZ→XYZW** for the official CSV loader. Both frame/root conventions should be revalidated against the loaded models as a separate test if retargeting further sources.

**Intermediate CSV produced:**

```text
/home/dylan/projects/G1 Robot/unitree_rl_mjlab/src/assets/motions/g1_23dof/SingleLadies_23dof_source120.csv
1681 rows × 30 columns = base xyz (3) + root quaternion xyzw (4) + named joint angles (23)
120 Hz, ~14 s, ~627 KB
```

**23-DOF NPZ successfully regenerated through the official Unitree `scripts/csv_to_npz.py`:**

```text
/home/dylan/projects/G1 Robot/unitree_rl_mjlab/src/assets/motions/g1_23dof/SingleLadies_23dof_50hz.npz
fps:            (1,)  [50]
joint_pos:      (700,23)
joint_vel:      (700,23)
body_pos_w:     (700,24,3)
body_quat_w:    (700,24,4)
body_lin_vel_w: (700,24,3)
body_ang_vel_w: (700,24,3)
```

**QA outputs — confirmed:**

```text
Frames 700; joints 23; all values finite = True
Peak absolute joint velocity = 9.317739 rad/s
Joints outside XML position limits = 0 of 23
Base height range = 0.7749393 .. 0.81612146 m
Maximum root quaternion norm error = 1.1920929e-07
```

`csv_to_npz.py` reported `Motion interpolated ... 700 output frames` and completed `Stacking arrays and saving data...`. Note: its version output uses 700 rather than 701 frames; **700 is observed** and should be preserved in logs. This is a kinematic integrity check; does **not** prove stable tracking, legitimate contact forces, lack of self-collision, or safe hardware trajectories.

## 6. Software versions, CUDA, and solved blockers

### Isolated Unitree Python environment (confirmed)

Location: `/home/dylan/projects/G1 Robot/unitree_rl_mjlab/.venv-unitree` (Python 3.11.17)

```text
mjlab           1.2.0
mujoco          3.5.0
mujoco-warp     3.5.0
warp-lang       1.12.0
scipy           1.17.1 (observed installed; constraint was scipy>=1.15)
PyTorch         2.14.1+cu130 (observed after `uv pip install -e .`)
GPU             NVIDIA GeForce RTX 5090
```

PyTorch initially was `2.11.0+cu128`, but `uv pip install -e .` subsequently replaced it with `2.14.1+cu130`; **do not document the former as the current installed version** without checking the environment. Other installed packages included `rsl-rl-lib==5.0.1`, `wandb==0.31.0`, and `pydantic==2.14.1` in the package listing; W&B has been confirmed incompatible with old `start_method` usage. Because packages were pinned later, check live versions if exact reproducibility is needed.

### Installation / compatibility history

1. `python3` from the system shell lacked NumPy; running inside the original MJLab environment with `uv run python` worked.
2. Attempting Unitree conversion with `uv run --project ../mjlab-upstream` loaded a **newer MJLab** and failed at `ImportError: cannot import name 'update_assets' from mjlab.utils.os`.
3. Created **dedicated** `.venv-unitree` and installed Unitree project. `setup.py` requires `mjlab==1.2.0` and `mujoco-warp==3.5.0`.
4. `uv pip install -e .` initially pulled an incompatible **MuJoCo 3.16.0**; `mujoco-warp==3.5.0` failed at `mujoco.mjtEnableBit.mjENBL_MULTICCD` import.
5. Resolved compatibility by pinning `mujoco==3.5.0`, `mujoco-warp==3.5.0`, `warp-lang==1.12.0`, and `scipy>=1.15`. The import/enum test subsequently passed.
6. PyTorch recognized CUDA, but NVIDIA Warp initially failed: `Warp CUDA error 100: no CUDA-capable device is detected`, `ValueError: Invalid device identifier: cuda:0`. This was fixed **without driver reinstall** by prepending the WSL host-provided CUDA driver directory:

   ```bash
   LD_LIBRARY_PATH="/usr/lib/wsl/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
   .venv-unitree/bin/python -c 'import warp as wp; wp.init(); print(wp.get_cuda_devices())'
   ```

   I observed `Warp 1.12.0`, CUDA Toolkit 12.9, Driver 13.4, and `cuda:0` = RTX 5090 (sm_120, 32 GiB). When running `csv_to_npz.py` using this prefix, CUDA kernels compiled and the motion conversion completed.

**Reproducible baseline setup for a NEW clone only** (do not run automatically in the old source checkout; record the Python lock state after smoke test):

```bash
cd '/home/dylan/projects/G1 Robot/unitree_rl_mjlab'
uv venv --python 3.11 .venv-unitree
uv pip install --python .venv-unitree/bin/python -e .
uv pip install --python .venv-unitree/bin/python \
  'mujoco==3.5.0' 'mujoco-warp==3.5.0' 'warp-lang==1.12.0' 'scipy>=1.15.0'
# Verify the exact torch wheel and CUDA behavior before training; do not assume resolver stability.
```

CUDA prefix works with the **same shell command** invocation; users connecting from the Mac via SSH → Windows `cmd.exe` → WSL should set it inside WSL, not the Windows command prompt.

### Verified conversion invocation

```bash
cd '/home/dylan/projects/G1 Robot/unitree_rl_mjlab'
LD_LIBRARY_PATH="/usr/lib/wsl/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
PYTHONPATH="$PWD" .venv-unitree/bin/python scripts/csv_to_npz.py \
  --robot g1_23dof \
  --input-file src/assets/motions/g1_23dof/SingleLadies_23dof_source120.csv \
  --output-name SingleLadies_23dof_50hz \
  --input-fps 120 --output-fps 50 --device cuda:0
```

## 7. Training: state and immediate fix

### Latest failed smoke training (confirmed; no iteration started)

Command:

```bash
cd '/home/dylan/projects/G1 Robot/unitree_rl_mjlab'
LD_LIBRARY_PATH="/usr/lib/wsl/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
PYTHONPATH="$PWD" .venv-unitree/bin/python scripts/train.py \
  Unitree-G1-23Dof-Tracking-No-State-Estimation \
  --motion-file src/assets/motions/g1_23dof/SingleLadies_23dof_50hz.npz \
  --env.scene.num-envs 512 \
  --agent.max-iterations 100 \
  --agent.save-interval 50 \
  --agent.run-name SingleLadies_23dof_smoke
```

Observed initialization:

```text
Nine reward terms: motion_global_root_pos (0.5), motion_global_root_ori (0.5),
  motion_body_pos (1.0), motion_body_ori (1.0), motion_body_lin_vel (1.0),
  motion_body_ang_vel (1.0), action_rate_l2 (-0.1), joint_limit (-10.0),
  self_collisions (-10.0)
Actor: 124 → 512 → 256 → 128 → 23 (ELU, Gaussian)
Critic: 256 → 512 → 256 → 128 → 1
```

Actual fatal exception when initializing W&B logger:

```text
pydantic_core._pydantic_core.ValidationError: Settings.start_method
Extra inputs are not permitted [type=extra_forbidden, input_value='thread']
```

RSL-RL 5.0.1's W&B adapter calls `wandb.Settings(start_method='thread')`; the newer installed W&B rejects it. **Simplest non-invasive fix**: select local TensorBoard logging via `--agent.logger tensorboard` (supported by the RSL-RL logger and MJLab config). **This command was proposed, not yet confirmed run successfully.**

```bash
cd '/home/dylan/projects/G1 Robot/unitree_rl_mjlab'
LD_LIBRARY_PATH="/usr/lib/wsl/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
PYTHONPATH="$PWD" .venv-unitree/bin/python scripts/train.py \
  Unitree-G1-23Dof-Tracking-No-State-Estimation \
  --motion-file src/assets/motions/g1_23dof/SingleLadies_23dof_50hz.npz \
  --env.scene.num-envs 512 \
  --agent.max-iterations 100 \
  --agent.save-interval 50 \
  --agent.logger tensorboard \
  --agent.run-name SingleLadies_23dof_smoke
```

After successful training, verify output, do not assume:

```bash
find logs/rsl_rl/g1_23dof_tracking -type f -name 'model_*.pt' -print | sort
find logs/rsl_rl/g1_23dof_tracking -type f -name 'events.out.tfevents*' -print
```

The task-specific PPO config defaults `max_iterations=30001`, `save_interval=500`, `num_steps_per_env=24`; experiment name `g1_23dof_tracking`. The 100-iteration run is only a smoke test, not sufficient evidence of stable motion.

## 8. Legacy custom physical deployment: important safety/compatibility debt

**Historical project locations:** Mac `scripts/run_g1_moves.py`, on-robot `/home/unitree/g1_dance/run_g1_moves.py`, passively logging `/home/unitree/g1_dance/g1_dance_logger.py`. Onboard `g1dance` conda Python previously imported `unitree_cpp` and ONNX Runtime; RoboJuDo was reportedly version 1.5.0 at Git `70144b3`. This legacy system pre-dated identification of 23 active G1 joints and is **not the current 23-DOF deployment pipeline**.

**Historical physical experiments** included a 5-second `J_Dance21_Blunt` custom policy run that moved the robot, then returned to start and entered damping. Reported safety-stop excursions exceeded 1 rad in some attempts, and subsequent filtered commanded-joint-target to measured-joint errors clustered near ~0.25 rad in another run. **Do not confuse these with reference motion tracking errors**. A full-session older logger reported an XY envelope ~0.782 m across ~61.68 s including initialization/return/damping, whereas one controlled first-5-second MJLab comparison was ~0.053 m XY envelope. Those different durations/measurement sources **cannot be compared as if equivalent**.

**Most critical unresolved discrepancy:** one-state comparison of an older 29-DOF `.pt` actor and its ONNX export found ONNX output closer to **raw actor action** than to the MJLab **scaled and default-offset joint-position target**. Reported difference ONNX vs raw PT max ~0.0526 rad-equivalent action units; vs MJLab processed joint target max ~1.5863 rad; no multi-step parity/normalizer/control interface verification is complete. Other likely mismatches include pelvis vs torso anchor, IMU linear vs angular velocity ordering, treating accelerometer output as velocity, absolute vs relative joint angles, last-action history, and model/encoder bias assumptions.

The older standalone MuJoCo policy playback numerically diverged in some configurations. Do not use it as evidence of real-world stability and do **not** blindly add action scaling into the physical controller without reviewing the export graph and exact trained action manager. Damping after custom experiments is not the same as secure standing. An actuator-safe emergency stop and manufacturer recovery procedure must be verified for this exact G1 firmware.

For more detail, preserve the original historical document privately: `G1_ROBOT_HANDOFF_2026-10-09(1).md`; do not simply publish it because it contains machine/network context and historical assumptions superseded above.

## 9. Motion catalogue and training backlog

The attached `docs/MOTION_CATALOG.md` distinguishes:

- **G1 Moves**: 28 existing 29-DOF dance references; one (`SingleLadies`) successfully converted to 23-DOF.
- **Public third-party 23-DOF motions**: 8 LAFAN1 dance files, 13 DanceDB dance/expressive files, 1 Charleston clip plus related movement assets; provenance and source-level licenses must be verified before use/distribution.
- **Other public 29-DOF examples**: `dance_102`, `gangnam_style`, CMU-based demo; convert and verify.
- **Factory installed G1 routines**: 10 named dance/welcome motions plus many gestures; physically invoked by manufacturer's FSM, not currently accessible as direct training references.

**Batch execution gates (do not skip):** source/license inspection → schema and joint-order validation → 23-DOF retarget and FK rebuild → QA (finiteness, limits, acceleration, contact and collision plausibility) → smoke training → full per-dance training → numerical evaluation → identical controller/obs ONNX sim-to-sim validation → approval and controlled physical experiments. See `docs/ROADMAP.md` and `docs/SAFETY_AND_DATA.md`.

## 10. Public GitHub architecture plan

**Do not initialize Git inside `/home/dylan/projects/G1 Robot` or inside the existing `unitree_rl_mjlab` upstream clone as the first step.** Those directories already contain code, logs, local changes, assets, virtual environments, and potentially huge model files. Start with a **separate repository root** alongside them, then add only reviewed scripts and metadata.

Proposed workstation repo path:

```text
/home/dylan/projects/G1 Robot/g1-dance-sim2real/
├── README.md
├── HANDOFF.md
├── .gitignore
├── .gitattributes
├── docs/
│   ├── MOTION_CATALOG.md
│   ├── ROADMAP.md
│   ├── EXPERIMENTS.md
│   └── SAFETY_AND_DATA.md
├── manifests/
│   ├── README.md
│   └── motion_manifest.csv          # template, not actual source binaries
└── tools/
    └── README.md                    # future conversion/evaluation tools
```

Keep `mjlab-upstream`, `unitree_rl_mjlab`, `g1-moves`, `g1-assets`, and the on-robot deployment sources as **upstream/external dependencies** at first; pin versions/commits later. Do not vendor those repositories or copy trained policy files without explicit attribution and permission. The first commit should be **documentation-only**, then add reproducible scripts incrementally after auditing each script.

**Visibility:** recommend **private** initially given university hardware/project context and unresolved dataset-redistribution rights. Decide with the relevant project stakeholders before opening it publicly. No license was assigned in this starter; pick one only after ownership and third-party provenance review.

**Typical first-push commands** (run **from the NEW directory**, after reviewing the files; `gh` must be installed and authenticated):

```bash
cd '/home/dylan/projects/G1 Robot/g1-dance-sim2real'
git init -b main
git status --short
git add README.md HANDOFF.md docs/ manifests/ tools/ .gitignore .gitattributes
git diff --cached --stat
git commit -m 'docs: initialize G1 dance sim-to-real research handoff'
# Create the remote with GitHub CLI only if authorized:
gh repo create g1-dance-sim2real --private --source=. --remote=origin --push
```

Before any `gh` action, confirm GitHub account, ownership/org, repo name, visibility, and rights to publish university-related work. No actual remote repository has been created by this handoff.

## 11. Immediate next actions for a new session

1. **Review and preserve** today's original Unitree source and converted Single Ladies NPZ; record current `git status --short`, source Git SHAs, and file SHA-256 checksums. Do not clean/reset existing trees or delete working models.
2. **Repeat smoke training with TensorBoard** via the exact command in §7. Confirm first actual iteration, completed 100 iterations, `model_*.pt` and event logs, and record concrete reward and early-termination metrics.
3. **Inspect first trained policy in Unitree's official `scripts/play.py`**; compute metrics rather than relying on animation alone. If the robot falls or drifts, diagnose reference contact/start pose and reward terms before longer training.
4. **Build source manifest & read-only dataset audit** (file hash/format/license/DOF/FPS/frame count), then automate 29→23 conversion and FK reconstruction with explicit joint names and root frame verification.
5. **Train many motions sequentially** with per-run status, command snapshots, git SHA, seed, resource utilization, checkpoints, metrics, and failure isolation; tune per dance instead of declaring success on process return code alone.
6. **Integrate verified sim-to-sim ONNX controller** with exact 124-dimensional actor observation order, 23 action targets with joint-specific transforms/offsets, policy output semantics, 50-Hz stepping and failure handling.
7. **Perform only vetted physical trials** supervised, secured, with stop and recovery procedure; continue passive `/lowstate` and `/secondary_imu` captures for comparable performance evidence.

### Helpful read-only commands

```bash
ROOT="$HOME/projects/G1 Robot"
find "$ROOT/g1-moves/dance" -path '*/training/*.npz' -type f | sort
find "$ROOT/mjlab-upstream/logs/rsl_rl/g1_tracking" -name 'model_*.pt' -type f | sort | tail -30
find "$ROOT/unitree_rl_mjlab/logs/rsl_rl/g1_23dof_tracking" -name 'model_*.pt' -type f | sort
cd "$ROOT/unitree_rl_mjlab" && git status --short && git rev-parse HEAD
cd "$ROOT/mjlab-upstream" && git status --short && git rev-parse HEAD
```

## 12. External project and documentation references

- Official Unitree MJLab project: <https://github.com/unitreerobotics/unitree_rl_mjlab>; relevant `scripts/csv_to_npz.py`, `scripts/train.py`, `scripts/play.py`, `src/tasks/tracking/config/g1_23dof/`.
- MJLab base: <https://github.com/mujocolab/mjlab>; Unitree-specific pinned dependency `mjlab==1.2.0`.
- G1 Moves dance source: <https://github.com/experientialtech/g1-moves> and <https://huggingface.co/datasets/exptech/g1-moves/tree/main/dance>.
- G1 23-DOF training template with motion references: <https://github.com/awsdkk/Unitree_g1_23dof_Training_Template>.
- Public G1 dance pipeline examples: <https://github.com/guoshuhao066-code/g1-dance-pipeline>.
- Official Unitree SDK2 G1 locomotion interfaces: <https://github.com/unitreerobotics/unitree_sdk2/blob/main/include/unitree/robot/g1/loco/g1_loco_client.hpp>.
- Unitree ROS2 examples: <https://github.com/unitreerobotics/unitree_ros2>.
- RSL-RL source: <https://github.com/leggedrobotics/rsl_rl>; v5.0.1 TensorBoard logger and W&B legacy setting are relevant.

---

### Compact carry-forward for another assistant/developer

I am developing a **real-robot** dance sim-to-real pipeline for a Unitree G1 EDU with **23 observed active body joints** (`mode_machine=4`). A Windows RTX 5090/Ubuntu WSL2 machine has 29-DOF G1 Moves dance references and 28 previously trained 29-DOF policies, but these **are not safe drop-in physical policies**. Real robot factory dances worked and several ROS2 bags exist at `/home/unitree/g1_calibration/`, including Welcome and Popping 602. In the separate `/home/dylan/projects/G1 Robot/unitree_rl_mjlab` working tree, an isolated `.venv-unitree` with MJLab 1.2.0, MuJoCo 3.5.0, MuJoCo Warp 3.5.0 and Warp 1.12.0 works on RTX 5090 **if** `LD_LIBRARY_PATH` prepends `/usr/lib/wsl/lib`. `J_ShortDance13_SingleLadies` now has a `(700,23)` 50-Hz NPZ and passed all-finite / XML joint-position limit checks (0 violations; max abs velocity 9.317739 rad/s), but contact feasibility is untested. A 512-env/100-iteration `Unitree-G1-23Dof-Tracking-No-State-Estimation` run successfully initialized a 124-input/23-output actor then crashed **before iteration 1** due to W&B's rejected `Settings(start_method='thread')`; **next action** is retry with `--agent.logger tensorboard`, verify checkpoints, and evaluate in simulation. Public motion catalogue covers 28 G1 Moves references plus third-party 23-DOF motion datasets and factory firmware routines; do not mix licenses or claim third-party downloadable assets are validated. The first GitHub commit should be these documentation files in a **new separate repository**, preferably private pending permission, with all raw bags, original assets, datasets, checkpoints, ONNX files and private secrets excluded. Unresolved legacy physical 29-DOF script mismatches (observation order/normalization, processed action scale/offset, torso/pelvis anchor) remain a hard blocker on custom real-robot deployment.
