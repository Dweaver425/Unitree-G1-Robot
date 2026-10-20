#!/usr/bin/env bash
#
# run_sim2real_test.sh -- per-dance sim2real test orchestrator.
#
# Usage:
#   ./run_sim2real_test.sh <Dance> [--robot] [--seconds N] [--ssh HOST]
#       [--robot-dir DIR] [--robot-csv FILE] [--root DIR]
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

err() { echo "ERROR: $*" >&2; exit "${2:-3}"; }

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
WITH_ROBOT=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --robot)     WITH_ROBOT=1; shift ;;
    --seconds)   RUN_SECONDS_OVERRIDE="${2:?}"; shift 2 ;;
    --ssh)       SSH="${2:?}"; shift 2 ;;
    --robot-dir) ROBOT_DIR="${2:?}"; shift 2 ;;
    --robot-csv) ROBOT_CSV="${2:?}"; shift 2 ;;
    --root)      PROJECT_ROOT="${2:?}"; shift 2 ;;
    *) err "unknown arg: $1" 2 ;;
  esac
done

DANCE_ROOT="$PROJECT_ROOT/g1-moves/dance"
SUITE_DIR="$(cd "$(dirname "$0")" && pwd)"
PY="$PROJECT_ROOT/g1-moves/.venv/bin/python"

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

DURATION=$("$PY" - "$NPZ" <<'EOF'
import sys
import numpy as np
m = np.load(sys.argv[1])
print(len(m["joint_pos"]) / float(m["fps"]))
EOF
)

if [[ -n "$RUN_SECONDS_OVERRIDE" ]]; then
  RUN_SECONDS="$RUN_SECONDS_OVERRIDE"
else
  RUN_SECONDS="$DURATION"
fi

TS=$(date +%Y%m%d_%H%M%S)
OUT="$PROJECT_ROOT/g1-dance-sim2real/logs/sim2real/$DANCE/$TS"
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
   3. Robot in Sport mode, standing
   4. The run uses --arm: you will be asked to type ARM at the
      robot console to release motion
   5. Auto-aborts: base tilt > 35 deg or joint error > 1.0 rad
EOF
  read -r -p "Type ROBOT to start the robot run (Ctrl-C to cancel): " CONFIRM

  if [[ "$CONFIRM" != "ROBOT" ]]; then
    echo "Aborted by user. Sim data kept at $OUT/sim.csv"
    echo "When you have a robot CSV, compare with:"
    echo "  $PY $SUITE_DIR/compare_sim_robot.py --sim $OUT/sim.csv --robot <robot.csv> --out $OUT --dance $DANCE"
    exit 0
  fi

  if ! ssh -o BatchMode=yes -o ConnectTimeout=5 "$SSH" \
      "test -f $ROBOT_DIR/g1_dance_logger.py && test -f $ROBOT_DIR/run_g1_moves.py"; then
    echo "ERROR: robot files missing on $SSH:$ROBOT_DIR (g1_dance_logger.py / run_g1_moves.py)" >&2
    exit 5
  fi

  case "$DANCE" in
    J_Dance2_Salsa|J_Dance7_Party|J_Dance11_Gnarly|J_Dance21_Blunt) : ;;
    *) echo "WARN: $DANCE is not in run_g1_moves.py's 4-dance whitelist; the robot run may fail." ;;
  esac

  echo "starting logger on robot..."
  ssh "$SSH" "cd $ROBOT_DIR && nohup python3 g1_dance_logger.py --interface eth0 --rate 50 --duration 0 > /tmp/g1_dance_logger.out 2>&1 &"
  sleep 3

  set +e
  ssh -t "$SSH" "cd $ROBOT_DIR && python3 run_g1_moves.py --dance $DANCE --arm --seconds $RUN_SECONDS"
  RC=$?
  set -e
  if [[ $RC -ne 0 ]]; then
    echo "WARN: robot run exited $RC (safety abort?) -- continuing with whatever was logged"
  fi

  sleep 5
  ssh "$SSH" "pkill -f g1_dance_logger.py" || true
  sleep 2

  REMOTE_CSV=$(ssh "$SSH" "ls -1t $ROBOT_DIR/logs/dance_*.csv 2>/dev/null | head -1" || true)
  if [[ -z "$REMOTE_CSV" ]]; then
    echo "ERROR: no robot CSV found on $SSH:$ROBOT_DIR/logs/dance_*.csv" >&2
    exit 5
  fi
  scp "$SSH:$REMOTE_CSV" "$ROBOT_CSV_OUT"
  scp "$SSH:/tmp/g1_dance_logger.out" "$OUT/robot_logger.out" 2>/dev/null || true
  echo "robot CSV: $REMOTE_CSV -> $ROBOT_CSV_OUT"
else
  echo "skipping robot step (no --robot). Sim-only run."
  echo "To compare later:"
  echo "  $PY $SUITE_DIR/compare_sim_robot.py --sim $OUT/sim.csv --robot <robot.csv> --out $OUT --dance $DANCE"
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
