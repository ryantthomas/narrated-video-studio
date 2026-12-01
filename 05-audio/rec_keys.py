"""Record a keyboard sample library (Blue Yeti). Opened in a window by 05-audio/rec_keys.
Three timed 15 s rounds: type normally / only SPACE / only ENTER. Saves 05-audio/sfx/keys_raw/{typing,space,enter}.wav"""
import pathlib, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
_mic = pathlib.Path(__file__).with_name("mic.local")  # optional: your mic's PipeWire node name (pw-cli ls Node); gitignored
TARGET = ["--target", _mic.read_text().strip()] if _mic.exists() else []  # default input otherwise
out = ROOT / "05-audio/sfx/keys_raw"; out.mkdir(parents=True, exist_ok=True)
rounds = [("typing", "TYPE NORMALLY: any words, at your usual pace (like you're writing SQL)"),
          ("space", "Press ONLY the SPACEBAR, about once a second"),
          ("enter", "Press ONLY ENTER, about once a second")]
print("KEYBOARD SAMPLES: keep the Yeti where it is when you narrate (same sound). Stay quiet: no talking.\n"
      "Click into THIS window first so your keystrokes land here (they won't do anything).\n")
for name, what in rounds:
    print("=" * 70 + f"\n ROUND: {what}\n" + "=" * 70)
    for i in (3, 2, 1): print(f"   starting in {i}…", flush=True); time.sleep(1)
    print("   ● RECORDING 15 s: GO", flush=True)
    subprocess.run(["timeout", "-s", "INT", "15", "pw-record", *TARGET, "--rate", "48000", "--channels", "1",
                    "--format", "s16", str(out / f"{name}.wav")], check=False)
    print("   ✓ done\n", flush=True); time.sleep(1.5)
print("All done. Tell Claude 'keys recorded'.")
