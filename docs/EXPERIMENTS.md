# Experiments and evidence ledger

I consolidate my November training, voice, simulation and harness-supported hardware observations, along with my December 13 checks, in the [tested-status report](TESTED_STATUS.md). I preserve my earlier experiment history below.

I distinguish *my observations*, *calculated/derived data* and *proposed commands*. I do not treat this log as proof of physical validation for custom 23-DOF policies.

| Date | ID | Type | Result / evidence | Status |
|---|---|---|---|---|
| 2026-10-07–10 | `g1_moves_29dof_batch` | MJLab RL | 28/28 dances reported saved; example 1,000-iteration checkpoints; quality mixed/unevaluated | Checkpoints reported; not deployment cleared |
| 2026-10-08/09 | `legacy_blunt_physical` | G1 custom experimental | 5 s physical motion; returned to damping; notable tracking discrepancies; historical raw-action/output mismatch | Historical, unsafe to reuse unchanged |
| 2026-10-13 | `baseline_20261013_045303` | G1 ROS bag | 59.279 s; 243.6 MiB; `/lowstate` 61,641; `/secondary_imu` 60,971 | Recorded |
| 2026-10-13 | `factory_dance_20261013_050357` | G1 ROS bag | 46.934 s; 192.6 MiB; reportedly stationary despite name | Recorded |
| 2026-10-13 | `physical_dance_20261013_050615` | G1 factory Welcome | 51.380 s, 208.8 MiB, 52,834 lowstate and 52,248 secondary IMU | Factory motion observed working |
| 2026-10-13 | `popping_602_20261013_051816` | G1 factory Popping | 48.985 s, 200.0 MiB, 50,606 lowstate and 50,135 secondary IMU | Recorded; active dance ~18.3 s |
| 2026-10-13 | `g1_firmware_catalogue` | ROS high-level read request | `7100` with `fsm_id=550,api_id=1`, response `status=0` | Catalog retrieved |
| 2026-10-19 | `single_ladies_csv` | Retarget 29→23 | `(1681,30)` CSV, 120 Hz, 627 KB | Produced |
| 2026-10-19 | `single_ladies_npz` | Official Unitree FK 50 Hz | `(700,23)` joints and `(700,24,*)` bodies; all finite | Produced |
| 2026-10-19 | `single_ladies_joint_limits` | Static model QA | 0/23 joint position violations; peak 9.317739 rad/s; root height 0.774939–0.816121 m | Passed *static* QA |
| 2026-10-19 | `single_ladies_smoke_wandb` | 512-env PPO smoke | 124-D actor, 23 output actions; stopped at `wandb.Settings(start_method='thread')` before first training step | FAILED: logger |
| Pending | `single_ladies_smoke_tensorboard` | 512-env PPO smoke | Proposed 100 iterations, save interval 50, `--agent.logger tensorboard` | NOT YET RUN/CONFIRMED |

## Technology demo milestone — reported December 13, 2026

I have delivered multiple technology demos that went extremely well. I am recording my overall experience here and keeping per-policy performance measurements in my test records. I have included my [sharing PowerPoint](../presentation/G1_Technology_Demo_Dance_Share.pptx) in the repository.

My next phase is developing dances and building a larger gantry-style harness. I want more freedom of movement while catching falls to reduce damage to my robot. I describe my plans in the [project update](PROJECT_UPDATE_2026-12-13.md) and [roadmap](ROADMAP.md). I have not built or validated the proposed harness yet.

## Simulation tests verified on 2026-10-20

Salsa short (15 s, 750 samples) and full (35.8333 s, 1791 samples) runs completed
without robot access, but reached approximately 179.5 degree roll. Software
execution passed; stability did not. [Input hashes and results](SIMULATION_2026-10-20.md).

## New experiment record template

```yaml
run_id: "YYYYMMDD-HHMMSS_motion_name_task"
created_utc: null
operator: null
hardware: "RTX 5090 / WSL2 Ubuntu 24.04"
repo_commits:
  project: null
  unitree_rl_mjlab: null
  mjlab: null
source:
  uri_or_local_path: null
  attribution: null
  license_verified: false
  sha256: null
motion:
  source_dof: null
  target_dof: 23
  source_hz: null
  training_hz: 50
  frames: null
  validation:
    all_finite: null
    joint_limit_violations: null
    contact_checked: false
training:
  exact_command: null
  environment_count: null
  iterations_requested: null
  iterations_completed: null
  logger: tensorboard
  random_seed: null
  exit_code: null
  checkpoint_path: null
simulation_evaluation:
  completion_rate: null
  fall_rate: null
  mean_joint_rmse_rad: null
  foot_slip_metric: null
  self_collision_metric: null
  notes: null
hardware_deployment:
  permitted: false
  approval_record: null
  safe_stop_verified: false
  trial_id: null
notes: null
```

I only label a run `training complete` after inspecting its policy and quality metrics, rather than relying on its exit code alone.
