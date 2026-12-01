#!/usr/bin/env bash
# Textbook voice chain (runbook): one channel -> HPF 80 -> denoise -> EQ (mud cut, presence lift) -> de-ess -> 3:1 comp -> 2-pass loudnorm -14 LUFS / -1 dBTP
# Usage: 05-audio/process_voice.sh takes/<chunk>.m4a takes/<chunk>_clean.wav
set -euo pipefail
in="$1"; out="$2"
# USER A/B (2026-11-11): "light" won clearly; the heavy chain (denoise+EQ+comp, one channel) made it sound worse.
CHAIN="pan=mono|c0=0.5*c0+0.5*c1,highpass=f=70"
meas=$(ffmpeg -hide_banner -i "$in" -af "$CHAIN,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$meas" | grep "\"$1\"" | grep -oE '[-0-9.]+' | head -1; }
ffmpeg -hide_banner -loglevel error -y -i "$in" -af "$CHAIN,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 -c:a pcm_s24le "$out"
ffmpeg -hide_banner -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
