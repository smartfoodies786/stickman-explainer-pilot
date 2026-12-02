"""Character showcase (v4): Ogg's character sheet + showreel clip.

Builds two files so nabil can SEE the new character, not just read
about it:
  out/character-sheet.png  — 720x1280, 8 expressions + 4 poses, labelled
  out/character-showcase.mp4 — 7 s, 720x1280, 24 fps, Ogg walks in,
    waves happy, goes surprised, sad, determined, points and laughs.

Run:  python character_showcase.py [--style colorful|minimal|classic]
Voice: one line "Hi! I'm Ogg!" via voice.make_voice (edge-tts >
gTTS > flite > silent). The clip is 7 s; the voice is padded with
silence to full length, never cut short.
"""
import argparse
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from animate import FPS, GROUND_Y, _font, _sun
from character import CHARACTER, draw_character
from render import encode_frames, probe_duration
from styles import W, H, get_style
from voice import make_voice

EXPRESSIONS = [
    ("happy", "HAPPY"), ("surprised", "SURPRISED"),
    ("sad", "SAD"), ("angry", "ANGRY"),
    ("determined", "DETERMINED"), ("sleepy", "SLEEPY"),
    ("laugh", "LAUGH"), ("confused", "CONFUSED"),
]
POSES = [
    ("WALK", {"arms": [(-35, 100), (35, 100)], "legs": [(30, 135), (-30, 135)],
              "expression": "happy"}),
    ("POINT", {"arms": [(15, 110), (145, 115)], "legs": [(-12, 135), (12, 135)],
               "expression": "determined"}),
    ("SHRUG", {"arms": [(-115, 100), (115, 100)], "legs": [(-12, 135), (12, 135)],
               "expression": "confused"}),
    ("SIT", {"arms": [(70, 100), (20, 95)], "legs": [(80, 90), (100, 90)],
             "expression": "happy"}),
]


def _label(d, text, cx, y, style, size=30):
    f = _font(size, True)
    w = d.textlength(text, font=f)
    # clamp inside the frame — "DETERMINED" (first column) was clipped
    x = max(8, min(cx - w / 2, W - 8 - w))
    d.text((x, y), text, font=f, fill=style["accent"])


def build_sheet(style, out_path):
    img = Image.new("RGB", (W, H), style["bg"])
    d = ImageDraw.Draw(img)
    ink = style["ink"]
    d.text((50, 36), "OGG", font=_font(64, True), fill=ink)
    d.text((50, 108), "Character Sheet  —  v4",
           font=_font(32, True), fill=style["accent"])
    d.line([(50, 152), (670, 152)], fill=style["box_edge"], width=3)

    # --- 8 expressions, 4 x 2 grid, full body at scale 0.5 ---
    # (feet end ~cy+179, label sits just below at +262 — no overlap)
    cell_w, cell_h = 180, 310
    y0 = 170
    for i, (expr, label) in enumerate(EXPRESSIONS):
        col, row = i % 4, i // 4
        cx = 90 + col * cell_w
        cy = y0 + row * cell_h + 78
        draw_character(d, style, cx, cy,
                       {"arms": [(-15, 105), (15, 105)],
                        "legs": [(-10, 135), (10, 135)],
                        "expression": expr}, scale=0.5)
        _label(d, label, cx, y0 + row * cell_h + 262, style, size=26)

    # --- 4 poses, bottom row ---
    y1 = 800
    d.line([(50, y1 - 12), (670, y1 - 12)], fill=style["box_edge"], width=3)
    d.text((50, y1 + 6), "POSES", font=_font(32, True), fill=style["accent"])
    for i, (label, pose) in enumerate(POSES):
        cx = 90 + i * cell_w
        # sit reads only if the body is lower (cy 760 like the fire sit)
        cy = 1010 if label == "SIT" else 950
        draw_character(d, style, cx, cy, pose, scale=0.6)
        _label(d, label, cx, 1180, style, size=26)
    d.text((50, 1228), "Same Ogg in every scene — red headband, fur tunic.",
           font=_font(24), fill=ink)
    img.save(out_path)
    return out_path


