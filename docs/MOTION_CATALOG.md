# Unitree G1 EDU 23-DOF: public dance / motion catalogue

I preserve this document as a historical record. I use my [December 13 workspace map](WORKSPACE_MAP.md) and [tested status](TESTED_STATUS.md) for the current environment and later results.

Updated: 2026-10-19. This is a curated, verified snapshot of public collections, **not a claim to enumerate every G1 dance on the internet**.

**Target robot:** G1 EDU with `mode_machine=4`, 23 active body joints. Training target: official `Unitree-G1-23Dof-Tracking-No-State-Estimation`, 50 Hz. Treat every external motion/policy as unverified for physical execution until separately validated.

## Current local status

- `J_ShortDance13_SingleLadies`: 23-DOF 50-Hz NPZ produced, shape `joint_pos=(700,23)`, 0 joint-limit violations, all arrays finite, peak joint speed ~9.32 rad/s. Smoke training initializes 124-observation/23-action actor but stopped at legacy W&B logger initialization. Retry with `--agent.logger tensorboard`.
- Original `g1-moves` collection: 28 dance references previously downloaded and trained on 29-DOF model; verify presence of each motion in local `~/projects/G1 Robot/g1-moves/dance`.
- Other public references below: not verified as downloaded locally or safe on the physical G1.

## A — G1 Moves: 28 dance references (29 DOF; conversion necessary)

Source: https://huggingface.co/datasets/exptech/g1-moves/tree/main/dance ; code: https://github.com/experientialtech/g1-moves . Dataset lists CC BY 4.0; double-check asset rights and attribution before redistribution.

| # | Motion | Local source | 23-DOF status |
|---:|---|---|---|
| 1 | `B_DadDance` | `g1-moves/dance/B_DadDance` | Pending 23-DOF conversion and validation |
| 2 | `B_LongDance` | `g1-moves/dance/B_LongDance` | Pending 23-DOF conversion and validation |
| 3 | `B_SpiralDance` | `g1-moves/dance/B_SpiralDance` | Pending 23-DOF conversion and validation |
| 4 | `B_StretchDance` | `g1-moves/dance/B_StretchDance` | Pending 23-DOF conversion and validation |
| 5 | `B_WiggleDance` | `g1-moves/dance/B_WiggleDance` | Pending 23-DOF conversion and validation |
| 6 | `J_Dance0_StepTouch` | `g1-moves/dance/J_Dance0_StepTouch` | Pending 23-DOF conversion and validation |
| 7 | `J_Dance1_Modern` | `g1-moves/dance/J_Dance1_Modern` | Pending 23-DOF conversion and validation |
| 8 | `J_Dance2_Salsa` | `g1-moves/dance/J_Dance2_Salsa` | Pending 23-DOF conversion and validation |
| 9 | `J_Dance3_Woah` | `g1-moves/dance/J_Dance3_Woah` | Pending 23-DOF conversion and validation |
| 10 | `J_Dance4_Broadway` | `g1-moves/dance/J_Dance4_Broadway` | Pending 23-DOF conversion and validation |
| 11 | `J_Dance5_Hype` | `g1-moves/dance/J_Dance5_Hype` | Pending 23-DOF conversion and validation |
| 12 | `J_Dance6_Sassy` | `g1-moves/dance/J_Dance6_Sassy` | Pending 23-DOF conversion and validation |
| 13 | `J_Dance7_Party` | `g1-moves/dance/J_Dance7_Party` | Pending 23-DOF conversion and validation |
| 14 | `J_Dance8_WestCoast` | `g1-moves/dance/J_Dance8_WestCoast` | Pending 23-DOF conversion and validation |
| 15 | `J_Dance9_PeaceMaker` | `g1-moves/dance/J_Dance9_PeaceMaker` | Pending 23-DOF conversion and validation |
| 16 | `J_Dance11_Gnarly` | `g1-moves/dance/J_Dance11_Gnarly` | Pending 23-DOF conversion and validation |
| 17 | `J_Dance12_LushLife` | `g1-moves/dance/J_Dance12_LushLife` | Pending 23-DOF conversion and validation |
| 18 | `J_Dance17_Shuffle` | `g1-moves/dance/J_Dance17_Shuffle` | Pending 23-DOF conversion and validation |
| 19 | `J_Dance18_TikTok` | `g1-moves/dance/J_Dance18_TikTok` | Pending 23-DOF conversion and validation |
| 20 | `J_Dance19_LetsGO` | `g1-moves/dance/J_Dance19_LetsGO` | Pending 23-DOF conversion and validation |
| 21 | `J_Dance20_DWG` | `g1-moves/dance/J_Dance20_DWG` | Pending 23-DOF conversion and validation |
| 22 | `J_Dance21_Blunt` | `g1-moves/dance/J_Dance21_Blunt` | Pending 23-DOF conversion and validation |
| 23 | `J_Dance22_Thrilling` | `g1-moves/dance/J_Dance22_Thrilling` | Pending 23-DOF conversion and validation |
| 24 | `J_Dance23_MidnightSun` | `g1-moves/dance/J_Dance23_MidnightSun` | Pending 23-DOF conversion and validation |
| 25 | `J_ShortDance13_SingleLadies` | `g1-moves/dance/J_ShortDance13_SingleLadies` | Converted NPZ verified; training smoke test pending logging fix |
| 26 | `J_ShortDance14_Disco` | `g1-moves/dance/J_ShortDance14_Disco` | Pending 23-DOF conversion and validation |
| 27 | `J_ShortDance15_Nineties` | `g1-moves/dance/J_ShortDance15_Nineties` | Pending 23-DOF conversion and validation |
| 28 | `J_ShortDance16_JazzWalk` | `g1-moves/dance/J_ShortDance16_JazzWalk` | Pending 23-DOF conversion and validation |

