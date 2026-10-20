#!/usr/bin/env bash
#
# run_sim2real_test.sh -- per-dance sim2real test orchestrator.
#
# Usage:
#   ./run_sim2real_test.sh <Dance> [--robot] [--seconds N] [--ssh HOST]
#       [--robot-dir DIR] [--robot-csv FILE] [--sim-csv FILE] [--root DIR]
#
# or via the per-dance wrapper:  ./test_<Dance>.sh [--robot] ...
#
# Steps:
#   1. Sim:     g1-moves/sim_compare_logger.py -> $OUT/sim.csv
#   2. Robot:   only with --robot (typed safety confirm) or --robot-csv FILE
#   3. Compare: compare_sim_robot.py -> report.md / report.json / report.npz
#
# Exit codes: 0 ok (incl. user robot-abort) / 2 usage / 3 missing inputs
#             4 sim failed / 5 robot step failed / 6 compare failed

set -euo pipefail

err() { echo "ERROR: $1" >&2; exit "${2:-3}"; }

# --- args ---------------------------------------------------------------
if [[ $# -lt 1 || "$1" == "-h" || "$1" == "--help" ]]; then
  sed -n '2,17p' "$0"
  [[ $# -lt 1 ]] && exit 2 || exit 0
fi

DANCE="$1"
shift

SSH="${ROBOT_SSH:-g1}"
ROBOT_DIR="${ROBOT_DIR:-/home/unitree/g1_dance}"
PROJECT_ROOT="${G1_PROJECT_ROOT:-$HOME/projects/G1 Robot}"
RUN_SECONDS_OVERRIDE=""
ROBOT_CSV=""
SIM_CSV=""
WITH_ROBOT=0

need_value() { [[ $# -ge 2 && -n "$2" && "$2" != --* ]] || err "missing value for $1" 2; }
while [[ $# -gt 0 ]]; do
  case "$1" in --seconds|--ssh|--robot-dir|--robot-csv|--sim-csv|--root) need_value "$@" ;; esac
  case "$1" in
    --robot)     WITH_ROBOT=1; shift ;;
    --seconds)   RUN_SECONDS_OVERRIDE="${2:?}"; shift 2 ;;
    --ssh)       SSH="${2:?}"; shift 2 ;;
    --robot-dir) ROBOT_DIR="${2:?}"; shift 2 ;;
    --robot-csv) ROBOT_CSV="${2:?}"; shift 2 ;;
    --sim-csv)   SIM_CSV="${2:?}"; shift 2 ;;
    --root)      PROJECT_ROOT="${2:?}"; shift 2 ;;
    *) err "unknown arg: $1" 2 ;;
  esac
done

[[ "$DANCE" =~ ^[A-Za-z0-9_]+$ ]] || err "invalid dance name" 2
[[ "$SSH" =~ ^[A-Za-z0-9_][A-Za-z0-9_.@-]*$ ]] || err "invalid SSH host" 2
[[ "$ROBOT_DIR" =~ ^/[A-Za-z0-9_./-]+$ ]] || err "robot directory must be an absolute path without spaces" 2
[[ "$WITH_ROBOT" -eq 0 || "$ROBOT_DIR" == "/home/unitree/g1_dance" ]] || err "legacy logger requires /home/unitree/g1_dance" 2
[[ "$WITH_ROBOT" -eq 0 || -z "$ROBOT_CSV" ]] || err "--robot and --robot-csv are mutually exclusive" 2
if [[ "$WITH_ROBOT" -eq 1 ]]; then
  case "$DANCE" in
    J_Dance2_Salsa|J_Dance7_Party|J_Dance11_Gnarly|J_Dance21_Blunt) ;;
    *) err "dance is not in the robot controller whitelist" 2 ;;
  esac
fi
[[ -z "$ROBOT_CSV" || -f "$ROBOT_CSV" ]] || err "robot CSV not found" 3

DANCE_ROOT="$PROJECT_ROOT/g1-moves/dance"
SUITE_DIR="$(cd "$(dirname "$0")" && pwd)"
PY="${G1_PYTHON:-$PROJECT_ROOT/g1-moves/.venv/bin/python}"
REPO_ROOT="$(cd "$SUITE_DIR/../.." && pwd)"

