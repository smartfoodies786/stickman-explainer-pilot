"""One fixed stickman identity, used in every scene and every style.

Character consistency (taken from the Stickman Video Director skill's
character-binding idea): the same proportions, same face and same
identity marker in every shot, so the viewer always recognises the
same person. Only the style palette changes — never the body.

Identity: "Ogg", an ancient human. Red headband (white in the
black-and-white style) so he is recognisable even in a small phone
frame.

v4 (2026-12-02) — the big character pass, because v3 still read
flat on a phone:
- Bigger, rounder head (r 62) with a thicker outline and a short
  neck, so the head is not a balloon on a stick.
- Real eyes: white sclera ovals + black pupils that look in a
  direction, instead of bare dots. Eyebrows are angled per
  expression (raised = surprised, slanted in-down = angry,
  slanted in-up = sad, one up one flat = confused).
- A fur tunic (outlined trapezoid + belt) so the body is a person,
  not a bare line. Shoulders read as a short horizontal line.
- Bigger hands (r 9) and feet, thicker cleaner strokes.
- 8 expressions, each visibly different in a still frame:
  happy, surprised, sad, angry, determined, sleepy, laugh,
  confused. Old eye/mouth values (normal/sleepy/wide,
  smile/flat/o/laugh) still work — "expression" just overrides them.
"""
import math

# Fixed identity — change these numbers and the character changes
# everywhere at once. Nothing per-scene overrides them.
CHARACTER = {
    "name": "Ogg",
    "head_r": 54,        # head radius (px at 720x1280) — v5: 62 -> 54,
    # nearer to human: smaller head vs body, longer torso/legs
    "torso": 170,        # neck -> hip
    "arm_len": 115,      # shoulder -> hand
    "leg_len": 155,      # hip -> foot
    "shoulder_drop": 40,  # head bottom -> shoulder
}

# expression -> (eye, mouth, brow) ; brow = "raised" | "sad" |
# "angry" | "flat" | "confused" | "happy"
EXPRESSIONS = {
    "happy": ("happy", "smile", "happy"),
    "surprised": ("wide", "o", "raised"),
    "sad": ("sad", "frown", "sad"),
    "angry": ("angry", "flat", "angry"),
    "determined": ("normal", "determined", "flat"),
    "sleepy": ("sleepy", "flat", "flat"),
    "laugh": ("happy", "laugh", "happy"),
    "confused": ("normal", "flat", "confused"),
}


def _dpt(cx, cy, angle_deg, length):
    """Point at angle_deg from straight DOWN (0=down, 180=up)."""
    a = math.radians(angle_deg)
    return (cx + length * math.sin(a), cy + length * math.cos(a))


