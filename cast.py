"""The full cast (v5) — Ogg's family, friends and pets.

Every character is a fixed identity, built on draw_character from
character.py (same v5 human proportions) plus overlays that make
each one readable at a glance. Colour is an accent only: in the
classic black-and-white style everything is white, so hair shape,
hat, beard, shawl and props — never colour alone — carry the
identity.

Cast:
  Ogg  — red headband (character.py, unchanged)
  Mina — wife, teal, long hair + bun, lashes, teal dress
  Lila — girlfriend / female friend, long ponytail, purple sash
  Baba — father, grey beard + moustache, staff, grey hair
  Amma — mother, grey bun, shawl, warm smile
  Bram — friend 1, tall + thin, blue headband
  Gus  — friend 2, short + stocky, green cap
  Kip  — son, small, mini red headband, tiny spear
  Lulu — daughter, small, pigtails + pink bows, pink dress
  Pip  — newborn baby, tiny, wrapped, held (never alone on ground)
  Milo — cat, pointy ears, whiskers, tail that moves
  Bobo — dog, floppy ears, snout, wagging tail, bigger than Milo
"""
import math

from character import CHARACTER, _dpt, draw_character, hand_pos

TEAL = (30, 140, 140)
PINK = (220, 90, 140)
PURPLE = (140, 90, 200)
BLUE = (60, 120, 180)
GREEN = (70, 140, 70)
GREY = (130, 130, 130)
ORANGE = (230, 130, 40)
BROWN = (150, 100, 60)


def _hr(scale):
    return CHARACTER["head_r"] * scale


def _lashes(d, style, cx, cy, scale):
    """3 tiny lashes at each outer eye corner — reads as female."""
    ink = style["ink"]
    for sx in (-1, 1):
        ex = cx + sx * 34 * scale
        for k, (dx, dy) in enumerate(((-6, -6), (-8, 0), (-6, 6))):
            d.line([(ex, cy - 18 * scale),
                    (ex + sx * dx * scale, cy - 18 * scale + dy * scale)],
                   fill=ink, width=3)


def _long_hair(d, style, cx, cy, scale, colour=None):
    """Hair falling both sides of the head down to the shoulders."""
    ink = colour or style["ink"]
    hr = _hr(scale)
    for sx in (-1, 1):
        d.line([(cx + sx * hr * 0.95, cy - hr * 0.4),
                (cx + sx * (hr + 12 * scale), cy + hr + 30 * scale)],
               fill=ink, width=6)
        d.line([(cx + sx * hr * 0.7, cy - hr * 0.7),
                (cx + sx * (hr + 6 * scale), cy + hr + 22 * scale)],
               fill=ink, width=4)


def _bun(d, style, cx, cy, scale, colour=None, grey=False):
    ink = GREY if grey else (colour or style["ink"])
    hr = _hr(scale)
    d.ellipse([cx - 16 * scale, cy - hr - 16 * scale,
               cx + 16 * scale, cy - hr + 16 * scale], fill=ink)


def _dress(d, style, cx, cy, scale, colour):
    """A wider dress over the tunic — female silhouette."""
    hr = _hr(scale)
    sh_y = cy + hr + CHARACTER["shoulder_drop"] * scale
    top = sh_y + 4 * scale
    bot = cy + hr + CHARACTER["torso"] * 0.72 * scale
    d.polygon([(cx - 26 * scale, top), (cx + 26 * scale, top),
               (cx + 46 * scale, bot), (cx - 46 * scale, bot)],
              fill=colour, outline=style["ink"])


def _headband_over(d, style, cx, cy, scale, colour):
    """Recolour the headband line (drawn red by draw_character)."""
    hr = _hr(scale)
    by = cy - hr * 0.32
    d.line([(cx - hr + 6 * scale, by), (cx + hr - 6 * scale, by)],
           fill=colour, width=max(5, int(12 * scale)))


def _std_pose(expression="happy"):
    return {"arms": [(-15, 105), (15, 105)],
            "legs": [(-10, 135), (10, 135)],
            "expression": expression}


# ------------------------------------------------------------------ Mina
def draw_wife(d, style, cx, cy, pose=None, scale=0.9):
    """Mina, Ogg's wife. Teal, long hair + bun, lashes, teal dress.
    Smaller than Ogg, clearly not Ogg-with-a-wig."""
    pose = pose or _std_pose("happy")
    draw_character(d, style, cx, cy, pose, scale=scale)
    _long_hair(d, style, cx, cy, scale)
    _bun(d, style, cx, cy, scale)
    _dress(d, style, cx, cy, scale, TEAL)
    # white apron — Mina's outfit, different from every other dress
    hr = _hr(scale)
    sh_y = cy + hr + CHARACTER["shoulder_drop"] * scale
    d.polygon([(cx - 16 * scale, sh_y + 14 * scale),
               (cx + 16 * scale, sh_y + 14 * scale),
               (cx + 22 * scale, sh_y + 66 * scale),
               (cx - 22 * scale, sh_y + 66 * scale)],
              fill=(255, 255, 255), outline=style["ink"])
    _lashes(d, style, cx, cy, scale)
    return None


