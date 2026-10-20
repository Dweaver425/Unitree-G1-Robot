#!/usr/bin/env bash
# One supervised trial. Does not simulate, install policies or change controllers.
set -euo pipefail
fail() { echo "ERROR: $1" >&2; exit "${2:-2}"; }
if [[ $# -eq 0 || "$1" == --help ]]; then
  echo "Usage: $0 DANCE [--seconds N] [--ssh HOST]"
  echo "Dances: J_Dance2_Salsa J_Dance7_Party J_Dance11_Gnarly J_Dance21_Blunt"
  echo "Default: 3 seconds; requires ROBOT here and ARM in the controller."
  exit 0
fi
DANCE="$1"; shift
SECONDS_REQUESTED=3
HOST="${ROBOT_SSH:-g1}"
while [[ $# -gt 0 ]]; do
  [[ $# -ge 2 ]] || fail "missing value for $1"
  case "$1" in
    --seconds) SECONDS_REQUESTED="$2" ;;
    --ssh) HOST="$2" ;;
    *) fail "unknown argument: $1" ;;
  esac
  shift 2
done
case "$DANCE" in
  J_Dance2_Salsa|J_Dance7_Party|J_Dance11_Gnarly|J_Dance21_Blunt) ;;
  *) fail "unsupported dance" ;;
esac
[[ "$HOST" =~ ^[A-Za-z0-9_][A-Za-z0-9_.@-]*$ ]] || fail "invalid SSH host"
[[ "$SECONDS_REQUESTED" =~ ^[0-9]+([.][0-9]+)?$ && "$SECONDS_REQUESTED" =~ [1-9] ]] || fail "seconds must be positive decimal text"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
echo "PHYSICAL TRIAL: $DANCE, ${SECONDS_REQUESTED}s, host $HOST"
echo "Proceed only after exact policy/joint-interface review and owner/operator approval."
echo "Robot supported, exclusion area clear, operator at the manufacturer emergency stop."
echo "Current Salsa simulation is unstable. Whitelist membership is not deployment clearance."
read -r -p "Type ROBOT to continue; anything else cancels: " CONFIRM
[[ "$CONFIRM" == ROBOT ]] || { echo "Cancelled; no robot contact made."; exit 0; }
LOCAL_PARENT="$REPO/logs/physical/$DANCE"
mkdir -p "$LOCAL_PARENT"
OUT=$(mktemp -d "$LOCAL_PARENT/$(date +%Y%m%d_%H%M%S)_XXXXXXXX")
REMOTE=$(ssh -o BatchMode=yes -o ConnectTimeout=5 "$HOST" \
  "mkdir -p /home/unitree/g1_dance/trials && mktemp -d /home/unitree/g1_dance/trials/${DANCE}_XXXXXXXX") || exit 5
[[ "$REMOTE" =~ ^/home/unitree/g1_dance/trials/[A-Za-z0-9_]+$ ]] || fail "invalid remote trial path" 5
printf '%s\n' "$HOST:$REMOTE" > "$OUT/remote_location.txt"
scp "$HERE/remote_trial.py" "$HOST:$REMOTE/trial.py" || exit 5
echo "Remote copy retained: $HOST:$REMOTE"
echo "Local archive: $OUT"
set +e
ssh -t "$HOST" "python3 $REMOTE/trial.py --robot-dir /home/unitree/g1_dance --dance $DANCE --seconds $SECONDS_REQUESTED --out $REMOTE" 2>&1 | tee "$OUT/ssh_console.out"
TRIAL_RC=${PIPESTATUS[0]}
set -e
# Retrieve the entire run even when the controller failed or was interrupted.
if ! scp -r "$HOST:$REMOTE" "$OUT/remote"; then
  echo "Log retrieval failed; retain remote_location.txt and retry with scp -r." >&2
  exit 5
fi
printf '%s\n' "$TRIAL_RC" > "$OUT/ssh_exit_code.txt"
echo "Logs saved: $OUT"
if [[ "$TRIAL_RC" -ne 0 ]]; then
  echo "Trial failed/aborted; logs retained. Review status.json before any next trial." >&2
  exit 5
fi
echo "Controller completed. This is not a policy-safety validation."