def _showcase_pose(t):
    """Pose timeline for the 7 s clip. Returns pose dict + beat label."""
    if t < 1.5:  # walk in from the left
        k = t / 1.5
        step = math.sin(t * 12)
        return {"cx": 90 + 270 * k, "cy": 640 - abs(step) * 8,
                "arms": [(-38 * step, 100), (38 * step, 100)],
                "legs": [(32 * step, 135), (-32 * step, 135)],
                "expression": "happy", "tilt": 0.0}, "WALK"
    if t < 2.5:  # happy wave
        wave = math.sin(t * 8)
        return {"cx": 360, "cy": 640,
                "arms": [(150 + 25 * wave, 105), (-20, 100)],
                "legs": [(-12, 135), (12, 135)],
                "expression": "happy", "tilt": 0.0}, "HAPPY!"
    if t < 3.5:  # surprised
        return {"cx": 360, "cy": 640,
                "arms": [(-115, 100), (115, 100)],
                "legs": [(-12, 135), (12, 135)],
                "expression": "surprised", "tilt": 8.0}, "SURPRISED!"
    if t < 4.5:  # sad, head droops a little
        return {"cx": 360, "cy": 650,
                "arms": [(-10, 100), (10, 100)],
                "legs": [(-12, 135), (12, 135)],
                "expression": "sad", "tilt": 0.0}, "SAD..."
    if t < 5.5:  # determined point
        return {"cx": 360, "cy": 640,
                "arms": [(15, 110), (145, 115)],
                "legs": [(-12, 135), (12, 135)],
                "expression": "determined", "tilt": 6.0}, "DETERMINED!"
    # laugh, arms up
    bob = math.sin(t * 6) * 5
    return {"cx": 360, "cy": 640 + bob,
            "arms": [(-150, 100), (150, 100)],
            "legs": [(-12, 135), (12, 135)],
            "expression": "laugh", "tilt": 0.0}, "HA HA!"


def build_clip(style, frames_dir, out_path, workdir):
    dur = 7.0
    os.makedirs(frames_dir, exist_ok=True)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        img = Image.new("RGB", (W, H), style["bg"])
        d = ImageDraw.Draw(img)
        d.text((50, 55), "MEET OGG!", font=_font(40, True),
               fill=style["accent"])
        d.line([(50, 105), (670, 105)], fill=style["box_edge"], width=2)
        _sun(d, style)
        d.line([(60, GROUND_Y), (660, GROUND_Y)], fill=style["ink"], width=5)
        pose, beat = _showcase_pose(t)
        cx, cy = pose.pop("cx"), pose.pop("cy")
        draw_character(d, style, cx, cy, pose, scale=1.0)
        if beat == "SURPRISED!":
            d.text((480, 470), "?", font=_font(100, True),
                   fill=style["warm"])
        # beat label, bottom box
        d.rectangle([40, 1030, 680, 1210], fill=style["box_fill"],
                    outline=style["box_edge"], width=3)
        f = _font(48, True)
        w = d.textlength(beat, font=f)
        d.text((360 - w / 2, 1080), beat, font=f, fill=style["ink"])
        img.save(os.path.join(frames_dir, f"f{i:04d}.png"))
    seg = os.path.join(workdir, "showcase_seg.mp4")
    encode_frames(frames_dir, seg, fps=FPS)
    # voice: one line, padded with silence to the full 7 s
    audio, source = make_voice("Hi! I'm Ogg!", os.path.join(workdir, "ogg_voice"))
    print(f"[showcase] voice={source}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", seg, "-i", audio,
                    "-filter_complex", "[1:a]apad[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-t", str(dur), out_path],
                   check=True)
    return out_path, source


def main():
    ap = argparse.ArgumentParser(description="Ogg character showcase (v4)")
    ap.add_argument("--style", default="colorful",
                    choices=["minimal", "colorful", "classic"])
    ap.add_argument("--outdir", default="out")
    args = ap.parse_args()
    style, name = get_style(args.style)
    os.makedirs(args.outdir, exist_ok=True)
    workdir = os.path.join(args.outdir, "work")
    os.makedirs(workdir, exist_ok=True)
    sheet = build_sheet(style, os.path.join(args.outdir, "character-sheet.png"))
    print(f"[sheet] {sheet}")
    clip, source = build_clip(style, os.path.join(workdir, "showcase_frames"),
                              os.path.join(args.outdir, "character-showcase.mp4"),
                              workdir)
    print(f"[clip] {clip} ({probe_duration(clip):.2f}s, voice={source})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