# ------------------------------------------------------------- girlfriend
def draw_girlfriend(d, style, cx, cy, pose=None, scale=0.95):
    """Lila, family friend. Long ponytail (one side), purple sash,
    lashes — different hair and colour from Mina and Amma."""
    pose = pose or _std_pose("happy")
    draw_character(d, style, cx, cy, pose, scale=scale)
    hr = _hr(scale)
    # ponytail swinging from the back-right of the head
    d.line([(cx + hr * 0.8, cy - hr * 0.5),
            (cx + hr + 34 * scale, cy + hr * 0.9)], fill=style["ink"],
           width=7)
    d.ellipse([cx + hr + 22 * scale, cy + hr * 0.7,
               cx + hr + 44 * scale, cy + hr * 1.1], fill=PURPLE)
    _long_hair(d, style, cx, cy, scale)
    # lavender tunic — Lila's own colour, not Mina's teal
    _dress(d, style, cx, cy, scale, (190, 160, 220))
    # purple sash diagonal across the tunic
    sh_y = cy + hr + CHARACTER["shoulder_drop"] * scale
    d.line([(cx - 26 * scale, sh_y + 10 * scale),
            (cx + 26 * scale, sh_y + 70 * scale)], fill=PURPLE, width=7)
    _lashes(d, style, cx, cy, scale)
    return None


# ------------------------------------------------------------------ Baba
def draw_father(d, style, cx, cy, pose=None, scale=1.0):
    """Baba, Ogg's father. Grey beard + moustache, grey hair tuft,
    and a walking staff in his right hand — reads as an elder."""
    pose = pose or _std_pose("determined")
    draw_character(d, style, cx, cy, pose, scale=scale)
    hr = _hr(scale)
    # grey beard: a filled chin shape below the mouth
    d.polygon([(cx - hr * 0.55, cy + hr * 0.35),
               (cx + hr * 0.55, cy + hr * 0.35),
               (cx + hr * 0.25, cy + hr * 1.05),
               (cx - hr * 0.25, cy + hr * 1.05)],
              fill=GREY, outline=style["ink"])
    # moustache: two grey strokes under the nose
    d.line([(cx - 22 * scale, cy + 16 * scale),
            (cx - 2 * scale, cy + 20 * scale)], fill=GREY, width=6)
    d.line([(cx + 2 * scale, cy + 20 * scale),
            (cx + 22 * scale, cy + 16 * scale)], fill=GREY, width=6)
    # brown robe over the tunic — Baba's elder robe
    hr2 = _hr(scale)
    sh2 = cy + hr2 + CHARACTER["shoulder_drop"] * scale
    d.polygon([(cx - 30 * scale, sh2), (cx + 30 * scale, sh2),
               (cx + 42 * scale, sh2 + 90 * scale),
               (cx - 42 * scale, sh2 + 90 * scale)],
              fill=BROWN, outline=style["ink"])
    # grey hair tuft (instead of Ogg's dark tuft, cover it)
    for dx, dh in ((-14, 12), (0, 16), (14, 12)):
        d.line([(cx + dx * scale, cy - hr + 4 * scale),
                (cx + (dx + 4) * scale, cy - hr - dh * scale)],
               fill=GREY, width=5)
    # walking staff in the right hand
    hand = hand_pos(cx, cy, pose["arms"][1][0], pose["arms"][1][1],
                    scale=scale)
    d.line([(hand[0], hand[1] - 150 * scale),
            (hand[0], hand[1] + 90 * scale)], fill=BROWN, width=7)
    d.ellipse([hand[0] - 10 * scale, hand[1] - 160 * scale,
               hand[0] + 10 * scale, hand[1] - 140 * scale], fill=BROWN)
    return None


