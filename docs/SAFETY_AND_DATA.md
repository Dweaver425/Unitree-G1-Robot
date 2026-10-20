# Safety, data stewardship, and publication rules

## Hardware safety

- This starter includes an **opt-in SSH workflow that invokes an external physical robot controller** via `--robot`. It requires supervised approval and typed confirmations; the presence of this workflow does not establish deployment readiness. A built-in Unitree factory dance that works is not evidence an independently trained ONNX policy is safe.
- Unitree G1 EDU here showed 23 moving body-joint channels despite historical 29-slot custom controllers. Custom policies trained for 29 joints must **not** be passed directly to a 23-active-joint controller.
- Prior custom deployment may have mismatched raw action units, action scaling/default offsets, torso vs pelvis anchor, encoder bias, actor observation ordering and state estimator data. All must be inspected **for the exact exported policy version**.
- For each proposed hardware trial: document permission, risk review, manufacturer-compatible control mode, physical support/spotter, no bystanders, manufacturer stop procedure, reliable communications, transition to/from standing and failure rollback; record results and abort on anomaly.
- Do not interpret Ctrl+C on an SSH tool as guaranteed emergency-stop of already-started high-level firmware motion.
- No unattended batch physical tests. Train **in simulation** by default.

## Repository publication/privacy

- Default to **private repository** pending ownership/organizational and licensing review.
- Do not commit `*.db3` (ROS recordings), `*.pt`, `*.onnx`, `*.npz`, `*.pkl`, raw 3D assets, logs, private network details, credentials, audio/video of people, or robot calibration and venue identifiers without appropriate permission.
- Prefer manifests containing source URLs, cryptographic hashes, formats, provenance, review status, and safe aggregated performance metrics.
- Third-party template/repository Apache-2.0 license does not supersede upstream motion-source or asset licensing. Cite source and check redistributability before adding a dataset or retrained model weights.
- Do not add a project `LICENSE` until intellectual property rights, collaborator ownership, and university procedures are clear. That includes code copied from the existing standalone experimental scripts.

## Experimental integrity

- Label observed, simulated, calculated and assumed quantities; include source path and timestamps.
- Robot low-level joint telemetry and factory controller command references are different datasets. Cannot compute desired-vs-actual tracking error from the former alone.
- Compare aligned equal-length windows in consistent units and reference frames; exclude standing/transitions/damping when reporting dance-only metrics.
- Report failures and near-misses as faithfully as successful experiments.
