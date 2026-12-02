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
# Handwriting font for the whiteboard style (Caveat, OFL — bundled
# in assets/fonts so the demo renders the same everywhere).
HAND_FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "assets", "fonts", "Caveat.ttf")
GROUND_Y = 980


def _font(size, bold=False):
    try:
        return ImageFont.truetype(FONT_B if bold else FONT, max(8, int(size)))
    except OSError:
        return ImageFont.load_default()


def _hand_font(size):
    """Caveat handwriting font (whiteboard style); DejaVu if missing.
    Caveat runs small, so sizes are bumped ~1.35x by callers."""
    try:
        return ImageFont.truetype(HAND_FONT, max(8, int(size)))
    except OSError:
        return _font(size, bold=True)


def _lerp_color(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def _draw_env(d, style):
    """v7 environment for the whiteboard styles: the board hangs on
    a coloured wall (warm cream / soft sage gradient) above a wooden
    desk — no flat white void. Board: white panel (36,130)-(684,1000)
    with a soft shadow; header sits on the wall above it (y~55),
    narration box sits on the desk below it (y 1030+). A small wall
    clock decorates the top-right of the wall; markers + eraser lie
    on the desk edge just above the narration box."""
    # wall gradient, top -> board bottom
    top, bot = style["wall_top"], style["wall_bottom"]
    for y in range(0, 1001):
        d.line([(0, y), (W, y)], fill=_lerp_color(top, bot, y / 1000))
    # wooden desk band, board bottom -> bottom of frame
    desk, dark = style["desk"], style["desk_dark"]
    d.rectangle([0, 1000, W, H], fill=desk)
    for py in (1060, 1140, 1220):
        d.line([(0, py), (W, py)], fill=dark, width=3)
    # board shadow + white panel + aluminium frame
    d.rectangle([44, 138, 692, 1008], fill=style["shadow"])
    d.rectangle([36, 130, 684, 1000], fill=style["board_bg"],
                outline=(150, 150, 150), width=6)
    # wall clock, top-right on the wall (clear of the header text)
    cx, cy, r = 622, 68, 27
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=(120, 90, 60), width=4)
    d.line([(cx, cy), (cx, cy - 16)], fill=(60, 60, 60), width=3)
    d.line([(cx, cy), (cx + 12, cy + 6)], fill=(60, 60, 60), width=3)
    # marker tray on the desk edge, above the narration box
    d.line([(60, 1018), (660, 1018)], fill=dark, width=3)
    for mx, col in ((110, (210, 40, 40)), (190, (30, 90, 200))):
        d.rounded_rectangle([mx, 1020, mx + 62, 1030], radius=5, fill=col)
    d.rounded_rectangle([560, 1020, 620, 1030], radius=5,
                        fill=(90, 90, 90))  # eraser


