#!/usr/bin/env bash
# Runs ON the pod (uploaded by pod_run.sh). Prepares the Remotion render environment,
# test-renders 60 frames, and does the full render.
#
# usage: pod_setup.sh setup <pod_id> <watchdog_seconds>   (watchdog FIRST, installs, test render)
#        pod_setup.sh render                              (full render, run under nohup)
#
# Lessons from ep 01 (2026-10-20), all baked in:
# - RUNPOD_POD_ID is EMPTY inside ssh sessions (the env lives in /proc/1/environ), so the
#   watchdog takes the pod id as an argument and sources RUNPOD_* from /proc/1/environ.
# - GL decides the speed: swangle + concurrency 128 crawled at 0.1 fps; angle-egl +
#   concurrency 32 rendered 1174 frames in about 190 s on an RTX 4090.
# - runpod/pytorch images ship without ffmpeg/ffprobe: apt-get it with the Chrome libs.
set -euo pipefail

MODE="${1:?usage: pod_setup.sh setup <pod_id> <watchdog_seconds> | render}"
GL_FLAGS=(--gl=angle-egl --concurrency=32)

if [ "$MODE" = "render" ]; then
  START_TS=$(date +%s)
  cd /workspace/job/video
  npx remotion render src/index.ts StoryTime /workspace/out.video.mp4 \
    --props=props.json --muted "${GL_FLAGS[@]}"
  ffprobe -v error -show_entries format=duration -of csv=p=0 /workspace/out.video.mp4 >/dev/null \
    || { echo "pod_setup.sh FAILED: full render unreadable" >&2; exit 1; }
  echo "RENDER_OK $(( $(date +%s) - START_TS ))"
  exit 0
fi

POD_ID="${2:?usage: pod_setup.sh setup <pod_id> <watchdog_seconds>}"
WATCHDOG_SECONDS="${3:?usage: pod_setup.sh setup <pod_id> <watchdog_seconds>}"

# 1. Watchdog FIRST, before any install step, detached from this ssh session (setsid +
#    nohup), with the RunPod env read from PID 1. If everything else dies, the pod still goes.
cat > /workspace/watchdog.sh <<EOF
#!/usr/bin/env bash
set -a; . <(tr '\0' '\n' < /proc/1/environ | grep '^RUNPOD_') ; set +a
sleep $WATCHDOG_SECONDS
runpodctl remove pod $POD_ID
EOF
chmod +x /workspace/watchdog.sh
setsid nohup /workspace/watchdog.sh > /workspace/watchdog.log 2>&1 < /dev/null &
sleep 1
if pgrep -f "/workspace/watchdog.sh" >/dev/null; then
  echo "WATCHDOG armed ${WATCHDOG_SECONDS}s runpodctl=$(command -v runpodctl >/dev/null && echo yes || echo no)"
else
  echo "WATCHDOG FAILED to start" >&2
  exit 1
fi

START_TS=$(date +%s)

# 2. Node 20 + the Chrome headless libs Remotion's bundled browser needs, plus ffmpeg.
export DEBIAN_FRONTEND=noninteractive
curl -fsSL https://deb.nodesource.com/setup_20.x | bash - >/dev/null
apt-get install -y -qq nodejs libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 \
  libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2 \
  libpango-1.0-0 libcairo2 ffmpeg >/dev/null
echo "node $(node -v) | vcpu $(nproc)"

# 3. Unpack the job (video/ folder tarred by pod_run.sh).
mkdir -p /workspace/job
tar --no-same-owner --no-same-permissions -xzf /workspace/job.tar.gz -C /workspace/job
cd /workspace/job/video

# 4. Install deps and the headless browser.
npm install --no-audit --no-fund
npx remotion browser ensure >/dev/null

# 5. Test render: 60 frames must give a readable mp4 before the full render is worth it.
npx remotion render src/index.ts StoryTime /workspace/test.mp4 \
  --frames=0-59 --props=props.json --muted "${GL_FLAGS[@]}"
ffprobe -v error -show_entries format=duration -of csv=p=0 /workspace/test.mp4 >/dev/null \
  || { echo "pod_setup.sh FAILED: test render /workspace/test.mp4 is unreadable" >&2; exit 1; }
echo "TEST_RENDER_OK"
echo "SETUP_OK $(( $(date +%s) - START_TS ))"
