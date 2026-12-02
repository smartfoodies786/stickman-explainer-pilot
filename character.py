"""One fixed stickman identity, used in every scene and every style.

Character consistency (taken from the Stickman Video Director skill's
character-binding idea): the same proportions, same face and same
identity marker in every shot, so the viewer always recognises the
same person. Only the style palette changes — never the body.

Identity: "Ogg", an ancient human. Slender figure, about 4 heads
tall, red headband (white in the black-and-white style) so he is
recognisable even in a small phone frame.

v3: bigger, rounder head and bigger eyes so the face actually reads
on a phone; eyebrows that sell the expression; small hands and feet
so the limbs end in something instead of bare lines; thicker
cleaner strokes. Same identity (red headband, same proportions
everywhere) — only the drawing quality changed.
"""
import math

# Fixed identity — change these numbers and the character changes
# everywhere at once. Nothing per-scene overrides them.
CHARACTER = {
    "name": "Ogg",
    "head_r": 58,        # head radius (px at 720x1280) — v3: bigger/rounder
    "torso": 145,        # neck -> hip
    "arm_len": 105,      # shoulder -> hand
    "leg_len": 135,      # hip -> foot
    "shoulder_drop": 35,  # head bottom -> shoulder
}


def _dpt(cx, cy, angle_deg, length):
    """Point at angle_deg from straight DOWN (0=down, 180=up)."""
    a = math.radians(angle_deg)
    return (cx + length * math.sin(a), cy + length * math.cos(a))


def draw_character(d, style, cx, cy, pose, scale=1.0):
    """Draw Ogg. cx,cy = head centre. pose = dict:
    arms/legs = [(angle_from_down, length), ...], eye = normal|sleepy|
    wide, mouth = smile|flat|o, tilt = head-feature offset px.
    Returns (shoulder, hip) points for props (spear, berries...)."""
    ink = style["ink"]
    lw = style["lw"]
    hr = CHARACTER["head_r"] * scale
    eye = pose.get("eye", "normal")
    mouth = pose.get("mouth", "smile")
    tilt = pose.get("tilt", 0.0) * scale

    # head
    d.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], outline=ink, width=lw)
    # headband — the identity marker (red in colour styles)
    hb = style["headband"]
    by = cy - hr * 0.35
    d.line([(cx - hr + 8 * scale, by), (cx + hr - 8 * scale, by)],
           fill=hb, width=max(4, int(9 * scale)))
    # knot + trailing ends on the right
    d.ellipse([cx + hr - 14 * scale, by - 6 * scale,
               cx + hr - 2 * scale, by + 6 * scale], fill=hb)
    d.line([(cx + hr - 6 * scale, by + 4 * scale),
            (cx + hr + 16 * scale, by + 22 * scale)], fill=hb, width=4)
    d.line([(cx + hr - 6 * scale, by + 4 * scale),
            (cx + hr + 10 * scale, by + 28 * scale)], fill=hb, width=4)
    # eyes — v3: bigger, so the face reads at phone size
    if eye == "sleepy":  # closed lines
        for ex in (-19, 19):
            d.line([(cx + (ex - 11) * scale + tilt, cy - 18 * scale),
                    (cx + (ex + 11) * scale + tilt, cy - 18 * scale)],
                   fill=ink, width=5)
    elif eye == "wide":  # big surprised circles + pupils
        for ex in (-19, 19):
            d.ellipse([cx + ex * scale - 12 + tilt, cy - 18 * scale - 12,
                       cx + ex * scale + 12 + tilt, cy - 18 * scale + 12],
                      outline=ink, width=4)
            d.ellipse([cx + ex * scale - 4 + tilt, cy - 18 * scale - 4,
                       cx + ex * scale + 4 + tilt, cy - 18 * scale + 4],
                      fill=ink)
    else:  # normal dots, bigger than v2
        for ex in (-19, 19):
            d.ellipse([cx + ex * scale - 6 + tilt, cy - 18 * scale - 6,
                       cx + ex * scale + 6 + tilt, cy - 18 * scale + 6],
                      fill=ink)
    # eyebrows — they sell the expression (raised = surprised)
    brow_y = cy - 36 * scale
    brow_lift = 10 * scale if eye == "wide" else 0
    for ex in (-19, 19):
        d.line([(cx + (ex - 11) * scale + tilt, brow_y - brow_lift),
                (cx + (ex + 11) * scale + tilt, brow_y - brow_lift)],
               fill=ink, width=4)
    # mouth
    if mouth == "o":
        d.ellipse([cx - 12 * scale + tilt, cy + 14 * scale,
                   cx + 12 * scale + tilt, cy + 36 * scale],
                  outline=ink, width=4)
    elif mouth == "flat":
        d.line([(cx - 16 * scale + tilt, cy + 22 * scale),
                (cx + 16 * scale + tilt, cy + 22 * scale)], fill=ink, width=4)
    elif mouth == "laugh":  # big open laugh
        d.arc([cx - 26 * scale + tilt, cy - 8 * scale,
               cx + 26 * scale + tilt, cy + 34 * scale],
              start=10, end=170, fill=ink, width=5)
        d.arc([cx - 18 * scale + tilt, cy + 2 * scale,
               cx + 18 * scale + tilt, cy + 30 * scale],
              start=10, end=170, fill=ink, width=4)
    else:  # smile, bigger arc than v2
        d.arc([cx - 26 * scale + tilt, cy - 8 * scale,
               cx + 26 * scale + tilt, cy + 30 * scale],
              start=20, end=160, fill=ink, width=5)

    neck = (cx, cy + hr)
    hip = (cx, cy + hr + CHARACTER["torso"] * scale)
    d.line([neck, hip], fill=ink, width=lw)
    sh = (cx, cy + hr + CHARACTER["shoulder_drop"] * scale)
    # hands: small filled circles at the end of each arm (v3)
    for ang, ln in pose["arms"]:
        hand = _dpt(sh[0], sh[1], ang, ln * scale)
        d.line([sh, hand], fill=ink, width=lw)
        d.ellipse([hand[0] - 7 * scale, hand[1] - 7 * scale,
                   hand[0] + 7 * scale, hand[1] + 7 * scale], fill=ink)
    # feet: small flat ovals at the end of each leg (v3)
    for ang, ln in pose["legs"]:
        foot = _dpt(hip[0], hip[1], ang, ln * scale)
        d.line([hip, foot], fill=ink, width=lw)
        d.ellipse([foot[0] - 10 * scale, foot[1] - 5 * scale,
                   foot[0] + 10 * scale, foot[1] + 5 * scale], fill=ink)
    return sh, hip


def hand_pos(cx, cy, angle_deg, length, scale=1.0):
    """Hand position for a given arm angle — for props held in hand."""
    hr = CHARACTER["head_r"] * scale
    sh = (cx, cy + hr + CHARACTER["shoulder_drop"] * scale)
    return _dpt(sh[0], sh[1], angle_deg, length * scale)
