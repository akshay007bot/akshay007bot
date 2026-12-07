"""Make a vertical short from a topic using only free, local/open tools.

Steps: Ollama writes the script -> Edge-TTS (or offline Kokoro) speaks it ->
faster-whisper times every word -> ffmpeg renders 1080x1920 with bold captions.
"""
import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

OLLAMA = "http://127.0.0.1:11434"


def ensure_ollama():
    try:
        urllib.request.urlopen(OLLAMA, timeout=2)
        return
    except Exception:
        pass
    subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(30):
        time.sleep(1)
        try:
            urllib.request.urlopen(OLLAMA, timeout=2)
            return
        except Exception:
            continue
    sys.exit("Ollama did not start. Run: ollama serve")


def write_script(topic, model, seconds):
    ensure_ollama()
    words = int(seconds * 2.5)
    prompt = (
        f"Write a voiceover script for a {seconds}-second vertical social video about: {topic}.\n"
        f"About {words} words. Start with a strong hook in the first sentence. End with a short call to action.\n"
        "Plain spoken text only: no title, no emojis, no hashtags, no stage directions, no quotes."
    )
    body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request(f"{OLLAMA}/api/generate", body, {"Content-Type": "application/json"})
    text = json.load(urllib.request.urlopen(req, timeout=600))["response"].strip().strip('"')
    return text


def speak(text, voice, out_mp3, rate="+0%"):
    try:
        import edge_tts

        asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(out_mp3))
        if os.path.getsize(out_mp3) > 0:
            return out_mp3
    except Exception as e:  # offline or blocked: use Kokoro locally
        print(f"[voice] Edge-TTS failed ({e}); using offline Kokoro", file=sys.stderr)
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline

    wav = out_mp3.rsplit(".", 1)[0] + ".wav"
    pipe = KPipeline(lang_code="a")
    audio = np.concatenate([chunk[2] for chunk in pipe(text, voice="af_heart")])
    sf.write(wav, audio, 24000)
    return wav


def ass_time(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02}:{s:05.2f}"


THEMES = {
    "red": ("&H00D7FF&", "gradients=s=1080x1920:c0=0x0B0B1A:c1=0xB3122E:c2=0x111111:speed=0.015"),
    "mono": ("&H8A8A8A&", "gradients=s=1080x1920:c0=0x000000:c1=0x262626:c2=0x0B0B0B:speed=0.006"),
}


def captions(audio, ass_path, words_per_line=3, highlight="&H00D7FF&"):
    from faster_whisper import WhisperModel

    model = WhisperModel(os.environ.get("WHISPER_MODEL", "base"), device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio, word_timestamps=True)
    words = [w for seg in segments for w in seg.words]
    header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Cap,Noto Sans,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,5,80,80,0,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = []
    for i in range(0, len(words), words_per_line):
        group = words[i : i + words_per_line]
        for j, w in enumerate(group):  # highlight the word being spoken
            parts = [
                ("{\\c" + highlight + "}" + g.word.strip().upper() + "{\\c&HFFFFFF&}") if k == j else g.word.strip().upper()
                for k, g in enumerate(group)
            ]
            end = group[j + 1].start if j + 1 < len(group) else w.end
            lines.append(f"Dialogue: 0,{ass_time(w.start)},{ass_time(end)},Cap,,0,0,0,,{' '.join(parts)}")
    with open(ass_path, "w") as f:
        f.write(header + "\n".join(lines) + "\n")


def render(audio, ass_path, bg, out, gradient=THEMES["red"][1]):
    if bg:
        src = ["-stream_loop", "-1", "-i", bg]
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
    else:
        src = ["-f", "lavfi", "-i", gradient]
        vf = ""
    vf += f"ass={ass_path}"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *src, "-i", audio, "-map", "0:v", "-map", "1:a",
           "-vf", vf, "-shortest", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("topic", nargs="?", default="")
    p.add_argument("--script", help="text file with your own script (skips Ollama)")
    p.add_argument("--voice", default="en-IN-PrabhatNeural", help="Edge-TTS voice, e.g. en-IN-NeerjaNeural, hi-IN-MadhurNeural")
    p.add_argument("--bg", help="background video or image to loop behind the captions")
    p.add_argument("--seconds", type=int, default=30)
    p.add_argument("--model", default=os.environ.get("OLLAMA_MODEL", "llama3.2:3b"))
    p.add_argument("--out", default="short.mp4")
    p.add_argument("--theme", choices=sorted(THEMES), default="red", help="mono = black/white, grey highlight")
    p.add_argument("--rate", default="+0%", help="voice speed, e.g. -10%% for calmer")
    a = p.parse_args()
    if not a.topic and not a.script:
        p.error("give a topic or --script file")

    work = tempfile.mkdtemp(prefix="short-")
    text = open(a.script).read().strip() if a.script else write_script(a.topic, a.model, a.seconds)
    print("[script]\n" + text + "\n")
    with open(os.path.splitext(a.out)[0] + ".txt", "w") as f:
        f.write(text + "\n")
    audio = speak(text, a.voice, os.path.join(work, "voice.mp3"), a.rate)
    hl, grad = THEMES[a.theme]
    ass = os.path.join(work, "captions.ass")
    captions(audio, ass, highlight=hl)
    render(audio, ass, a.bg, a.out, grad)
    shutil.rmtree(work, ignore_errors=True)
    print(f"[done] {a.out}")


if __name__ == "__main__":
    main()