# Existing-log comparisons require only Python + NumPy, never SSH or simulator assets.
if [[ -n "$SIM_CSV" ]]; then
  [[ "$WITH_ROBOT" -eq 0 && -n "$ROBOT_CSV" && -z "$RUN_SECONDS_OVERRIDE" ]] || err "--sim-csv requires --robot-csv and cannot use --robot/--seconds" 2
  [[ -f "$SIM_CSV" ]] || err "sim CSV not found" 3
  [[ -x "$PY" ]] || PY="$(command -v python3 || command -v python || true)"
  [[ -n "$PY" ]] || err "Python not found" 3
  OUT="$REPO_ROOT/logs/sim2real/$DANCE/$(date +%Y%m%d_%H%M%S)_$$"
  "$PY" "$SUITE_DIR/compare_sim_robot.py" --sim "$SIM_CSV" --robot "$ROBOT_CSV" --out "$OUT" --dance "$DANCE" || exit 6
  exit 0
fi

# --- preflight ----------------------------------------------------------
if [[ ! -x "$PY" ]]; then
  {
    echo "venv missing. Create it first:"
    echo "  python3 -m venv \"$PROJECT_ROOT/g1-moves/.venv\""
    echo "  \"$PROJECT_ROOT/g1-moves/.venv/bin/pip\" install mujoco onnxruntime numpy scipy"
  } >&2
  exit 3
fi

[[ -f "$PROJECT_ROOT/g1-moves/sim_compare_logger.py" ]] \
  || err "sim_compare_logger.py not found in $PROJECT_ROOT/g1-moves/"
[[ -f "$SUITE_DIR/compare_sim_robot.py" ]] \
  || err "compare_sim_robot.py not found in $SUITE_DIR"

DANCE_DIR="$DANCE_ROOT/$DANCE"
NPZ="$DANCE_DIR/training/$DANCE.npz"
ONNX="$DANCE_DIR/policy/${DANCE}_policy.onnx"

[[ -d "$DANCE_DIR" ]] || err "dance dir not found: $DANCE_DIR"
[[ -f "$NPZ" ]] || err "motion NPZ missing: $NPZ"

if [[ ! -f "$ONNX" ]]; then
  {
    echo "ONNX policy missing: $ONNX"
    echo "Export it on Windows (full mjlab repo, uv + torch), then copy + RENAME to WSL:"
    echo ""
    echo "  cd \"C:\\Users\\Dylan\\Shared Documents\\Projects\\G1 Robot\\dance\\g1-moves\""
    echo "  uv run python export_onnx.py dance/$DANCE"
    echo "  cp \"/mnt/c/Users/Dylan/Shared Documents/Projects/G1 Robot/dance/g1-moves/policy/$DANCE.onnx\" \"$DANCE_DIR/policy/${DANCE}_policy.onnx\""
  } >&2
  exit 3
fi

if ! DURATION=$("$PY" - "$NPZ" <<'EOF'
import sys
import numpy as np
m = np.load(sys.argv[1], allow_pickle=False)
fps = np.asarray(m["fps"])
if fps.size != 1 or not np.isfinite(fps).all() or fps.item() <= 0:
    sys.exit("motion fps must be one finite positive value")
if m["joint_pos"].ndim != 2 or len(m["joint_pos"]) == 0:
    sys.exit("motion joint_pos must be a nonempty frame-by-joint array")
print(len(m["joint_pos"]) / fps.item())
EOF
); then
  exit 3
fi

if [[ -n "$RUN_SECONDS_OVERRIDE" ]]; then
  RUN_SECONDS="$RUN_SECONDS_OVERRIDE"
else
  RUN_SECONDS="$DURATION"
fi

if ! "$PY" - "$RUN_SECONDS" <<'CHECK'
import math, sys
try:
    value = float(sys.argv[1])
    if not math.isfinite(value) or value <= 0:
        raise ValueError("nonpositive or nonfinite duration")
except (ValueError, AssertionError):
    sys.exit("seconds must be finite and positive")
CHECK
then
  exit 2
fi
# Restrict the text passed through the remote shell, including NPZ-derived values.
[[ "$RUN_SECONDS" =~ ^[0-9]+([.][0-9]+)?$ ]] || err "invalid duration" 2
TS="$(date +%Y%m%d_%H%M%S)_$$"
OUT="$REPO_ROOT/logs/sim2real/$DANCE/$TS"
mkdir -p "$OUT"

echo "=== sim2real test: $DANCE ==="
echo "duration: ${RUN_SECONDS}s    out: $OUT"

