#!/usr/bin/env bash
# Runs LOCALLY (Git Bash). Drives the render on the ONE rented pod, step by step:
#
#   pod_run.sh push   <ip> <port> <pod_id> <watchdog_s>  pack video/, upload, setup + test render
#   pod_run.sh render <ip> <port>                         start the full render under nohup
#   pod_run.sh poll   <ip> <port>                         print the render log tail (RENDER_OK when done)
#   pod_run.sh pull   <ip> <port>                         download out/<out_name>.video.mp4
#
# Why split: a synchronous ssh render dies with the 10 minute tool timeout and an open ssh
# channel hangs without < /dev/null (ep 01). Key: RUNPOD_SSH_KEY (personal, never a
# work key), never printed. The pod id / ip / port come from pod_rent.py and podssh.py.
set -euo pipefail

CMD="${1:?usage: pod_run.sh push|render|poll|pull <ip> <port> [...]}"
IP="${2:?ip}"
PORT="${3:?port}"

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_NAME="$(python -c "import json,sys; print(json.load(open(sys.argv[1], encoding='utf-8'))['out_name'])" "$ROOT/episode.json")"
KEY="${RUNPOD_SSH_KEY:-$HOME/.ssh/id_ed25519}"
SSH_OPTS=(-i "$KEY" -p "$PORT" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ServerAliveInterval=30 -o LogLevel=ERROR)
SCP_OPTS=(-i "$KEY" -P "$PORT" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR)

case "$CMD" in
  push)
    POD_ID="${4:?pod_id}"
    WATCHDOG_SECONDS="${5:?watchdog_seconds}"
    mkdir -p "$ROOT/out"
    TAR="$ROOT/out/job.tar.gz"
    # Git Bash paths only; never a C:/... path inside a tar invocation.
    tar -czf "$TAR" --exclude=node_modules --exclude=out --exclude=.bitacora -C "$ROOT" video
    echo "== bundle: $(du -h "$TAR" | cut -f1)"
    # CRLF breaks the shebang on the pod (bash\r): ship an LF copy of the setup script.
    sed 's/\r$//' "$ROOT/scripts/pod_setup.sh" > "$ROOT/out/pod_setup.sh"
    scp "${SCP_OPTS[@]}" "$TAR" root@"$IP":/workspace/job.tar.gz
    scp "${SCP_OPTS[@]}" "$ROOT/out/pod_setup.sh" root@"$IP":/workspace/pod_setup.sh
    ssh "${SSH_OPTS[@]}" root@"$IP" \
      "chmod +x /workspace/pod_setup.sh && /workspace/pod_setup.sh setup $POD_ID $WATCHDOG_SECONDS" < /dev/null
    ;;
  render)
    ssh "${SSH_OPTS[@]}" root@"$IP" \
      "nohup /workspace/pod_setup.sh render > /workspace/render.log 2>&1 < /dev/null & disown; echo RENDER_STARTED" < /dev/null
    ;;
  poll)
    ssh "${SSH_OPTS[@]}" root@"$IP" "tail -c 600 /workspace/render.log" < /dev/null
    ;;
  pull)
    scp "${SCP_OPTS[@]}" root@"$IP":/workspace/out.video.mp4 "$ROOT/out/$OUT_NAME.video.mp4"
    echo "== downloaded: out/$OUT_NAME.video.mp4"
    ;;
  *)
    echo "unknown command $CMD" >&2
    exit 1
    ;;
esac
