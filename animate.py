"""Animated scene renderer (v2).

Every frame is drawn from code at 24 fps — no slideshow. Each action
has a pose timeline (walk-in, then the action's own beats), the camera
slow-zooms, the caption pops in word by word, and props react
(fire flickers, "z"s float, spear thrusts).

Taken from the Stickman Video Director skill's Code Engine ideas:
one fixed character (character.py), semantic single-line captions,
meaningful picture change within the first 2.5 s of every scene
(the walk-in / pose change starts immediately), and local
hand/head/prop motion rather than whole-image zooms alone.
"""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

from character import CHARACTER, draw_character, hand_pos
from styles import W, H

FPS = 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GROUND_Y = 980


def _font(size, bold=False):
    try:
        return ImageFont.truetype(FONT_B if bold else FONT, max(8, int(size)))
    except OSError:
        return ImageFont.load_default()


def _lerp(a, b, t):
    return a + (b - a) * t


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _pt(cx, cy, angle_deg, length):
    a = math.radians(angle_deg)
    return (cx + length * math.sin(a), cy - length * math.cos(a))


# ---------------------------------------------------------------- props
def _ground(d, style):
    d.line([(60, GROUND_Y), (660, GROUND_Y)], fill=style["ink"], width=5)


def _sun(d, style, x=610, y=420):
    c = style["sun"]
    d.ellipse([x - 55, y - 55, x + 55, y + 55], outline=c, width=6)
    for a in range(0, 360, 45):
        d.line([_pt(x, y, a, 70), _pt(x, y, a, 95)], fill=c, width=5)


def _moon(d, style, x=610, y=420):
    c = style["moon"]
    d.ellipse([x - 50, y - 50, x + 50, y + 50], outline=c, width=6)
    d.ellipse([x - 18, y - 32, x + 32, y + 18],
              fill=style["bg"], outline=style["bg"])


def _stars(d, style, t):
    import random
    rnd = random.Random(7)  # fixed sky, twinkle by time
    for _ in range(14):
        x = rnd.randint(70, 660)
        y = rnd.randint(240, 420)
        r = 2 + (1 if (t * 2 + x) % 3 < 1.5 else 0)
        d.ellipse([x - r, y - r, x + r, y + r], fill=style["ink"])


def _fire(d, style, x, y, t):
    flick = 1.0 + 0.15 * math.sin(t * 9) + 0.08 * math.sin(t * 23)
    c1, c2 = style["fire"]
    for pts, col in (
            ([(x - 70, y), (x, y - 130 * flick), (x + 70, y)], c1),
            ([(x - 40, y), (x, y - 80 * flick), (x + 40, y)], c2)):
        d.polygon(pts, fill=col, outline=style["accent"])
    d.line([(x - 90, y), (x + 90, y)], fill=style["ink"], width=5)


def _spear(d, style, hand):
    d.line([(hand[0] - 30, hand[1] + 90), (hand[0] + 30, hand[1] - 110)],
           fill=style["ink"], width=6)
    d.polygon([(hand[0] + 30, hand[1] - 110), (hand[0] + 12, hand[1] - 78),
               (hand[0] + 48, hand[1] - 78)], fill=style["ink"])


def _bush(d, style, x, y, picked=0):
    d.ellipse([x - 45, y - 20, x + 45, y + 20],
              outline=style["green"], width=5)
    for i, bx in enumerate((-25, 0, 25)):
        if i < picked:
            continue  # already picked
        d.ellipse([x + bx - 10, y - 32, x + bx + 10, y - 12],
                  fill=style["warm"])


# ------------------------------------------------------- pose timelines
def _walk_phase(u, t, walk_end=0.18):
    """Shared walk-in: x 90 -> 360, legs/arms swing, head bob.
    Returns (cx, cy, arms, legs) or None if past the walk phase."""
    if u >= walk_end:
        return None
    k = _smooth(u / walk_end)
    cx = _lerp(90, 360, k)
    step = math.sin(t * 12)
    arms = [(-38 * step, 95), (38 * step, 95)]
    legs = [(32 * step, 130), (-32 * step, 130)]
    return cx, 640 - abs(step) * 8, arms, legs


