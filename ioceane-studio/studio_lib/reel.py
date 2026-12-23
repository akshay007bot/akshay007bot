"""Reel animatic: rendered beat frames + free Edge-TTS voice-over -> 1080x1920 MP4 + SRT.

This is a timing/approval draft (the 'moving storyboard'), not the final edit: real footage or
AI clips are dropped in later on top of the same timings.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path


def vo_text(text: str, client: dict) -> str:
    for src, dst in client.get("vo_replace", {}).items():
        text = re.sub(rf"\b{re.escape(src)}\b", dst, text)
    return text


def _dur(path: Path) -> float:
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except ValueError:
        return 0.0


def _ts(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


KOKORO_PY = "/opt/creator/venv/bin/python"


def voice_over(brief, client, out_dir):
    """Edge-TTS (free, online) first; offline Kokoro if Edge is blocked. Returns ({beat: file}, engine)."""
    voice = brief.get("voice") or client.get("voice", "en-IN-PrabhatNeural")
    rate = brief.get("rate", "+0%")
    jobs = [(i, vo_text(b["vo"], client)) for i, b in enumerate(brief["beats"], 1) if b.get("vo")]
    files = {}
    for i, text in jobs:
        f = out_dir / f"vo_{i:02d}.mp3"
        r = subprocess.run(["edge-tts", "--voice", voice, f"--rate={rate}", "--text", text, "--write-media", str(f)],
                           capture_output=True, text=True)
        if r.returncode or not f.exists() or f.stat().st_size == 0:
            files = {}
            break
        files[i] = f
    if files or not jobs:
        return files, f"Edge-TTS {voice}"
    kv = brief.get("kokoro_voice") or ("bm_lewis" if "AU" in voice else "bm_george")
    speed = 1.0 + float(str(rate).rstrip("%")) / 100
    args = [KOKORO_PY, str(Path(__file__).with_name("kokoro_tts.py")), kv, str(speed)]
    for i, text in jobs:
        args += [str(out_dir / f"vo_{i:02d}.wav"), text]
    import os
    env = dict(os.environ, VIRTUAL_ENV="/opt/creator/venv", PATH="/opt/creator/venv/bin:" + os.environ.get("PATH", ""))
    r = subprocess.run(args, capture_output=True, text=True, env=env)
    if r.returncode:
        print("  ! voice-over failed (Edge-TTS blocked and Kokoro error) — animatic is silent")
        return {}, "none"
    return {i: out_dir / f"vo_{i:02d}.wav" for i, _ in jobs}, f"Kokoro {kv} (offline; Edge-TTS unreachable)"


def build(brief: dict, client: dict, frames: list[Path], out_dir: Path):
    vo, engine = voice_over(brief, client, out_dir)
    segs, srt, t = [], [], 0.0
    for i, (beat, frame) in enumerate(zip(brief["beats"], frames), 1):
        secs = float(beat.get("secs", 4))
        audio = vo.get(i)
        if audio:
            secs = max(secs, _dur(audio) + 0.35)
        seg = out_dir / f"seg_{i:02d}.mp4"
        frames_n = int(secs * 30)
        zoom = f"zoompan=z='min(zoom+0.0006,1.06)':d={frames_n}:s=1080x1920:fps=30"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(frame)]
        cmd += ["-i", str(audio)] if audio else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        cmd += ["-filter_complex", f"[0:v]scale=1080:1920,{zoom},format=yuv420p[v];[1:a]apad,aresample=48000[a]",
                "-map", "[v]", "-map", "[a]", "-t", f"{secs:.2f}", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-ac", "2", str(seg)]
        subprocess.run(cmd, check=True)
        segs.append(seg)
        line = beat.get("vo") or " ".join(beat["text"] if isinstance(beat.get("text"), list) else [beat.get("text", "")])
        srt.append(f"{i}\n{_ts(t)} --> {_ts(t + secs)}\n{line}\n")
        t += secs
    lst = out_dir / "segments.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs))
    out = out_dir / "reel_animatic.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", str(out)], check=True)
    (out_dir / "reel_animatic.srt").write_text("\n".join(srt))
    for s in segs:
        s.unlink()
    lst.unlink()
    for a in list(out_dir.glob("vo_*.mp3")) + list(out_dir.glob("vo_*.wav")):
        a.unlink()
    return out, t, engine
