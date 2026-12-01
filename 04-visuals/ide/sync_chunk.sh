#!/usr/bin/env bash
# One command from approved narration to synced IDE assets (the manual copy steps let marks go stale vs the timeline).
# Usage: 04-visuals/ide/sync_chunk.sh r9   (run AFTER 05-audio/build_chunk_audio.py; ~1 min longer than the chunk)
set -euo pipefail
C=$1; cd "$(dirname "$0")/../.."; IDE=04-visuals/ide; R=04-visuals/remotion
LOG=$(mktemp)
code-server --auth none --bind-addr 127.0.0.1:8790 --disable-telemetry --disable-update-check --disable-workspace-trust \
  --disable-getting-started-override --user-data-dir $IDE/user-data --extensions-dir $IDE/extensions $IDE/workspace >"$LOG" 2>&1 &
CS=$!; trap 'kill $CS 2>/dev/null || true' EXIT          # stop code-server by PID (runbook R6: never pkill a pattern)
timeout 40 bash -c 'until curl -s -o /dev/null http://127.0.0.1:8790/; do sleep 1; done'
.venv/bin/python -I $IDE/record_sync.py "$C"
kill $CS 2>/dev/null || true
ffmpeg -loglevel error -y -i $IDE/out/$C.webm -c:v libx264 -crf 16 -pix_fmt yuv420p -r 30 $R/public/$C/ide.mp4
ffmpeg -loglevel error -y -i $R/public/$C/ide.mp4 -c:v libx264 -preset veryfast -crf 20 -g 1 -keyint_min 1 -pix_fmt yuv420p $R/public/$C/ide_intra.mp4
cp $IDE/out/$C.marks.json $R/src/data/$C-marks.json
cp 05-audio/shots/$C/build/narration.wav $R/public/$C/narration.wav
cp 05-audio/shots/$C/build/timeline.json $R/src/data/$C-timeline.json
.venv/bin/python -I 05-audio/build_typing_sfx.py "$C"
python3 -I 06-edit/check_sync.py "$C"
