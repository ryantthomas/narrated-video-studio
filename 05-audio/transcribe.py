"""Transcribe a narration take with word timings (offline faster-whisper).
Usage: .venv/bin/python -I 05-audio/transcribe.py 05-audio/takes/<chunk>_clean.wav  -> <chunk>_clean.words.json"""
import json, pathlib, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
src = pathlib.Path(sys.argv[1])
model = WhisperModel("small.en", device="cpu", compute_type="int8")
# decode with ffmpeg ourselves (16 kHz mono float32); avoids PyAV version mismatches
pcm = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(src), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, dtype=np.float32)
segs, _ = model.transcribe(audio, word_timestamps=True, beam_size=5, vad_filter=False,
                           initial_prompt="Dimensional modeling. Conformed dimensions. Fact tables. Drilling across. Customer A. Ethiopian coffee.")
words = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
dest = src.with_suffix(".words.json"); dest.write_text(json.dumps(words, indent=0))
print(f"{len(words)} words -> {dest}")