## B — LAFAN1 G1 retargeting: 8 dance references (23 DOF assets)

Source: https://github.com/awsdkk/Unitree_g1_23dof_Training_Template/tree/main/datasets/npz/lafan1_retargeted . Files observed in public repo. Check original LAFAN1 license separately before reuse or redistribution; this third-party repo license alone does not establish rights to upstream mocap.

| # | Motion asset | Validation status |
|---:|---|---|
| 1 | `dance1_subject1.npz` | Source accessible; schema, limits, contacts, license not yet validated |
| 2 | `dance1_subject2.npz` | Source accessible; schema, limits, contacts, license not yet validated |
| 3 | `dance1_subject3.npz` | Source accessible; schema, limits, contacts, license not yet validated |
| 4 | `dance2_subject1.npz` | Source accessible; schema, limits, contacts, license not yet validated |
| 5 | `dance2_subject2.npz` | Source accessible; schema, limits, contacts, license not yet validated |
| 6 | `dance2_subject3.npz` | Source accessible; schema, limits, contacts, license not yet validated |
| 7 | `dance2_subject4.npz` | Source accessible; schema, limits, contacts, license not yet validated |
| 8 | `dance2_subject5.npz` | Source accessible; schema, limits, contacts, license not yet validated |

## C — G1 23-DOF DanceDB retargeted: 13 dance / expressive-motion references

Source: https://github.com/awsdkk/Unitree_g1_23dof_Training_Template/tree/main/datasets/npz/dance_db_retargeted . Some motions are expressive gestures, not dance routines. Verify individual asset licensing.

