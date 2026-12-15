"""Build one part of the course.

Usage: python3 build.py <part-module> [--skip-capture]
  e.g. python3 build.py p1_meta_basics
Needs: piper-tts, Pillow, numpy, scipy, ffmpeg, node + playwright (Chromium).
Voice model path: env PIPER_VOICE (default build/voices/en_US-hfc_female-medium.onnx).
"""
import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "engine"))
sys.path.insert(0, os.path.join(HERE, "parts"))
import compose  # noqa: E402

VOICE = os.environ.get("PIPER_VOICE", os.path.join(HERE, "build/voices/en_US-hfc_female-medium.onnx"))

SPOKEN = [
    (r"₹\s?([\d,]+)\s?(lakh|crore)", r"\1 \2 rupees"),
    (r"₹\s?([\d,]+)", r"\1 rupees"),
    (r"\bCTR\b", "C T R"), (r"\bCPC\b", "C P C"), (r"\bCPM\b", "C P M"), (r"\bCPA\b", "C P A"),
    (r"\bCPV\b", "C P V"), (r"\bROAS\b", "Ro-ass"), (r"\bCBO\b", "C B O"), (r"\bABO\b", "A B O"),
    (r"\bCAPI\b", "C A P I"), (r"\bUTM\b", "U T M"), (r"\bURL\b", "U R L"), (r"\bURLs\b", "U R Ls"),
    (r"\bA/B\b", "A B"), (r"\bKPI\b", "K P I"), (r"\bPMax\b", "P Max"), (r"\bCPL\b", "C P L"),
    (r"\bvs\.?\b", "versus"), (r"&", " and "), (r"\be\.g\.", "for example"), (r"\bi\.e\.", "that is"),
    (r"\bGA4\b", "G A 4"), (r"\bID\b", "I D"), (r"\bIDs\b", "I Ds"), (r"\bSKU\b", "S K U"),
    (r"\bAOV\b", "A O V"), (r"→", " to "), (r"\bQS\b", "Quality Score"), (r"\bDM\b", "D M"),
]


def spoken(text):
    for a, b in SPOKEN:
        text = re.sub(a, b, text)
    return text


def tts(text, cache_dir):
    from piper import PiperVoice, SynthesisConfig
    os.makedirs(cache_dir, exist_ok=True)
    h = hashlib.sha1((VOICE + "|" + text).encode()).hexdigest()[:16]
    p = os.path.join(cache_dir, h + ".wav")
    if not os.path.exists(p):
        if not hasattr(tts, "voice"):
            tts.voice = PiperVoice.load(VOICE)
        with wave.open(p, "wb") as w:
            tts.voice.synthesize_wav(spoken(text), w, syn_config=SynthesisConfig(length_scale=1.0, noise_scale=0.55, noise_w_scale=0.7))
    return p


def main():
    name = sys.argv[1]
    skip = "--skip-capture" in sys.argv
    mod = importlib.import_module(name)
    bdir = os.path.join(HERE, "build", name)
    os.makedirs(bdir, exist_ok=True)
    plan = {"scenes": mod.SCENES}
    with open(os.path.join(bdir, "plan.json"), "w") as f:
        json.dump(plan, f)
    print(f"{name}: {len(mod.SCENES)} scenes")
    audio = []
    for i, sc in enumerate(mod.SCENES):
        audio.append(tts(sc["say"], os.path.join(HERE, "build/tts")))
        print(f"\r  tts {i + 1}/{len(mod.SCENES)}", end="", flush=True)
    print()
    shots = os.path.join(bdir, "shots")
    if not skip:
        subprocess.run(["rm", "-rf", shots])
        r = subprocess.run(["node", os.path.join(HERE, "engine/capture.mjs"), os.path.join(bdir, "plan.json"), shots])
        if r.returncode:
            sys.exit("capture failed")
    events = json.load(open(os.path.join(shots, "events.json")))
    music = os.path.join(HERE, "build/music.wav")
    if not os.path.exists(music):
        subprocess.run([sys.executable, os.path.join(HERE, "engine/music.py"), music], check=True)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    out = os.path.join(HERE, "out", mod.FILENAME + ".mp4")
    compose.render(events, audio, [s["label"] for s in mod.SCENES], [s["say"] for s in mod.SCENES], out, music)


if __name__ == "__main__":
    main()