# ------------------------------------------------------------------ Amma
def draw_mother(d, style, cx, cy, pose=None, scale=0.95):
    """Amma, Ogg's mother. Grey bun, shawl over the shoulders,
    warm smile — elder, and different from Mina (no long hair,
    no teal dress) and from Lila (no ponytail)."""
    pose = pose or _std_pose("happy")
    draw_character(d, style, cx, cy, pose, scale=scale)
    _bun(d, style, cx, cy, scale, grey=True)
    _dress(d, style, cx, cy, scale, (150, 50, 70))  # maroon dress
    hr = _hr(scale)
    sh_y = cy + hr + CHARACTER["shoulder_drop"] * scale
    # shawl: a grey triangle over shoulders + chest
    d.polygon([(cx - 40 * scale, sh_y),
               (cx + 40 * scale, sh_y),
               (cx, sh_y + 78 * scale)],
              fill=GREY, outline=style["ink"])
    _lashes(d, style, cx, cy, scale)
    return None


# -------------------------------------------------------------- friends
def draw_friend(d, style, cx, cy, pose=None, scale=1.0, which=1):
    """Bram (1): tall + thin, blue headband. Gus (2): short +
    stocky, green cap. Both adult males, same height family as
    Ogg, but never Ogg clones — headband/hat + build differ."""
    pose = pose or _std_pose("happy")
    if which == 1:  # Bram — tall, thin, blue headband + blue sash
        bs = scale * 1.08
        draw_character(d, style, cx, cy, pose, scale=bs)
        _headband_over(d, style, cx, cy, bs, BLUE)
        hr = _hr(bs)
        sh_y = cy + hr + CHARACTER["shoulder_drop"] * bs
        d.line([(cx - 26 * bs, sh_y + 10), (cx + 26 * bs, sh_y + 70)],
               fill=BLUE, width=7)
    else:  # Gus — short, stocky, green cap
        gs = scale * 0.88
        draw_character(d, style, cx, cy, pose, scale=gs)
        hr = _hr(gs)
        d.arc([cx - hr, cy - hr, cx + hr, cy - hr + 44 * gs],
              start=180, end=360, fill=GREEN, width=10)
        d.ellipse([cx - hr - 4, cy - hr * 0.55,
                   cx + hr + 4, cy - hr * 0.55 + 12], fill=GREEN)
        # green tunic — Gus's own outfit
        _dress(d, style, cx, cy, gs, GREEN)
    return None


# ------------------------------------------------------------------- kids
def draw_son(d, style, cx, cy, pose=None, scale=0.52):
    """Kip, the son. Small (half scale, big head vs body), mini
    red headband like dad, tiny spear in hand. Excited / naughty."""
    pose = pose or {"arms": [(-30, 60), (30, 60)],
                    "legs": [(25, 70), (-25, 70)],
                    "expression": "happy"}
    draw_character(d, style, cx, cy, pose, scale=scale)
    _dress(d, style, cx, cy, scale, ORANGE)  # orange tunic — Kip only
    # tiny spear held up in the right hand
    hand = hand_pos(cx, cy, pose["arms"][1][0], pose["arms"][1][1],
                    scale=scale)
    d.line([(hand[0], hand[1] - 70 * scale),
            (hand[0], hand[1] + 40 * scale)], fill=style["ink"], width=4)
    d.polygon([(hand[0] - 7 * scale, hand[1] - 70 * scale),
               (hand[0] + 7 * scale, hand[1] - 70 * scale),
               (hand[0], hand[1] - 88 * scale)], fill=style["ink"])
    return None


def draw_daughter(d, style, cx, cy, pose=None, scale=0.52):
    """Lulu, the daughter. Small, pigtails + pink bows both sides,
    pink dress — different hair, colour and prop from Kip."""
    pose = pose or _std_pose("happy")
    draw_character(d, style, cx, cy, pose, scale=scale)
    hr = _hr(scale)
    for sx in (-1, 1):
        # pigtail puff + pink bow
        d.ellipse([cx + sx * (hr + 10 * scale) - 13 * scale,
                   cy - hr * 0.3 - 13 * scale,
                   cx + sx * (hr + 10 * scale) + 13 * scale,
                   cy - hr * 0.3 + 13 * scale], fill=style["ink"])
        d.polygon([(cx + sx * (hr + 2 * scale), cy - hr * 0.3 - 10 * scale),
                   (cx + sx * (hr + 22 * scale), cy - hr * 0.3 - 18 * scale),
                   (cx + sx * (hr + 22 * scale), cy - hr * 0.3 - 2 * scale)],
                  fill=PINK, outline=style["ink"])
    _dress(d, style, cx, cy, scale, PINK)
    _lashes(d, style, cx, cy, scale)
    return None


