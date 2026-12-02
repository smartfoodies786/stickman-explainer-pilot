"""Whiteboard demo (v6): "I'm Fine" — a husband-wife situation
in story with comedy, drawn marker-on-whiteboard.

Adapted (not copied) from the trending US couple-comedy format:
Stick Ziko's "She Said 'I'm Fine' — He Believed Her" — same
situation + twist, our own words, our own characters (Ogg + Mina),
our own drawings. 3 scenes, ~18-20 s, 720x1280, 24 fps.

Run:  python whiteboard_demo.py [--out out/whiteboard-im-fine.mp4]
Style: --style whiteboard (also works with the other styles).
Voice: narration via voice.make_voice (edge-tts > gTTS > flite >
silent), English, US voice.
"""
import argparse
import math
import os
import sys
import textwrap

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from animate import FPS, GROUND_Y, _board_frame, _font, _hand_font, \
    _word_layout
from cast import draw_wife
from character import draw_character
from render import concat_segments, encode_frames, mux_audio, \
    probe_duration
from sound import mix_full_audio
from styles import W, H, get_style
from voice import make_voice

# (caption, narration, ogg_expr, mina_expr, ogg_arms, mina_arms, gag)
SCENES = [
    ("Are you okay?",
     "Ogg asks his wife if she is okay. She is clearly not okay.",
     "happy", "angry",
     [(-30, 100), (30, 100)], [(-35, 105), (35, 105)], None),
    ("I'm fine.",
     "She says she is fine. Ogg believes her. Big mistake.",
     "happy", "angry",
     [(60, 100), (-30, 95)], [(-35, 105), (35, 105)], None),
    ("It never means fine!",
     "I'm fine never means fine. Ogg learns the hard way.",
     "surprised", "angry",
     [(-160, 100), (160, 100)], [(-35, 105), (35, 105)], "!"),
]


def _pose(expr, arms):
    return {"arms": arms, "legs": [(-12, 135), (12, 135)],
            "expression": expr}


def draw_frame(style, scene_i, t, dur):
    caption, narration, ogg_e, mina_e, ogg_arms, mina_arms, gag = \
        SCENES[scene_i]
    u = t / dur if dur > 0 else 0.0
    img = Image.new("RGB", (W, H), style["bg"])
    d = ImageDraw.Draw(img)
    ink = style["ink"]
    _board_frame(d, style)

    # header, handwriting
    d.text((50, 55), "WHITEBOARD  •  I'M FINE",
           font=_hand_font(44), fill=style["accent"])
    d.line([(50, 100), (670, 100)], fill=style["box_edge"], width=2)

    # caption pops word by word from u=0.10; env styles put it
    # inside the board (board top y=130), plain whiteboard keeps 115
    words = _word_layout(caption, _hand_font(78),
                         y0=190 if style.get("env") else 115)
    for i, (w, x, y) in enumerate(words):
        appear = 0.10 * dur + i * 0.28
        if t >= appear:
            age = t - appear
            pop = 1.0 + 0.45 * max(0.0, 1.0 - age / 0.18)
            col = style["warm"] if w.rstrip(".,!?") in (
                "fine.", "fine!", "never") else ink
            d.text((x, y - 6 * (pop - 1.0)), w,
                   font=_hand_font(int(78 * pop)), fill=col)

    # ground + the couple (walk-in first 0.5 s, then the beat)
    d.line([(60, GROUND_Y), (660, GROUND_Y)], fill=ink, width=5)
    k = min(1.0, t / 0.5)
    walk = 1.0 - k
    ogg_x = 240 - 90 * walk
    mina_x = 490 + 90 * walk
    bob = 0 if k >= 1 else -abs(math.sin(t * 12)) * 8
    draw_character(d, style, ogg_x, 640 + bob,
                   _pose(ogg_e, ogg_arms), scale=1.0)
    draw_wife(d, style, mina_x, 640 + bob,
              _pose(mina_e, mina_arms), scale=0.9)

    # scene 2: Ogg nods along, believing her (no floating doodle —
    # the first pass drew a thumbs-up that read as a red keyhole
    # floating in mid-air); scene 3: big "!"
    if gag and u > 0.45:
        d.text((330, 420), "!", font=_hand_font(150), fill=style["warm"])
        # red marker underline under the caption
        d.line([(60, 265), (660, 265)], fill=style["warm"], width=5)

    # narration box (bottom), handwriting
    d.rectangle([40, 1030, 680, 1210], fill=style["box_fill"],
                outline=style["box_edge"], width=3)
    lines = textwrap.wrap(narration, width=30)
    y = 1048
    for line in lines[:3]:
        d.text((65, y), line, font=_hand_font(46), fill=ink)
        y += 52
    return img


def main():
    ap = argparse.ArgumentParser(description="Whiteboard demo: I'm Fine")
    ap.add_argument("--out", default="out/whiteboard-im-fine.mp4")
    ap.add_argument("--workdir", default="out/work-whiteboard")
    ap.add_argument("--style", default="whiteboard",
                    help="default whiteboard; other styles also work")
    args = ap.parse_args()
    style, style_name = get_style(args.style)
    os.makedirs(args.workdir, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)

    # voice first — scene durations come from the real audio
    voice_files, durations, starts = [], [], []
    total = 0.0
    for i, (_, narration, *_) in enumerate(SCENES, 1):
        audio, src = make_voice(narration,
                                os.path.join(args.workdir, f"wb{i}"))
        dur = probe_duration(audio)
        voice_files.append(audio)
        durations.append(dur)
        starts.append(total)
        total += dur
        print(f"[scene {i}] voice={src} dur={dur:.1f}s")

    seg_files = []
    for i, dur in enumerate(durations):
        fdir = os.path.join(args.workdir, f"frames_s{i + 1}")
        os.makedirs(fdir, exist_ok=True)
        n = max(1, int(round(dur * FPS)))
        for j in range(n):
            frame = draw_frame(style, i, j / FPS, dur)
            frame.save(os.path.join(fdir, f"f{j:04d}.png"))
        seg = os.path.join(args.workdir, f"seg{i + 1}.mp4")
        encode_frames(fdir, seg, fps=FPS)
        seg_files.append(seg)
        print(f"[render] scene {i + 1}: {n} frames ({dur:.1f}s) -> {seg}")

    silent = os.path.join(args.workdir, "silent.mp4")
    concat_segments(seg_files, args.workdir, silent)
    audio_mix = os.path.join(args.workdir, "mix.m4a")
    mix_full_audio(voice_files, starts, total, args.workdir, audio_mix,
                   with_bgm=False)
    mux_audio(silent, audio_mix, args.out)
    print(f"[done] {args.out} ({total:.1f}s, 3 scenes, "
          f"style={style_name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
