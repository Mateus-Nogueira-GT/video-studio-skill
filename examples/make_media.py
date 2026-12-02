#!/usr/bin/env python3
"""Create placeholder media in examples/media/ so every example project can be rendered as-is.

    python3 examples/make_media.py

Replace these files with your own footage (same names) or edit the paths in the project files.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from vstudio.ffmpeg import best_h264_encoder, ffmpeg_bin  # noqa: E402

MEDIA = HERE / "media"
ENC = ["-c:v", best_h264_encoder(), "-pix_fmt", "yuv420p"] + ([ "-preset", "veryfast", "-crf", "26"] if best_h264_encoder() == "libx264" else [])


def ff(*args):
    subprocess.run([ffmpeg_bin(), "-v", "error", "-y", *args], check=True)


def main():
    MEDIA.mkdir(exist_ok=True)
    speechy = "aevalsrc='0.35*sin(2*PI*(170+30*sin(2*PI*3*t))*t)*lt(mod(t,1.3),0.95)*(0.6+0.4*sin(2*PI*5*t))':s=48000"
    jobs = {
        "talk_vertical.mp4": ["-f", "lavfi", "-i", "mandelbrot=s=540x960:r=30,scale=1080:1920", "-f", "lavfi", "-i", speechy,
                              "-t", "12", *ENC, "-c:a", "aac", "-shortest"],
        "interview.mp4": ["-f", "lavfi", "-i", "cellauto=s=480x270:rule=110:r=30,scale=1920:1080:flags=neighbor", "-f", "lavfi", "-i",
                          speechy, "-t", "12", *ENC, "-c:a", "aac", "-shortest"],
        "broll1.mp4": ["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=6", *ENC],
        "broll2.mp4": ["-f", "lavfi", "-i", "life=s=480x270:mold=10:r=30:ratio=0.1:death_color=#C83232:life_color=#00ff00,scale=1920:1080:flags=neighbor",
                       "-t", "6", *ENC],
        "broll3.mp4": ["-f", "lavfi", "-i", "gradients=s=1920x1080:r=30:d=6:speed=0.05:type=spiral", *ENC],
        "screen.mp4": ["-f", "lavfi", "-i", "smptehdbars=s=2560x1600:r=30:d=8", *ENC],
        "music.wav": ["-f", "lavfi", "-i", "aevalsrc='0.25*sin(2*PI*55*t)*exp(-mod(t,0.5)*8)+0.08*sin(2*PI*(220+110*lt(mod(t,2),1))*t)':d=40:s=48000"],
    }
    for name, args in jobs.items():
        out = MEDIA / name
        if not out.exists():
            print("creating", out.name)
            ff(*args, str(out))
    colors = ["0xE76F51", "0x2A9D8F", "0xE9C46A", "0x264653", "0xF4A261", "0x8AB17D"]
    for i, c in enumerate(colors, 1):
        out = MEDIA / f"photo{i}.jpg"
        if not out.exists():
            ff("-f", "lavfi", "-i", f"gradients=s=1600x1200:c0={c}:c1=0x111111:type=radial:d=1", "-frames:v", "1", str(out))
    logo = MEDIA / "logo.png"
    if not logo.exists():
        ff("-f", "lavfi", "-i", "color=c=0x00000000:s=600x600,format=rgba,geq=r='255':g='120':b='40':a='255*lt(hypot(X-300,Y-300),240)*gt(hypot(X-300,Y-300),150)'",
           "-frames:v", "1", str(logo))
    words = [("Você", 0.4), ("sabia", 0.7), ("que", 1.0), ("dá", 1.2), ("para", 1.4), ("editar", 1.7), ("vídeos", 2.1),
             ("conversando", 2.6), ("com", 3.2), ("a", 3.4), ("inteligência", 3.6), ("artificial?", 4.3), ("Hoje", 5.6),
             ("eu", 5.9), ("vou", 6.1), ("te", 6.3), ("mostrar", 6.5), ("como", 6.9), ("fazer", 7.2), ("isso", 7.5),
             ("em", 7.8), ("três", 8.0), ("passos", 8.4), ("simples.", 8.9)]
    data = {"language": "pt", "engine": "example", "words": [{"w": w, "start": t, "end": t + 0.28} for w, t in words]}
    (MEDIA / "talk.words.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("example media ready in", MEDIA)


if __name__ == "__main__":
    main()
