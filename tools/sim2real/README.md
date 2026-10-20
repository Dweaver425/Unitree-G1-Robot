# sim2real test suite

Per-dance **sim → robot → compare** workflow.

**Experimental tooling, not physical deployment clearance.** The table below records historical file availability and controller whitelist membership, not validated hardware readiness. The latest handoff reports that B_DadDance falls in simulation. Review the [current findings](../../docs/REVIEW_2026-10-20.md) before using this workflow.

1. **Sim** — `g1-moves/sim_compare_logger.py` runs the dance's ONNX policy
   in MuJoCo against the reference motion and writes `sim.csv` in the exact
   218-column schema of the robot logger (`scripts/g1_dance_logger.py`).
   The sim applies the same action clamps as the robot
   (`run_g1_moves.py`: 0.04 rad/step rate limit, ±0.25 rad tracking window,
   hardware joint limits), so `cmd` means the same thing on both sides.
2. **Robot** (opt-in, `--robot`) — starts `g1_dance_logger.py` on the robot
   over ssh, runs `run_g1_moves.py --dance <D> --arm --seconds <N>`, pulls
   the resulting CSV back. Never unattended: typed `ROBOT` confirm here,
   typed `ARM` at the robot, auto-abort on >35° tilt / >1.0 rad error.
3. **Compare** — `compare_sim_robot.py` filters robot rows to `DANCING`,
   rebases to t=0, resamples both sides onto a common 50 Hz grid, and writes
   `report.md` / `report.json` / `report.npz`: per-joint q RMSE/MAE/max,
   signed cmd offset, cmd RMSE, tau RMSE, base-motion stats, and a verdict.

## Quickstart (sim only)

```bash
cd "$HOME/projects/G1 Robot/g1-dance-sim2real/tools/sim2real"
./test_B_DadDance.sh                 # full motion duration
./test_J_Dance21_Blunt.sh --seconds 5
```

Outputs land under
`g1-dance-sim2real/logs/sim2real/<Dance>/<timestamp>/` (gitignored):

```
<ts>/
├── sim.csv  sim.log          # sim run, 218-col schema
├── robot.csv                 # robot run (only with --robot / --robot-csv)
├── compare.log
├── report.md                 # human report + retrain guidance
├── report.json
└── report.npz                # resampled series (grid, sim_q, robot_q, ...)
```

## Robot run

```bash
./test_J_Dance2_Salsa.sh --robot --ssh g1
```

Shows the safety checklist, waits for you to type `ROBOT` (anything else
keeps the sim data and exits 0). Then: ssh preflight → start logger →
`run_g1_moves.py --dance <D> --arm --seconds <N>` → stop logger → scp the
CSV back → compare.

To compare an already-collected robot CSV:

```bash
./test_J_Dance2_Salsa.sh --robot-csv /path/to/dance_20261019_120000.csv
```

This wrapper still runs a new simulation and requires its external assets.
To compare two existing logs without simulation or robot access:

```bash
python compare_sim_robot.py --sim /path/to/sim.csv --robot /path/to/robot.csv --out /path/to/report
python compare_sim_robot.py --sim /path/to/sim.csv --selftest --out /path/to/selftest
```

The comparator rejects unexpected headers, non-finite/non-numeric data,
non-increasing elapsed timestamps, and separated DANCING segments. Phase-onset
alignment is not clock synchronization; recording gaps and sensor provenance
still require review. Gap bands and command-offset flags are diagnostic
heuristics, not safety thresholds or proof of a particular cause.

## Per-dance status

| Dance | Sim (ONNX) | Robot (whitelist) |
|---|---|---|
| B_DadDance | ready | — (not whitelisted) |
| J_Dance21_Blunt | ready | ready — full sim+robot path |
| J_Dance2_Salsa | needs export | ready |
| J_Dance7_Party | needs export | ready |
| J_Dance11_Gnarly | needs export | ready |
| B_LongDance | needs export | — |
| B_SpiralDance | needs export | — |
| B_StretchDance | needs export | — |
| B_WiggleDance | needs export | — |
| J_Dance0_StepTouch | needs export | — |
| J_Dance12_LushLife | needs export | — |
| J_Dance17_Shuffle | needs export | — |
| J_Dance1_Modern | needs export | — |
| J_Dance20_DWG | needs export | — |
| J_Dance22_Thrilling | needs export | — |
| J_Dance23_MidnightSun | needs export | — |
| J_Dance3_Woah | needs export | — |
| J_Dance4_Broadway | needs export | — |
| J_Dance5_Hype | needs export | — |
| J_Dance6_Sassy | needs export | — |
| J_Dance8_WestCoast | needs export | — |
| J_Dance9_PeaceMaker | needs export | — |
| J_ShortDance13_SingleLadies | needs export | — |
| J_ShortDance14_Disco | needs export | — |
| J_ShortDance15_Nineties | needs export | — |
| J_ShortDance16_JazzWalk | needs export | — |
| J_Dance18_TikTok | **no policy** | — |
| J_Dance19_LetsGO | **no policy** | — |

"needs export" = ONNX not yet present on WSL. The wrapper prints the exact
Windows export command; note the exported `policy/<Dance>.onnx` must be
renamed to `policy/<Dance>_policy.onnx` when copied to WSL.

## Metrics & thresholds

- **q RMSE** (per joint, rad): mean < 0.03 good; 0.03–0.10 moderate;
  > 0.10 large.
- **cmd offset mean** (per joint, signed): mean |offset| > 0.05 rad flags a
  **systematic export bias** (HANDOFF §8 — ONNX export is the raw actor
  output, not the MJLab scaled+offset target, gap up to ~1.59 rad). Run the
  parity checker (`mjlab-upstream/mjlab_compare_logger.py`) or re-export
  before trusting anything else.
- **tau RMSE** — sim PD torque vs robot tau estimate; informative only.
- **pos range** — sim pos is start-relative, robot pos is EKF world frame:
  compare ranges, not absolute values.

## Limitations

- Robot side only supports the 4 whitelisted dances in `run_g1_moves.py`
  (Salsa, Party, Gnarly, Blunt); the orchestrator warns for others.
- Sim `pos`/`tau` are not directly comparable to the robot's (see above).
- Robot rows are filtered to the DANCING phase; ENTER_POSE/RETURN_POSE are
  excluded from the comparison.

## Repo note

WSL (`~/projects/G1 Robot/g1-dance-sim2real/tools/sim2real/`) is the
canonical operational copy, mirrored to Windows. GitHub home:
[Dweaver425/Unitree-G1-Robot](https://github.com/Dweaver425/Unitree-G1-Robot).
The Windows review changes still need reconciliation with WSL.
All `logs/` output is gitignored by the root `.gitignore`.
