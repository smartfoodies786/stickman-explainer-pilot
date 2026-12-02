"""Character showcase (v5): the whole family — 12 characters.

Builds:
  out/character-sheet-v5.png — 720x1280, all 12, name + outfit label
  out/family-showcase.mp4   — 10 s, 720x1280, 24 fps, a tiny funny
    family moment: Milo the cat steals the fish, Bobo the dog
    chases him, everyone reacts, friends arrive, group wave.

Run:  python character_showcase.py [--style colorful|minimal|classic]
Voice: "Meet the whole family!" via voice.make_voice (edge-tts >
gTTS > flite > silent), padded to 10 s.
"""
import argparse
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from animate import FPS, GROUND_Y, _font, _sun
from cast import (draw_baby, draw_cat, draw_daughter, draw_dog,
                  draw_father, draw_friend, draw_girlfriend,
                  draw_mother, draw_son, draw_wife)
from character import draw_character
from render import encode_frames, probe_duration
from styles import W, H, get_style
from voice import make_voice

# (name, role, outfit, draw-fn) — sheet order, 4 cols x 3 rows
SHEET = [
    ("OGG", "DAD", "red headband, fur tunic",
     lambda d, st, cx, cy: draw_character(
         d, st, cx, cy, {"arms": [(-15, 105), (15, 105)],
                         "legs": [(-10, 135), (10, 135)],
                         "expression": "happy"}, scale=0.42)),
    ("MINA", "WIFE", "teal dress + white apron",
     lambda d, st, cx, cy: draw_wife(d, st, cx, cy, scale=0.42)),
    ("LILA", "FRIEND", "lavender tunic, purple sash",
     lambda d, st, cx, cy: draw_girlfriend(d, st, cx, cy, scale=0.42)),
    ("BABA", "FATHER", "brown robe, grey beard, staff",
     lambda d, st, cx, cy: draw_father(d, st, cx, cy, scale=0.42)),
    ("AMMA", "MOTHER", "maroon dress + grey shawl",
     lambda d, st, cx, cy: draw_mother(d, st, cx, cy, scale=0.42)),
    ("BRAM", "FRIEND 1", "tall, blue headband + sash",
     lambda d, st, cx, cy: draw_friend(d, st, cx, cy, scale=0.42,
                                       which=1)),
    ("GUS", "FRIEND 2", "short, green cap + tunic",
     lambda d, st, cx, cy: draw_friend(d, st, cx, cy, scale=0.42,
                                       which=2)),
    ("KIP", "SON", "orange tunic, tiny spear",
     lambda d, st, cx, cy: draw_son(d, st, cx, cy, scale=0.35)),
    ("LULU", "DAUGHTER", "pink dress, pigtails",
     lambda d, st, cx, cy: draw_daughter(d, st, cx, cy, scale=0.35)),
    ("PIP", "BABY", "yellow blanket, in Mina's arms",
     lambda d, st, cx, cy: draw_baby(d, st, cx, cy - 10, scale=0.32)),
    ("MILO", "CAT", "orange collar, pointy ears",
     lambda d, st, cx, cy: draw_cat(d, st, cx, cy + 130, state="sit",
                                    t=0.0, scale=0.9)),
    ("BOBO", "DOG", "red bandana, floppy ears",
     lambda d, st, cx, cy: draw_dog(d, st, cx, cy + 130, state="sit",
                                    t=0.0, scale=1.0)),
]


def _label(d, text, cx, y, style, size=20, bold=True):
    f = _font(size, bold)
    w = d.textlength(text, font=f)
    x = max(4, min(cx - w / 2, W - 4 - w))
    d.text((x, y), text, font=f, fill=style["accent"])