def _draw_eyes(d, style, cx, cy, eye, brow, tilt, scale):
    """Eyes + eyebrows. tilt = pupil look offset px (head turn)."""
    ink = style["ink"]
    # white of the eye — pure white reads in every style (incl.
    # classic black paper); the outline keeps it a shape, not a blob
    white = (255, 255, 255)
    ex_off, ey_off = 21 * scale, 18 * scale

    if eye == "happy":  # closed happy arcs ^ ^
        for ex in (-21, 21):
            d.arc([cx + (ex - 13) * scale + tilt, cy - 30 * scale,
                   cx + (ex + 13) * scale + tilt, cy - 2 * scale],
                  start=180, end=360, fill=ink, width=5)
    elif eye == "sleepy":  # closed lines (+ tiny lashes)
        for ex in (-21, 21):
            d.line([(cx + (ex - 12) * scale + tilt, cy - 18 * scale),
                    (cx + (ex + 12) * scale + tilt, cy - 18 * scale)],
                   fill=ink, width=5)
            d.line([(cx + ex * scale + tilt, cy - 18 * scale),
                    (cx + ex * scale + tilt, cy - 10 * scale)],
                   fill=ink, width=4)
    else:
        # sclera ovals + pupils; size by expression
        rw, rh = (20, 24) if eye == "wide" else (16, 20)
        pr = 5 if eye == "wide" else 6
        # sad eyes look down, angry eyes narrow (shorter sclera)
        if eye == "sad":
            ey_off = 14 * scale
        if eye == "angry":
            rh = 14
        for ex in (-21, 21):
            exx = cx + ex * scale + tilt
            d.ellipse([exx - rw * scale, cy - ey_off - rh * scale,
                       exx + rw * scale, cy - ey_off + rh * scale],
                      fill=white, outline=ink, width=3)
            # pupil: centred, or down for sad, or small+hard for angry
            py = cy - ey_off + (4 * scale if eye == "sad" else 0)
            d.ellipse([exx - pr * scale + tilt * 0.5, py - pr * scale,
                       exx + pr * scale + tilt * 0.5, py + pr * scale],
                      fill=ink)
            if eye == "wide":
                # tiny white glint so wide eyes sparkle, not stare
                d.ellipse([exx - pr * scale, py - pr * scale,
                           exx - pr * scale + 3, py - pr * scale + 3],
                          fill=white)

    # eyebrows — they sell the expression
    brow_y = cy - 42 * scale
    lift = 12 * scale if brow == "raised" else 0
    for i, ex in enumerate((-21, 21)):
        x0 = cx + (ex - 13) * scale + tilt
        x1 = cx + (ex + 13) * scale + tilt
        if brow == "sad":  # inner ends UP (worried)
            y0 = brow_y + (6 * scale if ex < 0 else 6 * scale)
            y1 = brow_y - 6 * scale if ex < 0 else brow_y - 6 * scale
            # left brow: outer low, inner high; right brow mirrored
            if ex < 0:
                d.line([(x0, brow_y + 4 * scale), (x1, brow_y - 8 * scale)],
                       fill=ink, width=5)
            else:
                d.line([(x0, brow_y - 8 * scale), (x1, brow_y + 4 * scale)],
                       fill=ink, width=5)
        elif brow == "angry":  # inner ends DOWN (frown)
            if ex < 0:
                d.line([(x0, brow_y - 8 * scale), (x1, brow_y + 6 * scale)],
                       fill=ink, width=5)
            else:
                d.line([(x0, brow_y + 6 * scale), (x1, brow_y - 8 * scale)],
                       fill=ink, width=5)
        elif brow == "confused":  # left raised, right flat
            if i == 0:
                d.line([(x0, brow_y - 12 * scale), (x1, brow_y - 12 * scale)],
                       fill=ink, width=5)
            else:
                d.line([(x0, brow_y), (x1, brow_y)], fill=ink, width=5)
        elif brow == "happy":  # curved happy brows
            d.arc([x0, brow_y - 10 * scale, x1, brow_y + 8 * scale],
                  start=180, end=360, fill=ink, width=4)
        else:  # raised / flat straight brows
            d.line([(x0, brow_y - lift), (x1, brow_y - lift)],
                   fill=ink, width=5)


def _draw_mouth(d, style, cx, cy, mouth, tilt, scale):
    """Mouth. tilt = head-feature offset px."""
    ink = style["ink"]
    warm = style.get("warm", ink)
    mx = cx + tilt
    if mouth == "o":
        d.ellipse([mx - 13 * scale, cy + 14 * scale,
                   mx + 13 * scale, cy + 38 * scale],
                  outline=ink, width=4)
    elif mouth == "flat":
        d.line([(mx - 17 * scale, cy + 24 * scale),
                (mx + 17 * scale, cy + 24 * scale)], fill=ink, width=5)
    elif mouth == "frown":  # inverted arc — clearly sad, not a smile
        d.arc([mx - 24 * scale, cy + 8 * scale,
               mx + 24 * scale, cy + 44 * scale],
              start=200, end=340, fill=ink, width=5)
    elif mouth == "determined":  # straight line, corners pulled down
        d.line([(mx - 17 * scale, cy + 24 * scale),
                (mx + 17 * scale, cy + 24 * scale)], fill=ink, width=5)
        d.line([(mx - 17 * scale, cy + 24 * scale),
                (mx - 21 * scale, cy + 30 * scale)], fill=ink, width=4)
        d.line([(mx + 17 * scale, cy + 24 * scale),
                (mx + 21 * scale, cy + 30 * scale)], fill=ink, width=4)
    elif mouth == "grin":  # wide smile with a teeth line
        d.arc([mx - 28 * scale, cy - 6 * scale,
               mx + 28 * scale, cy + 32 * scale],
              start=15, end=165, fill=ink, width=5)
        d.line([(mx - 20 * scale, cy + 12 * scale),
                (mx + 20 * scale, cy + 12 * scale)], fill=ink, width=3)
    elif mouth == "laugh":  # big open laugh: dark mouth + tongue
        d.ellipse([mx - 26 * scale, cy + 2 * scale,
                   mx + 26 * scale, cy + 38 * scale],
                  fill=ink)
        d.ellipse([mx - 14 * scale, cy + 20 * scale,
                   mx + 14 * scale, cy + 36 * scale],
                  fill=warm)
    else:  # smile — bigger, rounder arc than v3
        d.arc([mx - 28 * scale, cy - 8 * scale,
               mx + 28 * scale, cy + 32 * scale],
              start=20, end=160, fill=ink, width=5)