# ------------------------------------------------------------------- baby
def draw_baby(d, style, cx, cy, scale=0.32, state="sleep"):
    """Pip, the newborn. Tiny, wrapped in a blanket bundle, small
    head with one curl, sleeping (closed eyes) or crying (open
    mouth + tears). Always held or in a cradle — never alone on
    the ground; callers place it in Mina's arms."""
    ink = style["ink"]
    u = scale / 0.32  # 1.0 at the default (sheet/clip) size
    hr = 26 * u  # tiny head
    # wrapped blanket: a soft bundle under the head
    d.ellipse([cx - 34 * u, cy + 6 * u,
               cx + 34 * u, cy + 62 * u],
              fill=(235, 185, 60), outline=ink, width=4)  # yellow blanket
    # blanket wrap lines
    d.arc([cx - 30 * u, cy + 8 * u, cx + 30 * u, cy + 60 * u],
          start=20, end=160, fill=ink, width=3)
    # tiny head on top
    d.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], outline=ink, width=4)
    # one small curl
    d.arc([cx - 8, cy - hr - 10, cx + 10, cy - hr + 6],
          start=180, end=360, fill=ink, width=3)
    if state == "cry":
        d.ellipse([cx - 12, cy - 2, cx + 12, cy + 16], outline=ink, width=3)
        d.ellipse([cx - 22, cy + 2, cx - 16, cy + 8], fill=style["blue"])
        d.ellipse([cx + 16, cy + 2, cx + 22, cy + 8], fill=style["blue"])
    else:  # sleeping: closed eyes, tiny smile
        d.line([(cx - 14, cy - 4), (cx - 4, cy - 4)], fill=ink, width=3)
        d.line([(cx + 4, cy - 4), (cx + 14, cy - 4)], fill=ink, width=3)
        d.arc([cx - 10, cy + 2, cx + 10, cy + 14], start=15, end=165,
              fill=ink, width=3)
    return None


# ------------------------------------------------------------------- pets
def draw_cat(d, style, x, ground_y, state="sit", t=0.0, scale=1.0):
    """Milo the cat. Pointy ears, whiskers, tail that moves.
    States: sit (loaf, tail curled), walk (legs step, tail up),
    scared (arched back, puffed tail, ears back)."""
    ink = style["ink"]
    s = scale
    wag = math.sin(t * 6) * 8
    if state == "scared":
        # arched back, puffed tail straight up, ears pinned back
        d.arc([x - 55 * s, ground_y - 95 * s, x + 55 * s, ground_y - 5 * s],
              start=180, end=360, fill=ink, width=5)
        d.line([(x + 45 * s, ground_y - 70 * s),
                (x + 70 * s, ground_y - 140 * s)], fill=ink, width=9)
        hx, hy = x - 45 * s, ground_y - 92 * s
        d.line([(hx - 10 * s, hy - 12 * s), (hx - 26 * s, hy - 26 * s)],
               fill=ink, width=5)
        d.line([(hx + 10 * s, hy - 12 * s), (hx + 26 * s, hy - 26 * s)],
               fill=ink, width=5)
        d.ellipse([hx - 18 * s, hy - 18 * s, hx + 18 * s, hy + 18 * s],
                  outline=ink, width=5)
        d.ellipse([hx - 6 * s, hy - 4 * s, hx, hy + 2 * s], fill=ink)
        d.ellipse([hx + 2 * s, hy - 4 * s, hx + 8 * s, hy + 2 * s], fill=ink)
        return None
    if state == "walk":
        step = math.sin(t * 10) * 10
        hx, hy = x, ground_y - 62 * s
        d.line([(hx - 30 * s, hy + 16 * s), (hx + 30 * s, hy + 16 * s)],
               fill=ink, width=5)  # body
        for i, lx in enumerate((-22, -6, 10, 24)):
            d.line([(hx + lx * s, hy + 16 * s),
                    (hx + lx * s + (step if i % 2 == 0 else -step),
                     ground_y)], fill=ink, width=4)
    else:  # sit — loaf body
        hx, hy = x, ground_y - 58 * s
        d.ellipse([hx - 32 * s, hy - 6 * s, hx + 32 * s, hy + 38 * s],
                  outline=ink, width=5)
        d.line([(hx - 32 * s, hy + 38 * s), (hx + 32 * s, hy + 38 * s)],
               fill=ink, width=4)
    # head + pointy ears + whiskers (all states except scared, done)
    if state != "scared":
        d.polygon([(hx - 16 * s, hy - 12 * s), (hx - 22 * s, hy - 40 * s),
                   (hx - 2 * s, hy - 20 * s)], fill=ink)
        d.polygon([(hx + 16 * s, hy - 12 * s), (hx + 22 * s, hy - 40 * s),
                   (hx + 2 * s, hy - 20 * s)], fill=ink)
        d.ellipse([hx - 20 * s, hy - 20 * s, hx + 20 * s, hy + 20 * s],
                  outline=ink, width=5)
        d.ellipse([hx + 4 * s, hy - 4 * s, hx + 10 * s, hy + 2 * s], fill=ink)
        for wy in (-6, 0, 6):
            d.line([(hx - 18 * s, hy + wy * s), (hx - 44 * s, hy + (wy - 4) * s)],
                   fill=ink, width=3)
            d.line([(hx + 18 * s, hy + wy * s), (hx + 44 * s, hy + (wy - 4) * s)],
                   fill=ink, width=3)
        # orange collar + bell — Milo's accessory
        d.line([(hx - 16 * s, hy + 16 * s), (hx + 16 * s, hy + 16 * s)],
               fill=ORANGE, width=5)
        d.ellipse([hx - 4 * s, hy + 16 * s, hx + 4 * s, hy + 24 * s],
                  fill=ORANGE)
        # tail up, wagging
        d.line([(hx - 28 * s, hy + 30 * s),
                (hx - 48 * s, hy - 10 * s + wag)], fill=ink, width=6)
    return None


