#!/usr/bin/env bash
# Read-only retrieval of existing telemetry/trial directories. No motor commands.
set -euo pipefail
HOST="${1:-g1}"
[[ $# -le 1 && "$HOST" =~ ^[A-Za-z0-9_][A-Za-z0-9_.@-]*$ ]] || {
  echo "Usage: $0 [SSH_HOST]" >&2; exit 2;
}
HERE="$(cd "$(dirname "$0")" && pwd)"
PARENT="$(cd "$HERE/../.." && pwd)/logs/robot_backups"
mkdir -p "$PARENT"
OUT=$(mktemp -d "$PARENT/$(date +%Y%m%d_%H%M%S)_XXXXXXXX")
printf '%s\n' "$HOST" > "$OUT/source_host.txt"
echo "Copying logs only from $HOST; no controller invocation."
scp -r "$HOST:/home/unitree/g1_dance/logs" "$OUT/legacy_logs"
if ssh -o BatchMode=yes -o ConnectTimeout=5 "$HOST" "test -d /home/unitree/g1_dance/trials"; then
  scp -r "$HOST:/home/unitree/g1_dance/trials" "$OUT/trials"
fi
tar -czf "$OUT.tar.gz" -C "$PARENT" "$(basename "$OUT")"
sha256sum "$OUT.tar.gz" > "$OUT.tar.gz.sha256"
echo "Archive: $OUT.tar.gz"
echo "Checksum: $OUT.tar.gz.sha256"
echo "Source logs remain on the robot. Stop active loggers first for a consistent snapshot."