def pose_for(action, u, t):
    """Return dict: cx, cy, arms, legs, eye, mouth, tilt, extras.
    u = scene progress 0..1, t = seconds into scene."""
    walk = _walk_phase(u, t)
    if walk is not None and action != "sleep":
        cx, cy, arms, legs = walk
        return {"cx": cx, "cy": cy, "arms": arms, "legs": legs,
                "eye": "normal", "mouth": "smile", "tilt": 0.0, "extras": {}}

    if action == "wake":
        if u < 0.40:  # stretch (arms up but clear of the head:
            # 155deg put the hands inside the head circle)
            k = _smooth((u - 0.18) / 0.22)
            return {"cx": 360, "cy": 640 - 22 * math.sin(k * math.pi),
                    "arms": [(_lerp(-10, -130, k), 95), (_lerp(10, 130, k), 95)],
                    "legs": [(-12, 130), (12, 130)],
                    "eye": "sleepy", "mouth": "flat", "tilt": 0.0, "extras": {}}
        if u < 0.58:  # confused shrug + "?"
            k = _smooth((u - 0.40) / 0.18)
            return {"cx": 360, "cy": 640,
                    "arms": [(_lerp(-130, -115, k), 95), (_lerp(130, 115, k), 95)],
                    "legs": [(-12, 130), (12, 130)],
                    "eye": "wide", "mouth": "o",
                    "tilt": 14 * math.sin(k * math.pi),
                    "extras": {"question": k > 0.3}}
        k = _smooth((u - 0.58) / 0.15)  # point up-right at the question
        return {"cx": 360, "cy": 640,
                "arms": [(_lerp(-130, 15, k), 95), (_lerp(130, 145, k), 115)],
                "legs": [(-12, 130), (12, 130)],
                "eye": "wide", "mouth": "o", "tilt": 6.0,
                "extras": {"point": True}}

    if action == "hunt":
        if u < 0.55:  # stalk: slow crouched walk, spear low
            step = math.sin(t * 6)
            return {"cx": 360, "cy": 655,
                    "arms": [(55, 110), (85, 100)],
                    "legs": [(18 * step, 130), (-18 * step, 130)],
                    "eye": "normal", "mouth": "flat", "tilt": 0.0,
                    "extras": {"spear_arm": 55}}
        if u < 0.70:  # thrust
            k = _smooth((u - 0.55) / 0.15)
            return {"cx": 360, "cy": 650,
                    "arms": [(_lerp(55, 105, k), 110), (85, 100)],
                    "legs": [(_lerp(10, 45, k), 130), (_lerp(-10, -30, k), 130)],
                    "eye": "wide", "mouth": "o", "tilt": 0.0,
                    "extras": {"spear_arm": _lerp(55, 105, k)}}
        # triumph: spear raised high
        bob = math.sin(t * 4) * 4
        return {"cx": 360, "cy": 640 + bob,
                "arms": [(-170, 115), (70, 95)],
                "legs": [(-12, 130), (12, 130)],
                "eye": "normal", "mouth": "smile", "tilt": 0.0,
                "extras": {"spear_arm": -170}}

    if action == "gather":
        if u < 0.55:  # bend and pick berries, one by one — step up
            # close to the bush so the hand genuinely touches it
            k = (u - 0.18) / 0.37
            bob = math.sin(t * 5) * 5
            return {"cx": _lerp(360, 470, _smooth(k)), "cy": 700 + bob,
                    "arms": [(55, 120), (-10, 100)],
                    "legs": [(-35, 100), (35, 100)],
                    "eye": "normal", "mouth": "smile", "tilt": 0.0,
                    "extras": {"picked": min(2, int(k * 3))}}
        # stand, hold berries up
        k = _smooth((u - 0.55) / 0.15)
        return {"cx": 360, "cy": 640,
                "arms": [(_lerp(-25, -150, k), 100), (_lerp(25, 150, k), 100)],
                "legs": [(-12, 130), (12, 130)],
                "eye": "normal", "mouth": "smile", "tilt": 0.0,
                "extras": {"picked": 3, "held_up": True}}

    if action == "fire":
        if u < 0.35:  # sit down by the fire: torso drops, legs fold
            # forward toward the fire (a wide standing stance does
            # not read as sitting)
            k = _smooth((u - 0.18) / 0.17)
            return {"cx": 300, "cy": _lerp(640, 760, k),
                    "arms": [(_lerp(-10, 70, k), 100), (_lerp(10, 20, k), 95)],
                    "legs": [(_lerp(-12, 80, k), _lerp(130, 90, k)),
                             (_lerp(12, 100, k), _lerp(130, 90, k))],
                    "eye": "normal", "mouth": "smile", "tilt": 0.0, "extras": {}}
        # warm hands toward the fire, look up at the stars now and then
        look = math.sin(t * 1.2) > 0.6
        sway = math.sin(t * 3) * 4
        return {"cx": 300, "cy": 760,
                "arms": [(70 + sway, 100), (20 - sway, 95)],
                "legs": [(80, 90), (100, 90)],
                "eye": "wide" if look else "normal",
                "mouth": "smile", "tilt": 8.0 if look else 0.0,
                "extras": {}}

    if action == "sleep":
        # lying figure the whole scene; breathing + floating "z"s
        breathe = math.sin(t * 2.0) * 3
        return {"cx": 0, "cy": 0, "arms": [], "legs": [],
                "eye": "normal", "mouth": "smile", "tilt": 0.0,
                "extras": {"lying": True, "breathe": breathe}}

    # generic: walk-in done, talk with one gesturing arm
    wave = math.sin(t * 4)
    return {"cx": 360, "cy": 640,
            "arms": [(30 + 25 * wave, 100), (-150 if wave > 0 else -30, 95)],
            "legs": [(-12, 130), (12, 130)],
            "eye": "normal", "mouth": "smile", "tilt": 0.0, "extras": {}}