def draw_dog(d, style, x, ground_y, state="sit", t=0.0, scale=1.2):
    """Bobo the dog. Bigger than Milo, floppy ears (rounded, droop
    down — never pointy), long snout, wagging tail. States: sit,
    run (legs stretched, body long), beg (front paws up, tail wag)."""
    ink = style["ink"]
    s = scale
    wag = math.sin(t * 9) * 12
    if state == "run":
        step = math.sin(t * 12) * 14
        hx, hy = x, ground_y - 70 * s
        d.line([(hx - 45 * s, hy + 14 * s), (hx + 45 * s, hy + 14 * s)],
               fill=ink, width=6)  # long body
        for i, lx in enumerate((-35, -12, 12, 35)):
            d.line([(hx + lx * s, hy + 14 * s),
                    (hx + lx * s + (step if i % 2 == 0 else -step),
                     ground_y)], fill=ink, width=5)
    elif state == "beg":
        hx, hy = x, ground_y - 78 * s
        d.ellipse([hx - 30 * s, hy - 10 * s, hx + 30 * s, hy + 46 * s],
                  outline=ink, width=5)
        # front paws up in the air, begging
        d.line([(hx - 14 * s, hy + 20 * s), (hx - 26 * s, hy - 18 * s)],
               fill=ink, width=5)
        d.line([(hx + 14 * s, hy + 20 * s), (hx + 26 * s, hy - 18 * s)],
               fill=ink, width=5)
        d.line([(hx - 30 * s, hy + 46 * s), (hx + 30 * s, hy + 46 * s)],
               fill=ink, width=4)
    else:  # sit
        hx, hy = x, ground_y - 72 * s
        d.ellipse([hx - 32 * s, hy - 8 * s, hx + 32 * s, hy + 44 * s],
                  outline=ink, width=5)
        d.line([(hx - 32 * s, hy + 44 * s), (hx + 32 * s, hy + 44 * s)],
               fill=ink, width=4)
    # head: floppy ears drooping both sides + long snout (dog, not cat)
    d.ellipse([hx - 40 * s, hy - 22 * s, hx - 18 * s, hy + 22 * s],
              fill=ink)  # left floppy ear
    d.ellipse([hx + 18 * s, hy - 22 * s, hx + 40 * s, hy + 22 * s],
              fill=ink)  # right floppy ear
    d.ellipse([hx - 22 * s, hy - 22 * s, hx + 22 * s, hy + 22 * s],
              outline=ink, width=5)
    # snout sticking out to the right + nose dot + tongue on beg
    d.ellipse([hx + 8 * s, hy + 2 * s, hx + 44 * s, hy + 20 * s],
              outline=ink, width=4)
    d.ellipse([hx + 36 * s, hy + 6 * s, hx + 44 * s, hy + 14 * s], fill=ink)
    d.ellipse([hx - 4 * s, hy - 6 * s, hx + 2 * s, hy], fill=ink)  # eye
    if state == "beg":
        d.line([(hx + 22 * s, hy + 20 * s), (hx + 22 * s, hy + 34 * s)],
               fill=style["warm"], width=4)
    # red bandana at the neck — Bobo's accessory (not a collar)
    d.polygon([(hx - 26 * s, hy + 18 * s), (hx + 26 * s, hy + 18 * s),
               (hx, hy + 44 * s)], fill=(200, 60, 45), outline=ink)
    # tail wagging fast (thicker + higher than the cat's)
    d.line([(hx - 32 * s, hy + 24 * s),
            (hx - 58 * s, hy - 6 * s + wag)], fill=ink, width=8)
    return None
