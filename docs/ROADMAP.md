# Research roadmap and acceptance gates

**Current primary blocker:** 100-iteration Single Ladies training exits **before first iteration** due to incompatible W&B/Pydantic settings. Retry with `--agent.logger tensorboard` using the pinned environment and WSL CUDA driver library path in `../HANDOFF.md`.

## Phase 0 — Repository and environment provenance

- [x] Create a **new** private GitHub repository separate from existing upstream clones: `Dweaver425/Unitree-G1-Robot`.
- [ ] Review and document institute/robot ownership and permitted publication level.
- [ ] Capture upstream repository URLs, exact Git SHAs, dirty working tree state, Python versions, package freeze, GPU/driver version (without secrets).
- [ ] Confirm no raw binaries/secrets are accidentally tracked; add code, source manifests, fixtures after explicit review.

**Gate:** reviewed source/documentation repository with traceable external dependencies and excluded raw assets.

## Phase 1 — Single Ladies smoke training

- [x] Choose 120 Hz FK NPZ source, inspect 29 joint names.
- [x] Create 23-DOF CSV with correct named axes and WXYZ→XYZW root quaternion.
- [x] Convert to 50-Hz Unitree NPZ via official `csv_to_npz.py`.
- [x] Check finite values, quaternion norms, joint position limits, root-height envelope.
- [ ] Run `100` iterations on `512` envs with `--agent.logger tensorboard`.
- [ ] Verify `model_*.pt`, TensorBoard events, CLI and parameters, final exit code and iteration counts.
- [ ] Inspect training for fall rate, episode length, metrics trends, no NaN or unintended resets.

**Gate:** reproducible training, logs and usable evaluation checkpoint; no physical actuation.

## Phase 2 — Reference physical feasibility

- [ ] Confirm correct root/body frames and height, joint order and foot locations.
- [ ] Analyze joint acceleration/jerk and requested velocities against calibrated robot/controller constraints.
- [ ] Check self collisions, ground penetration, foot contacts, slip and CoM support in 23-DOF simulation.
- [ ] Verify smooth initial pose/entry/exit and stable stationary transitions.

**Gate:** documented feasible reference and training assumptions; **not a physical-safety certificate**.

## Phase 3 — Full policy training/evaluation

- [ ] Select iteration budget based on actual convergence, not a fixed 100/1,000 iterations.
- [ ] Reproducible random seeds, settings, loss/reward curves, training steps per second and checkpoint provenance.
- [ ] Holdout evaluation: full-motion completion, reference-to-actual position/orientation error, joint tracking RMSE, falls, foot slip, self collisions, relative state drift, perturbation robustness; compare multiple seeds.
- [ ] Save configs/plots and simulator video; do not select a policy only by reward score.

**Gate:** explicit quantitative simulation acceptance thresholds agreed before evaluating physical hardware.

## Phase 4 — Multi-dance catalogue and batch processing

- [ ] Inventory existing 28 G1 Moves sources, third-party 23-DOF NPZs and dataset license records.
- [ ] Write read-only source auditors with SHA-256, FPS, frame/DOF schema, model version and provenance.
- [ ] Automate 29→23 conversion **by confirmed joint name mapping**, FK rebuild and QA; stop per-asset on failure.
- [ ] Isolated sequential/queued training on RTX 5090, resumable status manifest, independent logs and model artefacts.
- [ ] Mark attempts as `source_verified`, `retargeted`, `qa_pass`, `train_pass`, `eval_pass`, `sim2sim_pass`, `physical_reviewed`, `physical_tested` rather than a single `success` flag.

## Phase 5 — Deployment parity / sim-to-sim

- [ ] Inspect actual actor ONNX input/output signature, step index/time input, normalizer, ordered 124-D observation fields.
- [ ] Match the exact 23 joint IDs, action scaling/offset and bias applied during training; do not mistake raw actions for position targets.
- [ ] Validate policy checkpoint vs exported ONNX on identical observations **across a trajectory**.
- [ ] Integrate manufacturer's 23-DOF deployment controller into `unitree_mujoco` and confirm 50-Hz timing.
- [ ] Stress test disconnections, saturated actions, sensor/latency anomalies and safe controller exit/standing recovery.

**Gate:** reproducible sim-to-sim trial and documented abort procedures.

## Phase 6 — Real G1 evaluation (approval required)

- [ ] Document individual permission from robot owner/operator, manufacturer-approved mode transitions, physical support, exclusion zone, spotter and emergency stop.
- [ ] Start with approved least-complex policies after controlled simulator tests; telemetry collection passive and time-aligned.
- [ ] Compare against actual synchronized reference commands, not raw ROM factory dance telemetry alone.
- [ ] Keep trial-level stop triggers, observations, logs, photos/videos and failure reports in access-controlled storage.

**Gate:** measured real-world performance with incident-free, documented oversight — not an unattended autonomous routine.