def build_sheet(style, out_path):
    img = Image.new("RGB", (W, H), style["bg"])
    d = ImageDraw.Draw(img)
    ink = style["ink"]
    d.text((40, 28), "THE FAMILY", font=_font(54, True), fill=ink)
    d.text((40, 92), "Character Sheet  —  v5  ·  12 characters",
           font=_font(26, True), fill=style["accent"])
    d.line([(40, 132), (680, 132)], fill=style["box_edge"], width=3)
    cell_w = 180
    import textwrap
    for i, (name, role, outfit, fn) in enumerate(SHEET):
        col, row = i % 4, i // 4
        cx = 90 + col * cell_w
        top = 150 + row * 340
        cy = top + 78
        fn(d, style, cx, cy)
        _label(d, name, cx, top + 246, style, size=20)
        for j, line in enumerate(textwrap.wrap(
                f"{role.lower()} · {outfit}", width=22)):
            _label(d, line, cx, top + 274 + j * 20, style, size=13,
                   bold=False)
    img.save(out_path)
    return out_path


# ------------------------------------------------------------- family clip
ADULTS = [  # (key, x, cy, draw)
    ("baba", 65, 791, lambda d, st, p: draw_father(d, st, 65, 791, p, scale=0.5)),
    ("amma", 148, 799, lambda d, st, p: draw_mother(d, st, 148, 799, p, scale=0.48)),
    ("ogg", 238, 791, None),  # drawn specially (pointing)
    ("mina", 332, 800, None),  # drawn specially (baby in arms)
    ("lila", 425, 799, lambda d, st, p: draw_girlfriend(d, st, 425, 799, p, scale=0.48)),
    ("bram", 515, 776, lambda d, st, p: draw_friend(d, st, 515, 776, p, scale=0.5, which=1)),
    ("gus", 602, 813, lambda d, st, p: draw_friend(d, st, 602, 813, p, scale=0.5, which=2)),
]


def _wave_arms(t, big=False):
    w = math.sin(t * 6) * (28 if big else 18)
    return [(150 + w, 105), (-150 - w, 105)]


def _pose(expr, arms=None, legs=None):
    return {"arms": arms or [(-15, 105), (15, 105)],
            "legs": legs or [(-10, 135), (10, 135)],
            "expression": expr}