# ------------------------------------------------------------- captions
def _word_layout(text, font, max_w=620, x0=50, y0=115, line_h=72):
    """Pre-compute (word, x, y) for word-by-word pop-in."""
    words, lines, cur, y = text.split(), [], [], y0
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for w in words:
        trial = cur + [w]
        width = sum(tmp.textlength(x + " ", font=font) for x in trial)
        if width > max_w and cur:
            lines.append((cur, y))
            y += line_h
            cur = [w]
        else:
            cur = trial
    if cur:
        lines.append((cur, y))
    out = []
    for line_words, ly in lines:
        x = x0
        for w in line_words:
            out.append((w, x, ly))
            x += tmp.textlength(w + " ", font=font)
    return out


class SceneRenderer:
    """Renders one scene's frames for a given style."""

    def __init__(self, scene, style, index, total, dur):
        self.scene = scene
        self.style = style
        self.index = index
        self.total = total
        self.dur = dur
        self.action = scene.get("action", "walk")
        # caption pops: scene 1 starts popping when pointing (u=0.58),
        # other scenes from u=0.10 — heading readable most of the scene.
        self.pop_start = 0.58 if self.action == "wake" else 0.10
        self.words = _word_layout(scene.get("caption", ""),
                                  _font(54, True))

    def draw_frame(self, t):
        style = self.style
        u = t / self.dur if self.dur > 0 else 0.0
        img = Image.new("RGB", (W, H), style["bg"])
        d = ImageDraw.Draw(img)
        ink = style["ink"]

        if style["grid"]:
            for gx in range(0, W, 64):
                d.line([(gx, 0), (gx, H)], fill=(200, 205, 210), width=1)
            for gy in range(0, H, 64):
                d.line([(0, gy), (W, gy)], fill=(200, 205, 210), width=1)

        # header
        d.text((50, 55), f"SCENE {self.index} / {self.total}",
               font=_font(30, True), fill=style["accent"])
        d.line([(50, 100), (670, 100)], fill=style["box_edge"], width=2)

        # caption words pop in, one every 0.28s from pop_start
        pop_t0 = self.pop_start * self.dur
        for i, (w, x, y) in enumerate(self.words):
            appear = pop_t0 + i * 0.28
            if t >= appear:
                age = t - appear
                pop = 1.0 + 0.45 * max(0.0, 1.0 - age / 0.18)
                col = style["warm"] if w.rstrip(".,!?") in (
                    "survival.", "meal.", "family.", "stories.", "tomorrow.") \
                    else ink
                d.text((x, y - 6 * (pop - 1.0)), w,
                       font=_font(int(54 * pop), True), fill=col)

        # set dressing + figure
        _ground(d, style)
        pose = pose_for(self.action, u, t)
        ex = pose["extras"]
        if self.action in ("wake", "hunt", "gather"):
            _sun(d, style)
        elif self.action in ("fire", "sleep"):
            _moon(d, style)
            if self.action == "sleep":
                _stars(d, style, t)
        else:
            _sun(d, style)

        if ex.get("lying"):
            self._draw_lying(d, style, ex["breathe"], t)
        else:
            sh, hip = draw_character(d, style, pose["cx"], pose["cy"],
                                     {"arms": pose["arms"], "legs": pose["legs"],
                                      "eye": pose["eye"], "mouth": pose["mouth"],
                                      "tilt": pose["tilt"]})
            if "spear_arm" in ex:
                hand = hand_pos(pose["cx"], pose["cy"], ex["spear_arm"], 110)
                _spear(d, style, hand)
            if self.action == "gather":
                _bush(d, style, 540, 900, picked=ex.get("picked", 0))
                if ex.get("held_up"):
                    # berries held above head in both hands
                    for hx in (pose["cx"] - 60, pose["cx"] + 60):
                        d.ellipse([hx - 12, pose["cy"] - 130,
                                   hx + 12, pose["cy"] - 106],
                                  fill=style["warm"])
            if self.action == "fire":
                _fire(d, style, 520, GROUND_Y, t)
            if ex.get("question"):
                d.text((470, 480), "?", font=_font(90, True),
                       fill=style["warm"])
            if ex.get("point"):
                hand = hand_pos(pose["cx"], pose["cy"], 145, 115)
                d.ellipse([hand[0] - 8, hand[1] - 8, hand[0] + 8, hand[1] + 8],
                          fill=style["warm"])

        # narration caption box (bottom) — readable, no overlap: the
        # figure's feet end at y~980, the box starts at 1030.
        box_top = 1030
        d.rectangle([40, box_top, 680, 1210], fill=style["box_fill"],
                    outline=style["box_edge"], width=3)
        lines = textwrap.wrap(self.scene.get("narration", ""), width=34)
        y = box_top + 18
        for line in lines[:3]:
            d.text((65, y), line, font=_font(32), fill=ink)
            y += 42

        # slow camera zoom 1.00 -> 1.06 across the scene
        z = 1.0 + 0.06 * u
        cw, ch = int(W / z), int(H / z)
        x0, y0 = (W - cw) // 2, (H - ch) // 2
        return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H),
                                                           Image.LANCZOS)

    def _draw_lying(self, d, style, breathe, t):
        ink = style["ink"]
        lw = style["lw"]
        y0 = 880 + breathe
        # head (circle, same radius as the standing figure)
        hr = CHARACTER["head_r"]
        d.ellipse([150, y0 - hr, 150 + 2 * hr, y0 + hr], outline=ink, width=lw)
        # closed eye + headband
        d.line([(175, y0 - 10), (195, y0 - 10)], fill=ink, width=4)
        d.line([(155, y0 - 18), (245, y0 - 18)], fill=style["headband"],
               width=8)
        # body line, legs bent
        d.line([(250, y0), (480, y0)], fill=ink, width=lw)
        d.line([(480, y0), (560, y0 - 40)], fill=ink, width=lw)
        d.line([(480, y0), (560, y0 + 40)], fill=ink, width=lw)
        d.line([(250, y0), (300, y0 - 40)], fill=ink, width=lw)
        # floating "z"s rise and fade with time
        for i in range(3):
            phase = (t * 0.5 + i * 0.33) % 1.0
            zy = 800 - phase * 120
            size = int(36 + phase * 30)
            d.text((480 + i * 30, zy), "z", font=_font(size, True),
                   fill=style["accent"])


def render_scene_frames(scene, style, index, total, dur, frames_dir):
    """Render all frames of one scene. Returns list of frame paths."""
    os.makedirs(frames_dir, exist_ok=True)
    renderer = SceneRenderer(scene, style, index, total, dur)
    n = max(1, int(round(dur * FPS)))
    paths = []
    for i in range(n):
        frame = renderer.draw_frame(i / FPS)
        path = os.path.join(frames_dir, f"f{i:04d}.png")
        frame.save(path)
        paths.append(path)
    return paths
