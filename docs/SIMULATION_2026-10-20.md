# Salsa simulation tests ? 2026-10-20

I preserve this document as a historical record. I use my [December 13 workspace map](WORKSPACE_MAP.md) and [tested status](TESTED_STATUS.md) for the current environment and later results.

Executed locally in WSL using the external 29-DOF simulator. No robot connection
or physical motion command was made. These tests verify execution and expose
instability; they do not demonstrate policy parity or successful dance tracking.

| Test | Requested duration | Samples | Max absolute roll | Max absolute pitch |
|---|---:|---:|---:|---:|
| Salsa short | 15 s | 750 | 179.5 deg | 89.3 deg |
| Salsa full reference | 35.8333 s | 1791 | 179.5 deg | 89.4 deg |

The full run's simulated XY envelope was 2.850 m. Large tilt indicates severe
instability in this simulator/controller configuration. Do not infer the cause
from these metrics alone. Review model, initial pose, observation ordering,
action transforms, reference pairing and integration settings before training
or tuning. The 23-DOF physical target is a separate compatibility problem.

The comparator selftest on the short log recovered 0.0200 rad mean joint RMSE
for injected 0.02 rad noise with 0.5 s synthetic IDLE pre-roll. Synthetic data
is not physical telemetry. All 12 offline Linux regression tests passed.

## Environment and provenance

Python 3.12 WSL environment: MuJoCo 3.16.0, ONNX Runtime 1.31.0,
NumPy 2.5.4, SciPy 1.18.1. Separate from the 23-DOF training environment.
The source motion reports 60 FPS. Existing Windows Salsa ONNX copied unchanged
into the WSL policy directory for these tests.

SHA-256 of actual WSL inputs:

| Input | SHA-256 |
|---|---|
| `g1-moves/sim_compare_logger.py` | `d5c8a900c72309879ee54b66d551ad5ab7bfdcc57838418077d562dfd0f6f000` |
| Salsa ONNX | `603466bb4bab7bf23e6181ac44bbcbd8252eacd16147660dff2af9cd76f32688` |
| Salsa training NPZ | `eded3c289a0d6287ec520b0617b63da295a9fbc3273fc338c8ac2e409535b7d3` |
| `g1-assets/g1/g1_29dof_rev_1_0.xml` | `3d06ea42dc1fe4913481de24315c5d50539fbecb5833f284d40234c5c8654465` |

Raw CSV/log outputs remain in ignored `logs/sim2real/J_Dance2_Salsa/`.
The XML hash does not cover the separate mesh files. Asset licenses have not
been revalidated or changed by this review.
