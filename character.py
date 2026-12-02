"""One fixed stickman identity, used in every scene and every style.

Character consistency (taken from the Stickman Video Director skill's
character-binding idea): the same proportions, same face and same
identity marker in every shot, so the viewer always recognises the
same person. Only the style palette changes — never the body.

Identity: "Ogg", an ancient human. Slender figure, about 4 heads
tall, red headband (white in the black-and-white style) so he is
recognisable even in a small phone frame.
"""
import math

# Fixed identity — change these numbers and the character changes
# everywhere at once. Nothing per-scene overrides them.
CHARACTER = {
    "name": "Ogg",
    "head_r": 52,        # head radius (px at 720x1280)
    "torso": 150,        # neck -> hip
    "arm_len": 100,      # shoulder -> hand
    "leg_len": 130,      # hip -> foot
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
    # eyes
    if eye == "sleepy":  # closed lines
        for ex in (-18, 18):
            d.line([(cx + (ex - 10) * scale + tilt, cy - 18 * scale),
                    (cx + (ex + 10) * scale + tilt, cy - 18 * scale)],
                   fill=ink, width=4)
    elif eye == "wide":  # big surprised circles + pupils
        for ex in (-18, 18):
            d.ellipse([cx + ex * scale - 9 + tilt, cy - 18 * scale - 9,
                       cx + ex * scale + 9 + tilt, cy - 18 * scale + 9],
                      outline=ink, width=4)
            d.ellipse([cx + ex * scale - 3 + tilt, cy - 18 * scale - 3,
                       cx + ex * scale + 3 + tilt, cy - 18 * scale + 3],
                      fill=ink)
    else:  # normal dots
        for ex in (-18, 18):
            d.ellipse([cx + ex * scale - 4 + tilt, cy - 18 * scale - 4,
                       cx + ex * scale + 4 + tilt, cy - 18 * scale + 4],
                      fill=ink)
    # mouth
    if mouth == "o":
        d.ellipse([cx - 11 * scale + tilt, cy + 14 * scale,
                   cx + 11 * scale + tilt, cy + 34 * scale],
                  outline=ink, width=4)
    elif mouth == "flat":
        d.line([(cx - 16 * scale + tilt, cy + 22 * scale),
                (cx + 16 * scale + tilt, cy + 22 * scale)], fill=ink, width=4)
    else:  # smile
        d.arc([cx - 22 * scale + tilt, cy - 5 * scale,
               cx + 22 * scale + tilt, cy + 28 * scale],
              start=20, end=160, fill=ink, width=4)

    neck = (cx, cy + hr)
    hip = (cx, cy + hr + CHARACTER["torso"] * scale)
    d.line([neck, hip], fill=ink, width=lw)
    sh = (cx, cy + hr + CHARACTER["shoulder_drop"] * scale)
    for ang, ln in pose["arms"]:
        d.line([sh, _dpt(sh[0], sh[1], ang, ln * scale)], fill=ink, width=lw)
    for ang, ln in pose["legs"]:
        d.line([hip, _dpt(hip[0], hip[1], ang, ln * scale)], fill=ink, width=lw)
    return sh, hip


def hand_pos(cx, cy, angle_deg, length, scale=1.0):
    """Hand position for a given arm angle — for props held in hand."""
    hr = CHARACTER["head_r"] * scale
    sh = (cx, cy + hr + CHARACTER["shoulder_drop"] * scale)
    return _dpt(sh[0], sh[1], angle_deg, length * scale)