def build_clip(style, frames_dir, out_path, workdir):
    dur = 10.0
    os.makedirs(frames_dir, exist_ok=True)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        img = Image.new("RGB", (W, H), style["bg"])
        d = ImageDraw.Draw(img)
        d.text((40, 40), "MEET THE FAMILY!", font=_font(36, True),
               fill=style["accent"])
        d.line([(40, 92), (680, 92)], fill=style["box_edge"], width=2)
        _sun(d, style)
        d.line([(60, GROUND_Y), (660, GROUND_Y)], fill=style["ink"], width=5)

        if t < 2.5:
            beat, caption = "MEET OGG + MINA!", "Ogg points proudly. Mina is not impressed."
            ogg = _pose("happy", arms=[(15, 110), (145, 115)])
            mina = _pose("angry", arms=[(-60, 100), (60, 100)])
            cat_state, cat_x, dog_state, dog_x = "sit", 95, "sit", 640
            fish = None
        elif t < 5.0:
            beat, caption = "MILO STEALS THE FISH!", "The cat grabs it — Bobo gives chase!"
            ogg = _pose("surprised", arms=[(-115, 100), (115, 100)])
            mina = _pose("laugh", arms=[(-60, 100), (60, 100)])
            # cat runs left->right with the fish, dog chases behind
            k = (t - 2.5) / 2.5
            cat_state, cat_x = "walk", 95 + 260 * k
            dog_state, dog_x = "run", 640 - 300 * k
            fish = (cat_x + 30, GROUND_Y - 55)
        elif t < 7.5:
            beat, caption = "FRIENDS ARRIVE!", "Bram and Gus wave — Baba taps his staff."
            ogg = _pose("happy", arms=_wave_arms(t, big=True))
            mina = _pose("happy", arms=_wave_arms(t))
            cat_state, cat_x, dog_state, dog_x = "sit", 355, "sit", 640
            fish = None
        else:
            beat, caption = "THE WHOLE FAMILY!", "Everyone waves — even Bobo begs for the fish."
            ogg = _pose("laugh", arms=_wave_arms(t, big=True))
            mina = _pose("happy", arms=_wave_arms(t))
            cat_state, cat_x, dog_state, dog_x = "scared", 355, "beg", 640
            fish = None

        # --- pets (behind humans) ---
        draw_cat(d, style, cat_x, GROUND_Y, state=cat_state, t=t, scale=0.9)
        draw_dog(d, style, dog_x, GROUND_Y, state=dog_state, t=t, scale=1.0)
        if fish:
            fx, fy = fish
            d.ellipse([fx - 14, fy - 8, fx + 14, fy + 8], fill=style["blue"])
            d.polygon([(fx + 14, fy), (fx + 28, fy - 8), (fx + 28, fy + 8)],
                      fill=style["blue"])

        # --- kids in front row ---
        bob = math.sin(t * 6) * 4
        draw_son(d, style, 175, 847 + bob,
                 {"arms": _wave_arms(t), "legs": [(25, 70), (-25, 70)],
                  "expression": "laugh" if t >= 2.5 else "happy"}, scale=0.35)
        draw_daughter(d, style, 480, 847 + bob,
                      {"arms": _wave_arms(t), "legs": [(25, 70), (-25, 70)],
                       "expression": "happy"}, scale=0.35)

        # --- adults ---
        draw_father(d, style, 65, 791,
                    _pose("determined", arms=[(-15, 100), (15, 100)]),
                    scale=0.5)
        draw_mother(d, style, 148, 799,
                    _pose("happy", arms=_wave_arms(t)), scale=0.48)
        draw_character(d, style, 238, 791, ogg, scale=0.5)
        draw_wife(d, style, 332, 800, mina, scale=0.48)
        # Pip the baby, asleep in Mina's arms
        draw_baby(d, style, 312, 872, scale=0.32, state="sleep")
        draw_girlfriend(d, style, 425, 799,
                        _pose("happy", arms=_wave_arms(t)), scale=0.48)
        draw_friend(d, style, 515, 776,
                    _pose("happy", arms=_wave_arms(t, big=True)),
                    scale=0.5, which=1)
        draw_friend(d, style, 602, 813,
                    _pose("laugh", arms=_wave_arms(t, big=True)),
                    scale=0.5, which=2)

        # beat label + caption, bottom box
        d.rectangle([40, 1030, 680, 1210], fill=style["box_fill"],
                    outline=style["box_edge"], width=3)
        f = _font(44, True)
        w = d.textlength(beat, font=f)
        d.text((360 - w / 2, 1050), beat, font=f, fill=style["ink"])
        f2 = _font(24)
        w2 = d.textlength(caption, font=f2)
        d.text((360 - w2 / 2, 1125), caption, font=f2, fill=style["ink"])
        img.save(os.path.join(frames_dir, f"f{i:04d}.png"))
    seg = os.path.join(workdir, "family_seg.mp4")
    encode_frames(frames_dir, seg, fps=FPS)
    audio, source = make_voice("Meet the whole family! Ogg, Mina, and everyone!",
                               os.path.join(workdir, "family_voice"))
    print(f"[family] voice={source}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", seg, "-i", audio,
                    "-filter_complex", "[1:a]apad[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-t", str(dur), out_path],
                   check=True)
    return out_path, source


def main():
    ap = argparse.ArgumentParser(description="Family showcase (v5)")
    ap.add_argument("--style", default="colorful",
                    choices=["minimal", "colorful", "classic"])
    ap.add_argument("--outdir", default="out")
    args = ap.parse_args()
    style, name = get_style(args.style)
    os.makedirs(args.outdir, exist_ok=True)
    workdir = os.path.join(args.outdir, "work")
    os.makedirs(workdir, exist_ok=True)
    sheet = build_sheet(style, os.path.join(args.outdir,
                                            "character-sheet-v5.png"))
    print(f"[sheet] {sheet}")
    clip, source = build_clip(style, os.path.join(workdir, "family_frames"),
                              os.path.join(args.outdir, "family-showcase.mp4"),
                              workdir)
    print(f"[clip] {clip} ({probe_duration(clip):.2f}s, voice={source})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