def _board_frame(d, style):
    """Whiteboard frame, drawn inset so the slow camera zoom (which
    crops ~3% at the edges) never cuts it off: aluminium border +
    a marker tray with a red and a blue marker at the bottom.
    Env styles (v7) get the full wall + desk environment instead."""
    if style.get("env"):
        _draw_env(d, style)
        return
    frame = (150, 150, 150)
    d.rectangle([24, 24, W - 24, H - 24], outline=frame, width=8)
    # marker tray (above the narration box, inside the frame)
    d.line([(60, 1008), (660, 1008)], fill=frame, width=4)
    for mx, col in ((110, (210, 40, 40)), (190, (30, 90, 200))):
        d.rounded_rectangle([mx, 1014, mx + 62, 1026], radius=5, fill=col)
    d.rounded_rectangle([560, 1014, 620, 1026], radius=5,
                        fill=(90, 90, 90))  # eraser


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
    # two overlapping crowns so it reads as a bush, not a ring
    d.ellipse([x - 45, y - 20, x + 45, y + 20],
              outline=style["green"], width=5)
    d.ellipse([x - 30, y - 38, x + 55, y + 8],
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
        # v3: the hunt has PREY — a stick rabbit hopping ahead and a
        # stick lion walking in the distance. No gore: the joke is
        # the chase and the funny miss, never a kill.
        if 0.30 <= u < 0.42:  # GAG 1 (v3): Ogg trips over a root
            # mid-stalk — arms flail, big "!" — then he recovers
            k = _smooth((u - 0.30) / 0.12)
            return {"cx": 360 + 30 * k, "cy": 655 + 18 * math.sin(k * math.pi),
                    "arms": [(-160, 100), (160, 100)],
                    "legs": [(45, 130), (-50, 130)],
                    "eye": "wide", "mouth": "o", "tilt": 0.0,
                    # no spear_arm here: he DROPS the spear when he
                    # trips (v2's spear crossed his face in this pose)
                    "extras": {"gag": True,
                               "rabbit": True, "rabbit_x": 520,
                               "lion": True, "lion_x": 630}}
        if u < 0.55:  # stalk — v3 Mimzo Motion gag: Ogg sneaks in
            # with a WEIRD wobbly walk (high knees, wide arm swings)
            # and the animals react scared, no words needed: the
            # rabbit hops away fast, the lion watches wide-eyed
            step = math.sin(t * 7)
            return {"cx": 360, "cy": 655 - abs(step) * 10,
                    "arms": [(-70 * step, 110), (70 * step, 100)],
                    "legs": [(50 * step, 130), (-45 * step, 130)],
                    "eye": "normal", "mouth": "flat",
                    "tilt": 8 * math.sin(t * 6),
                    "extras": {"spear_arm": 55, "rabbit": True,
                               "rabbit_x": 520 + u * 90,
                               "rabbit_scared": True,
                               "lion": True, "lion_x": 635 - u * 30,
                               "lion_scared": True}}
        if u < 0.70:  # thrust — and the rabbit dashes off, too fast
            k = _smooth((u - 0.55) / 0.15)
            return {"cx": 360, "cy": 650,
                    "arms": [(_lerp(55, 105, k), 110), (85, 100)],
                    "legs": [(_lerp(10, 45, k), 130), (_lerp(-10, -30, k), 130)],
                    "eye": "wide", "mouth": "o", "tilt": 0.0,
                    "extras": {"spear_arm": _lerp(55, 105, k),
                               "rabbit": True,
                               "rabbit_x": 540 + k * 60, "rabbit_dash": True}}
        # the funny miss: spear in the dirt, rabbit sitting far right
        # nibbling like nothing happened — Ogg shrugs at the camera
        return {"cx": 360, "cy": 640,
                "arms": [(-115, 95), (115, 95)],
                "legs": [(-12, 130), (12, 130)],
                "eye": "wide", "mouth": "o", "tilt": 10.0,
                "extras": {"spear_arm": 115, "rabbit": True,
                           "rabbit_x": 650, "rabbit_sit": True,
                           "question": True}}

    if action == "gather":
        if u < 0.55:  # bend and pick berries, one by one — step up
            # close to the bush so the hand genuinely touches it
            k = (u - 0.18) / 0.37
            bob = math.sin(t * 5) * 5
            # GAG 2 (v3): from u=0.40 a little kid sneaks in from the
            # right, steals one berry and runs off with it.
            steal = max(0.0, (u - 0.40) / 0.15)
            return {"cx": _lerp(360, 470, _smooth(k)), "cy": 700 + bob,
                    "arms": [(55, 120), (-10, 100)],
                    "legs": [(-35, 100), (35, 100)],
                    "eye": "normal", "mouth": "smile", "tilt": 0.0,
                    "extras": {"picked": min(2, int(k * 3)),
                               "steal": steal}}
        # stand, hold berries up
        k = _smooth((u - 0.55) / 0.15)
        return {"cx": 360, "cy": 640,
                "arms": [(_lerp(-25, -150, k), 100), (_lerp(25, 150, k), 100)],
                "legs": [(-12, 130), (12, 130)],
                "eye": "normal", "mouth": "smile", "tilt": 0.0,
                "extras": {"picked": 3, "held_up": True}}

    if action == "kids":
        # v3: the family scene. Mum (drawn in _draw_family) carries the
        # baby in a sling; Ogg watches the little kid; the kid plays,
        # tries to hunt with a tiny spear, trips — then pops up with
        # a tiny fish. All family-friendly, no graphic detail.
        if u < 0.45:  # kid plays with a stick, wobbling; mum watches
            wob = math.sin(t * 6) * 6
            return {"cx": 360, "cy": 640,
                    "arms": [(-60, 100), (60, 100)],
                    "legs": [(-12, 130), (12, 130)],
                    "eye": "normal", "mouth": "smile", "tilt": 0.0,
                    "extras": {"mom": True, "kid_play": True,
                               "kid_x": 200 + wob}}
        if u < 0.68:  # GAG 3 (v3): the kid trips over his own tiny
            # spear — legs in the air, big "!" — Ogg's eyes go wide
            k = _smooth((u - 0.45) / 0.23)
            return {"cx": 360, "cy": 640,
                    "arms": [(-150, 100), (150, 100)],
                    "legs": [(-12, 130), (12, 130)],
                    "eye": "wide", "mouth": "o", "tilt": 0.0,
                    "extras": {"mom": True, "kid_trip": k, "gag": True}}
        # the kid pops up, tiny fish held high — "GOT ONE!"
        bob = math.sin(t * 4) * 4
        return {"cx": 360, "cy": 640 + bob,
                "arms": [(-150, 100), (150, 100)],
                "legs": [(-12, 130), (12, 130)],
                "eye": "normal", "mouth": "laugh", "tilt": 0.0,
                "extras": {"mom": True, "kid_fish": True}}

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
        cap_font = _hand_font(74) if style.get("hand_font") \
            else _font(54, True)
        # env styles: the board starts at y=130, so captions move
        # inside the board (y0=190); plain whiteboard keeps y0=115.
        cap_y0 = 190 if style.get("env") else 115
        self.words = _word_layout(scene.get("caption", ""), cap_font,
                                  y0=cap_y0)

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

        # header (handwriting on the whiteboard)
        if style.get("whiteboard"):
            _board_frame(d, style)
        hdr_font = _hand_font(44) if style.get("hand_font") \
            else _font(30, True)
        d.text((50, 55), f"SCENE {self.index} / {self.total}",
               font=hdr_font, fill=style["accent"])
        d.line([(50, 100), (670, 100)], fill=style["box_edge"], width=2)

        # caption words pop in, one every 0.28s from pop_start
        pop_t0 = self.pop_start * self.dur
        for i, (w, x, y) in enumerate(self.words):
            appear = pop_t0 + i * 0.28
            if t >= appear:
                age = t - appear
                pop = 1.0 + 0.45 * max(0.0, 1.0 - age / 0.18)
                col = style["warm"] if w.rstrip(".,!?") in (
                    "survival.", "meal.", "family.", "stories.", "tomorrow.",
                    "falling", "over!", "fish!", "one!") \
                    else ink
                cap = _hand_font(int(74 * pop)) if style.get("hand_font") \
                    else _font(int(54 * pop), True)
                d.text((x, y - 6 * (pop - 1.0)), w, font=cap, fill=col)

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
            if ex.get("gag") and self.action != "kids":
                # trip gag: big "!" pops beside Ogg (kids scene draws
                # its own "!" next to the kid instead)
                d.text((470, 470), "!", font=_font(110, True),
                       fill=style["warm"])
            if self.action == "hunt":
                # v3: prey animals — lion in the distance (stalk only),
                # rabbit hopping / dashing / sitting ahead of Ogg.
                # Mimzo gag: during the weird walk both animals react
                # scared (rabbit hops faster, ears back; lion wide-eyed)
                if ex.get("lion"):
                    self._draw_lion(d, style, ex["lion_x"], t,
                                    scared=ex.get("lion_scared", False))
                if ex.get("rabbit"):
                    self._draw_rabbit(d, style, ex["rabbit_x"], t,
                                      dash=ex.get("rabbit_dash", False),
                                      sit=ex.get("rabbit_sit", False),
                                      scared=ex.get("rabbit_scared", False))
            if self.action == "gather" and ex.get("steal", 0) > 0:
                self._draw_steal_kid(d, style, ex["steal"])
            if self.action == "kids":
                self._draw_family(d, style, pose, ex, t)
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
        narr_font = _hand_font(44) if style.get("hand_font") else _font(32)
        for line in lines[:3]:
            d.text((65, y), line, font=narr_font, fill=ink)
            y += 52 if style.get("hand_font") else 42

        # slow camera zoom 1.00 -> 1.06 across the scene
        z = 1.0 + 0.06 * u
        cw, ch = int(W / z), int(H / z)
        x0, y0 = (W - cw) // 2, (H - ch) // 2
        return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H),
                                                           Image.LANCZOS)

    def _draw_rabbit(self, d, style, x, t, dash=False, sit=False,
                     scared=False):
        """v3 prey 1: a stick rabbit — long ears, hopping body. It hops
        ahead while Ogg stalks, dashes off on the thrust, and sits
        far right nibbling after the funny miss. Scared (Mimzo gag):
        bigger hops, ears pinned back."""
        ink = style["ink"]
        hop = 0 if sit else -abs(math.sin(t * (11 if dash else 10))) \
            * (24 if scared else 16)
        hx, hy = x, 905 + hop
        # ears (wiggle when sitting; pinned back when scared)
        wig = math.sin(t * 5) * 6 if sit else 0
        back = 12 if scared else 0
        d.line([(hx - 8, hy - 16), (hx - 14 + wig + back, hy - 56)],
               fill=ink, width=5)
        d.line([(hx + 8, hy - 16), (hx + 16 + wig + back, hy - 58)],
               fill=ink, width=5)
        # head + eye
        d.ellipse([hx - 20, hy - 20, hx + 20, hy + 20], outline=ink, width=5)
        d.ellipse([hx + 6, hy - 6, hx + 12, hy], fill=ink)
        # body, legs, tail — a hopping diagonal, or a sitting loaf
        if sit:
            d.line([(hx, hy + 18), (hx - 30, hy + 55)], fill=ink, width=5)
            d.line([(hx - 30, hy + 55), (hx - 5, hy + 75)], fill=ink, width=5)
            d.ellipse([hx - 42, hy + 38, hx - 28, hy + 52], fill=ink)
        else:
            d.line([(hx, hy + 18), (hx - 35, hy + 58)], fill=ink, width=5)
            d.line([(hx - 35, hy + 58), (hx - 12, hy + 75)], fill=ink, width=5)
            d.line([(hx - 18, hy + 55), (hx - 2, hy + 75)], fill=ink, width=5)
            d.ellipse([hx - 46, hy + 42, hx - 34, hy + 54], fill=ink)

    def _draw_lion(self, d, style, x, t, scared=False):
        """v3 prey 2 (background): a stick lion strolling in the
        distance, facing left toward Ogg — mane, walking legs, tail
        with a tuft. Too big to hunt; Ogg wisely ignores it.
        Drawn at 0.75 scale so the whole animal fits in frame —
        the first pass ran off the right edge. Scared (Mimzo gag):
        the eye goes wide instead of a dot."""
        ink = style["ink"]
        s = 0.75
        hx, hy = x, 852
        # mane: short lines radiating round the head
        for a in range(0, 360, 45):
            px, py = _pt(hx, hy, a, 46 * s)
            qx, qy = _pt(hx, hy, a, 62 * s)
            d.line([(px, py), (qx, qy)], fill=ink, width=5)
        d.ellipse([hx - 32 * s, hy - 32 * s, hx + 32 * s, hy + 32 * s],
                  outline=ink, width=5)
        if scared:  # wide eye
            d.ellipse([hx - 18 * s, hy - 12 * s, hx - 6 * s, hy],
                      outline=ink, width=3)
            d.ellipse([hx - 14 * s, hy - 8 * s, hx - 10 * s, hy - 4 * s],
                      fill=ink)
        else:
            d.ellipse([hx - 14 * s, hy - 8 * s, hx - 8 * s, hy - 2 * s],
                      fill=ink)  # eye
        d.ellipse([hx - 32 * s, hy + 8 * s, hx - 20 * s, hy + 20 * s],
                  fill=ink)  # nose
        # body + walking legs (opposite pairs step)
        d.line([(hx + 20 * s, hy + 28 * s), (hx + 92 * s, hy + 42 * s)],
               fill=ink, width=6)
        for i, lx in enumerate((hx + 30 * s, hx + 55 * s,
                                hx + 72 * s, hx + 90 * s)):
            step = math.sin(t * 4 + (i % 2) * math.pi) * 12
            d.line([(lx, hy + 36 * s), (lx + step, 980)], fill=ink, width=5)
        # tail up with a tuft
        d.line([(hx + 92 * s, hy + 42 * s), (hx + 112 * s, hy - 2 * s)],
               fill=ink, width=5)
        d.ellipse([hx + 102 * s, hy - 14 * s, hx + 122 * s, hy + 6 * s],
                  fill=ink)

    def _draw_steal_kid(self, d, style, steal):
        """GAG 2 (v3): a little kid (half-size Ogg) sneaks in from the
        right, grabs a berry from the bush and runs off with it."""
        kx = 620 + steal * 55
        draw_character(d, style, kx, 812,
                       {"arms": [(-80, 50), (-20, 50)],
                        "legs": [(30, 65), (-30, 65)],
                        "eye": "wide", "mouth": "smile", "tilt": 0.0},
                       scale=0.5)
        # the stolen berry, in the kid's reaching hand
        hand = hand_pos(kx, 812, -80, 50, scale=0.5)
        d.ellipse([hand[0] - 10, hand[1] - 10, hand[0] + 10, hand[1] + 10],
                  fill=style["warm"])

    def _draw_family(self, d, style, pose, ex, t):
        """v3 kids scene: mum with baby in a sling + the little kid.
        Mum stands right (cx 545), kid plays/trips/triumphs left."""
        ink = style["ink"]
        # --- mum (0.9 scale): head cy 677 puts her feet on the ground
        draw_character(d, style, 545, 677,
                       {"arms": [(30, 90), (-30, 90)],
                        "legs": [(-10, 120), (10, 120)],
                        "eye": "normal", "mouth": "smile", "tilt": 0.0},
                       scale=0.9)
        # hair bun so mum reads as mum, not a second Ogg
        d.ellipse([508, 606, 536, 634], fill=ink)
        # baby in the sling on mum's back, clearly beside her
        # shoulder (v3 fix: the first pass hid it behind her head,
        # where it read as a bump) — head + sling pouch
        d.ellipse([463, 693, 507, 737], outline=ink, width=4)
        d.ellipse([475, 709, 481, 715], fill=ink)
        d.ellipse([489, 709, 495, 715], fill=ink)
        d.arc([455, 685, 515, 765], start=90, end=270, fill=ink, width=4)
        # sling strap across mum's torso
        d.line([(520, 745), (575, 860)], fill=ink, width=5)

        if ex.get("kid_play"):
            kx = ex.get("kid_x", 200)
            draw_character(d, style, kx, 812,
                           {"arms": [(30, 50), (-30, 50)],
                            "legs": [(25, 65), (-25, 65)],
                            "eye": "normal", "mouth": "smile", "tilt": 0.0},
                           scale=0.5)
            # the kid's play stick, held low
            d.line([(kx - 40, 900), (kx + 40, 860)], fill=ink, width=5)
        elif ex.get("kid_trip"):
            # the kid flat on his back, legs in the air, tiny spear
            # dropped beside him — plus a big "!" overhead
            d.ellipse([150, 876, 208, 934], outline=ink, width=5)
            d.ellipse([168, 900, 176, 908], fill=ink)
            d.ellipse([184, 900, 192, 908], fill=ink)
            d.line([(208, 905), (300, 905)], fill=ink, width=5)
            d.line([(300, 905), (345, 845)], fill=ink, width=5)
            d.line([(300, 905), (335, 860)], fill=ink, width=5)
            d.line([(208, 905), (170, 860)], fill=ink, width=5)
            d.line([(250, 935), (335, 905)], fill=ink, width=5)
            d.text((215, 760), "!", font=_font(110, True),
                   fill=style["warm"])
        elif ex.get("kid_fish"):
            # the kid pops up, tiny fish held out proudly to his
            # side at chest height (v3 fix 2: the earlier passes put
            # it above his hands — first mid-air, then on his face)
            draw_character(d, style, 200, 812,
                           {"arms": [(90, 60), (-150, 55)],
                            "legs": [(-12, 65), (12, 65)],
                            "eye": "wide", "mouth": "laugh", "tilt": 0.0},
                           scale=0.5)
            d.ellipse([225, 845, 269, 869], fill=style["blue"])
            d.polygon([(269, 857), (291, 845), (291, 869)],
                      fill=style["blue"])
            d.ellipse([233, 853, 239, 859], fill=style["bg"])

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