| # | Motion asset | Classification |
|---:|---|---|
| 1 | `ANDREAS_Hasaposerviko.npz` | Dance / performance |
| 2 | `ANDREAS_Sta_tria_Syrtos.npz` | Dance / performance |
| 3 | `ANDREAS_Tatsia.npz` | Dance / performance |
| 4 | `ANDREAS_Tsamiko.npz` | Dance / performance |
| 5 | `ANDREAS_Zeibekiko.npz` | Dance / performance |
| 6 | `Andria_Afraid_v1_C3D.npz` | Expressive motion |
| 7 | `Andria_Angry_v1_C3D.npz` | Expressive motion |
| 8 | `Andria_Excited_v1_C3D.npz` | Expressive motion |
| 9 | `Andria_Happy_v1_C3D.npz` | Expressive motion |
| 10 | `Andria_Relaxed_v1_C3D.npz` | Expressive motion |
| 11 | `Andria_Sad_v1_C3D.npz` | Expressive motion |
| 12 | `AnnaCortesi_RandB_C3D.npz` | Dance / performance |
| 13 | `Capoeira_Theodoros_v2_C3D.npz` | Dance / performance |

## D — Other public retargeted motions / demonstrations

| Motion | Source | Configuration and notes |
|---|---|---|
| `Charleston_dance.npz` | [G1 23DOF template](https://github.com/awsdkk/Unitree_g1_23dof_Training_Template/tree/main/datasets/npz/kungfu_retargeted) | 23-DOF NPZ, requires validation |
| `dance_102` | [G1 dance pipeline](https://github.com/guoshuhao066-code/g1-dance-pipeline) | 29-DOF pretrained reference/policy; incompatible with 23-DOF deployment as-is |
| `gangnam_style` | [G1 dance pipeline](https://github.com/guoshuhao066-code/g1-dance-pipeline) | 29-DOF pretrained reference/policy; incompatible as-is |
| `CMU_05_02` | [G1 dance pipeline](https://github.com/guoshuhao066-code/g1-dance-pipeline) | 29-DOF retargeted demonstration; check CMU source license |

## E — G1 firmware motions observed on *this robot* (no publicly confirmed trainable trajectory)

The firmware catalogue was queried successfully via `/api/sport/request`. These IDs are manufacturer-controlled routines and are useful for recording real `/lowstate` and IMU telemetry, but **the reference commanded trajectories are not in the ROS bag**. Do not attempt training via imitation from these sensor streams without proper time alignment and contact/pose reconstruction.

| Motion code | Name | Duration (s) |
|---|---|---:|
| `550502` | Popping1 | 38.62 |
| `550503` | Popping8 | 25.82 |
| `550504` | Popping9 | 30.02 |
| `550506` | New Ballet | 32.02 |
| `550574` | Yingbin (Welcome) | 42.24 |
| `550601` | Take074 | 27.82 |
| `550602` | Popping1 alternate | 18.30 |
| `550603` | Take100 | 21.02 |
| `550604` | Mechanical dance | 17.92 |
| `550605` | Mountain dance | 31.22 |

## Readiness criteria for batch training

1. **Inventory:** confirm source NPZ/CSV exists, FPS, duration, original 29/23 joint definition, license, and file hash.
2. **Retarget:** convert 29 DOF -> 23 DOF using verified joint names, not raw slicing; regenerate FK on the 23-DOF model at 50 Hz.
3. **Motion QA:** arrays finite, quaternion normalized, zero joint-limit violations, plausible root trajectory, velocity/acceleration thresholds, self-collision/contact plausibility, and start/end pose.
4. **Smoke train:** `--agent.logger tensorboard --agent.max-iterations 100 --env.scene.num-envs 512` and verify iterations/checkpoints.
5. **Train:** batched isolated runs per motion with manifests and quality metrics; evaluate tracking, falls, contacts, perturbation robustness, and confidence intervals on held-out random seeds.
6. **Sim2Sim:** deploy exact exported 23-action policy into the G1 23-DOF controller in `unitree_mujoco`; verify observation order/normalization, action scale, joint map, time-step, failure handling, and no control conflicts.
7. **Hardware only after explicit safety review:** secured supervised test under Unitree procedure and appropriate stop/abort path, with telemetry capture; initial factory success is not proof custom policy is safe.

## Why not “train everything” immediately?

Files in all groups have mixed sources, licenses, and joint models; bulk training without validation would waste GPU time and generate physically unsuitable policies. The first clean Single Ladies run serves as a reusable template for the rest.