# --- [1/3] simulation ----------------------------------------------------
echo "--- [1/3] simulation ---"
if ! "$PY" "$PROJECT_ROOT/g1-moves/sim_compare_logger.py" \
    --dance "$DANCE" --root "$DANCE_ROOT" \
    --seconds "$RUN_SECONDS" --csv "$OUT/sim.csv" \
    2>&1 | tee "$OUT/sim.log"; then
  echo "sim step failed (see $OUT/sim.log)" >&2
  exit 4
fi

"$PY" "$SUITE_DIR/summarize_sim.py" --sim "$OUT/sim.csv" --out "$OUT" || exit 4

# --- [2/3] robot ---------------------------------------------------------
echo "--- [2/3] robot ---"
ROBOT_CSV_OUT="$OUT/robot.csv"

if [[ -n "$ROBOT_CSV" ]]; then
  cp "$ROBOT_CSV" "$ROBOT_CSV_OUT"
  echo "copied $ROBOT_CSV -> $ROBOT_CSV_OUT (skipping robot step)"
elif [[ "$WITH_ROBOT" -eq 1 ]]; then
  cat <<'EOF'
  SAFETY CHECKLIST (read before continuing):
   1. E-stop (L2+B position) within reach
   2. Floor clear; nothing under the robot's motion envelope
   3. Exact policy/interface reviewed; robot supported; operator-approved mode
   4. The run uses --arm: you will be asked to type ARM at the
      robot console to release motion
   5. Auto-aborts: base tilt > 35 deg or joint error > 1.0 rad
EOF
  read -r -p "Type ROBOT to start the robot run (Ctrl-C to cancel): " CONFIRM

  if [[ "$CONFIRM" != "ROBOT" ]]; then
    echo "Aborted by user. Sim data kept at $OUT/sim.csv"
    echo "When you have a robot CSV, compare with:"
    printf "  %q %q --sim %q --robot /path/to/robot.csv --out %q --dance %q\n" "$PY" "$SUITE_DIR/compare_sim_robot.py" "$OUT/sim.csv" "$OUT" "$DANCE"
    exit 0
  fi

  REMOTE_RUN=$(ssh -o BatchMode=yes -o ConnectTimeout=5 "$SSH" "mktemp -d /tmp/g1-suite.XXXXXXXXXX") || exit 5
  [[ "$REMOTE_RUN" =~ ^/tmp/g1-suite\.[A-Za-z0-9]+$ ]] || err "invalid remote run directory" 5
  scp "$SUITE_DIR/remote_trial.py" "$SSH:$REMOTE_RUN/trial.py" || exit 5
  # All interpolated remote arguments are restricted by the validation above.
  set +e
  ssh -t "$SSH" "python3 $REMOTE_RUN/trial.py --robot-dir $ROBOT_DIR --dance $DANCE --seconds $RUN_SECONDS --out $REMOTE_RUN"
  RC=$?
  set -e
  scp "$SSH:$REMOTE_RUN/robot_logger.out" "$OUT/robot_logger.out" || true
  scp "$SSH:$REMOTE_RUN/status.json" "$OUT/robot_status.json" || true
  if [[ "$RC" -ne 0 ]]; then
    echo "Robot trial failed ($RC); artifacts retained at $SSH:$REMOTE_RUN" >&2
    exit 5
  fi
  scp "$SSH:$REMOTE_RUN/robot.csv" "$ROBOT_CSV_OUT" || exit 5

else
  echo "skipping robot step (no --robot). Sim-only run."
  echo "To compare later:"
  printf "  %q %q --sim %q --robot /path/to/robot.csv --out %q --dance %q\n" "$PY" "$SUITE_DIR/compare_sim_robot.py" "$OUT/sim.csv" "$OUT" "$DANCE"
fi

# --- [3/3] compare --------------------------------------------------------
echo "--- [3/3] compare ---"
if [[ ! -f "$ROBOT_CSV_OUT" ]]; then
  echo "No robot CSV -- sim-only run complete."
  echo "  sim.csv: $OUT/sim.csv"
  exit 0
fi

if ! "$PY" "$SUITE_DIR/compare_sim_robot.py" \
    --sim "$OUT/sim.csv" --robot "$ROBOT_CSV_OUT" \
    --out "$OUT" --dance "$DANCE" \
    2>&1 | tee "$OUT/compare.log"; then
  echo "compare step failed (see $OUT/compare.log)" >&2
  exit 6
fi

echo "=== done ==="
echo "report.md:   $OUT/report.md"
echo "report.json: $OUT/report.json"
echo "report.npz:  $OUT/report.npz"
