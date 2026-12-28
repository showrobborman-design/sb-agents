# Video pipeline: script -> voice -> ছবি -> render (ffmpeg)
# Voice: edge-tts থাকলে Bengali neural voice, না থাকলে silent + subtitle
import os, subprocess, textwrap
OUT = os.path.join(os.path.expanduser("~"), "SB-Videos")

def _slides(script, folder):
    from PIL import Image, ImageDraw
    lines = [s.strip() for s in script.replace("।", "।\n").splitlines() if s.strip()] or [script]
    paths = []
    for i, line in enumerate(lines[:12]):
        img = Image.new("RGB", (1080, 1920), (18, 24, 60))
        d = ImageDraw.Draw(img)
        for y in range(1920):
            d.line([(0, y), (1080, y)], fill=(18 + y // 40, 24, 60 + y // 30))
        wrapped = "\n".join(textwrap.wrap(line, 22))
        d.multiline_text((540, 900), wrapped, fill="white", anchor="mm", align="center", font_size=64)
        p = os.path.join(folder, f"slide{i}.png"); img.save(p); paths.append(p)
    return paths

def _voice(script, folder):
    mp3 = os.path.join(folder, "voice.mp3")
    try:
        subprocess.run(["edge-tts", "--voice", "bn-BD-NabanitaNeural",
                        "--text", script, "--write-media", mp3],
                       check=True, timeout=120, capture_output=True)
        return mp3 if os.path.getsize(mp3) > 1000 else None
    except Exception:
        return None

def make_video(title, script):
    os.makedirs(OUT, exist_ok=True)
    folder = os.path.join(OUT, "work"); os.makedirs(folder, exist_ok=True)
    slides = _slides(script, folder)
    voice = _voice(script, folder)
    lst = os.path.join(folder, "list.txt")
    with open(lst, "w") as f:
        for s in slides:
            f.write(f"file '{s}'\nduration 4\n")
        f.write(f"file '{slides[-1]}'\n")
    out = os.path.join(OUT, f"{title or 'sb-video'}.mp4")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst]
    if voice:
        cmd += ["-i", voice, "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30"]
    if voice:
        cmd += ["-c:a", "aac"]
    cmd.append(out)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        return f"ভিডিও render হয়নি: {r.stderr[-300:]}"
    return f"🎬 ভিডিও তৈরি: {out}" + ("" if voice else " (voice ছাড়া — edge-tts install করলে বাংলা voice আসবে: pip install edge-tts)")