def draw_character(d, style, cx, cy, pose, scale=1.0):
    """Draw Ogg. cx,cy = head centre. pose = dict:
    arms/legs = [(angle_from_down, length), ...],
    eye = normal|sleepy|wide|happy|sad|angry,
    mouth = smile|flat|o|frown|grin|laugh|determined,
    expression = happy|surprised|sad|angry|determined|sleepy|laugh|
    confused (overrides eye/mouth/brow),
    tilt = head-feature offset px.
    Returns (shoulder, hip) points for props (spear, berries...)."""
    ink = style["ink"]
    lw = style["lw"] + 1  # v4: thicker cleaner strokes
    hr = CHARACTER["head_r"] * scale
    tilt = pose.get("tilt", 0.0) * scale

    # expression overrides the old eye/mouth values
    eye = pose.get("eye", "normal")
    mouth = pose.get("mouth", "smile")
    brow = "flat"
    if "expression" in pose and pose["expression"] in EXPRESSIONS:
        eye, mouth, brow = EXPRESSIONS[pose["expression"]]
    elif eye == "wide":
        brow = "raised"

    # --- head: rounder, thicker outline ---
    d.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], outline=ink, width=lw)
    # hair tuft above the headband — 3 short strokes, reads at any size
    for dx, dh in ((-14, 14), (0, 20), (14, 14)):
        d.line([(cx + dx * scale, cy - hr + 4 * scale),
                (cx + (dx + 4) * scale, cy - hr - dh * scale)],
               fill=ink, width=4)
    # headband — the identity marker (red in colour styles), wider now
    hb = style["headband"]
    by = cy - hr * 0.32
    d.line([(cx - hr + 6 * scale, by), (cx + hr - 6 * scale, by)],
           fill=hb, width=max(5, int(12 * scale)))
    # knot + two trailing ends on the right
    d.ellipse([cx + hr - 16 * scale, by - 7 * scale,
               cx + hr - 2 * scale, by + 7 * scale], fill=hb)
    d.line([(cx + hr - 6 * scale, by + 5 * scale),
            (cx + hr + 18 * scale, by + 24 * scale)], fill=hb, width=5)
    d.line([(cx + hr - 6 * scale, by + 5 * scale),
            (cx + hr + 12 * scale, by + 30 * scale)], fill=hb, width=5)

    _draw_eyes(d, style, cx, cy, eye, brow, tilt, scale)
    _draw_mouth(d, style, cx, cy, mouth, tilt, scale)
    # v5 nose hint — one short line, so the face reads as a human
    # face (not a mask) at phone size
    d.line([(cx + tilt + 2 * scale, cy + 2 * scale),
            (cx + tilt + 6 * scale, cy + 12 * scale)], fill=ink, width=4)

    # cheeks (blush) on happy / laugh — warm dots, sell the joy
    if mouth in ("smile", "laugh") or eye == "happy":
        warm = style.get("warm", ink)
        for sx in (-1, 1):
            d.ellipse([cx + sx * 40 * scale - 6 * scale + tilt,
                       cy + 26 * scale - 6 * scale,
                       cx + sx * 40 * scale + 6 * scale + tilt,
                       cy + 26 * scale + 6 * scale], fill=warm)

    # --- neck + shoulders ---
    neck = (cx, cy + hr)
    d.line([(cx - 8 * scale, cy + hr - 4 * scale),
            (cx - 8 * scale, cy + hr + 14 * scale)], fill=ink, width=lw)
    d.line([(cx + 8 * scale, cy + hr - 4 * scale),
            (cx + 8 * scale, cy + hr + 14 * scale)], fill=ink, width=lw)
    sh_y = cy + hr + CHARACTER["shoulder_drop"] * scale
    sh = (cx, sh_y)
    d.line([(cx - 32 * scale, sh_y), (cx + 32 * scale, sh_y)],
           fill=ink, width=lw)

    # --- body: fur tunic, not a bare line ---
    hip = (cx, cy + hr + CHARACTER["torso"] * scale)
    tunic_top = sh_y + 6 * scale
    tunic_bot = cy + hr + CHARACTER["torso"] * 0.62 * scale
    d.polygon([(cx - 24 * scale, tunic_top),
               (cx + 24 * scale, tunic_top),
               (cx + 34 * scale, tunic_bot),
               (cx - 34 * scale, tunic_bot)],
              fill=style["box_fill"], outline=ink)
    # jagged fur hem (3 small triangles along the bottom edge)
    for fx in (-22, 0, 22):
        d.polygon([(cx + (fx - 9) * scale, tunic_bot),
                   (cx + fx * scale, tunic_bot + 12 * scale),
                   (cx + (fx + 9) * scale, tunic_bot)],
                  fill=style["box_fill"], outline=ink)
    # belt
    d.line([(cx - 33 * scale, tunic_bot - 4 * scale),
            (cx + 33 * scale, tunic_bot - 4 * scale)], fill=ink, width=4)
    # torso line below the tunic to the hip
    d.line([(cx, tunic_bot), hip], fill=ink, width=lw)

    # --- v5 nearer to human: arms/legs bend at elbow/knee ---
    # each limb is two segments with a small sideways bend at the
    # joint, so it reads as an arm/leg, not a straight stick.
    def _limb(start, ang, ln):
        end = _dpt(start[0], start[1], ang, ln * scale)
        # joint at ~55% with a sideways offset (perpendicular)
        jx, jy = _dpt(start[0], start[1], ang, ln * 0.55 * scale)
        px, py = _dpt(start[0], start[1], ang + 90, 9 * scale)
        mid = (jx + (px - start[0]) * 0.18, jy + (py - start[1]) * 0.18)
        d.line([start, mid], fill=ink, width=lw)
        d.line([mid, end], fill=ink, width=lw)
        return end

    # hands: filled circles + 2 finger ticks (v5, hint of fingers)
    for ang, ln in pose["arms"]:
        hand = _limb(sh, ang, ln)
        d.ellipse([hand[0] - 9 * scale, hand[1] - 9 * scale,
                   hand[0] + 9 * scale, hand[1] + 9 * scale], fill=ink)
        for fx in (-4, 3):
            d.line([(hand[0] + fx * scale, hand[1] + 6 * scale),
                    (hand[0] + fx * scale, hand[1] + 13 * scale)],
                   fill=ink, width=3)
    # feet: shoe-shaped — flat oval + toe bump, reads as a foot
    for ang, ln in pose["legs"]:
        foot = _limb(hip, ang, ln)
        d.ellipse([foot[0] - 13 * scale, foot[1] - 6 * scale,
                   foot[0] + 13 * scale, foot[1] + 6 * scale], fill=ink)
        d.ellipse([foot[0] + 4 * scale, foot[1] - 5 * scale,
                   foot[0] + 18 * scale, foot[1] + 5 * scale], fill=ink)
    return sh, hip


def hand_pos(cx, cy, angle_deg, length, scale=1.0):
    """Hand position for a given arm angle — for props held in hand."""
    hr = CHARACTER["head_r"] * scale
    sh = (cx, cy + hr + CHARACTER["shoulder_drop"] * scale)
    return _dpt(sh[0], sh[1], angle_deg, length * scale)
