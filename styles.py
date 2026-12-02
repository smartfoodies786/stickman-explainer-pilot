"""Style catalog — the three working Code Engine styles (v2).

Ideas taken from the Stickman Video Director skill
(https://github.com/kaomei/stickman-video-director, MIT) — its B1
Minimal Line Art, B2 Colorful Hand-Drawn and A1 Classic Black & White
styles — re-implemented here in our own code with our own palettes.
Each style is a real rendering difference (background, line weight,
grid, caption treatment, prop colours), not just a label.

Styles deliberately NOT implemented: the skill's Model Engine (A)
video-generation styles — they need paid video-model credits / Google
Flow and are out of scope for this free local pipeline.
"""
import copy

W, H = 720, 1280

# Common figure identity lives in character.py; styles only own the
# look (paper, ink, accent, caption treatment).
STYLES = {
    "minimal": {
        # B1 Minimal Line Art: near-white warm paper, faint grid,
        # fine black pen lines, large short scene text as the focal
        # point, quiet captions below.
        "label": "B1 · Minimal Line Art",
        "bg": (253, 253, 252),
        "grid": True,
        "grid_color": (76, 90, 105),
        "grid_alpha": 10,          # very faint, drawn as light lines
        "ink": (26, 26, 26),
        "accent": (43, 74, 203),   # navy
        "warm": (217, 79, 48),     # marker red
        "green": (70, 140, 70),
        "lw": 4,                   # fine pen
        "caption": "plain",        # no paper label; ink text on paper
        "box_fill": (255, 255, 255),
        "box_edge": (215, 215, 215),
        "headband": (217, 79, 48),
        "sun": (217, 79, 48),
        "moon": (43, 74, 203),
        "fire": ((255, 140, 40), (255, 200, 60)),
    },
    "colorful": {
        # B2 Colorful Hand-Drawn: warm paper, irregular fine ink,
        # muted but varied coloured props, captions on a compact
        # ivory paper label, round-headed stickmen with dot eyes.
        "label": "B2 · Colorful Hand-Drawn",
        "bg": (251, 243, 228),
        "grid": False,
        "grid_color": None,
        "grid_alpha": 0,
        "ink": (43, 38, 32),
        "accent": (220, 90, 40),   # orange
        "warm": (220, 90, 40),
        "green": (90, 150, 80),
        "blue": (60, 120, 180),
        "yellow": (235, 185, 60),
        "lw": 5,
        "caption": "label",        # ivory paper label behind captions
        "box_fill": (255, 253, 245),
        "box_edge": (200, 180, 150),
        "headband": (200, 60, 45),
        "sun": (235, 170, 40),
        "moon": (90, 120, 170),
        "fire": ((255, 140, 40), (255, 200, 60)),
    },
    "whiteboard": {
        # Whiteboard animation: pure white board, black marker
        # lines, red + blue marker accents, handwriting (Caveat,
        # OFL) for captions, an aluminium board frame drawn by
        # the renderer. Characters are drawn with the same
        # marker ink, so Ogg/Mina read as drawn on the board.
        "label": "Whiteboard · Marker on Board",
        "bg": (255, 255, 255),
        "grid": False,
        "grid_color": None,
        "grid_alpha": 0,
        "ink": (35, 35, 35),
        "accent": (30, 90, 200),    # blue marker
        "warm": (210, 40, 40),      # red marker
        "green": (40, 140, 80),
        "blue": (30, 90, 200),
        "yellow": (235, 185, 60),
        "lw": 5,
        "caption": "plain",
        "box_fill": (255, 255, 255),
        "box_edge": (35, 35, 35),
        "headband": (210, 40, 40),
        "sun": (235, 185, 60),
        "moon": (30, 90, 200),
        "fire": ((210, 40, 40), (235, 140, 40)),
        "whiteboard": True,         # renderer draws the board frame
        "hand_font": True,          # renderer uses Caveat for text
    },
    "whiteboard-warm": {
        # ENV A — Warm studio (v7): the same marker-on-board look,
        # but the board now hangs on a warm cream wall above a wooden
        # desk, with a soft shadow + a wall clock. No flat white void.
        "label": "Whiteboard · Warm Studio",
        "bg": (255, 255, 255),
        "grid": False,
        "grid_color": None,
        "grid_alpha": 0,
        "ink": (35, 35, 35),
        "accent": (30, 90, 200),
        "warm": (210, 40, 40),
        "green": (40, 140, 80),
        "blue": (30, 90, 200),
        "yellow": (235, 185, 60),
        "lw": 5,
        "caption": "plain",
        "box_fill": (255, 255, 255),
        "box_edge": (35, 35, 35),
        "headband": (210, 40, 40),
        "sun": (235, 185, 60),
        "moon": (30, 90, 200),
        "fire": ((210, 40, 40), (235, 140, 40)),
        "whiteboard": True,
        "hand_font": True,
        "env": "warm",
        "wall_top": (248, 236, 214),
        "wall_bottom": (233, 212, 178),
        "desk": (178, 130, 84),
        "desk_dark": (148, 103, 62),
        "shadow": (198, 184, 158),
        "board_bg": (255, 255, 255),
    },
    "whiteboard-class": {
        # ENV B — Cozy classroom (v7): soft sage wall, same white
        # board + wooden desk, wall clock. Same marker characters.
        "label": "Whiteboard · Cozy Classroom",
        "bg": (255, 255, 255),
        "grid": False,
        "grid_color": None,
        "grid_alpha": 0,
        "ink": (35, 35, 35),
        "accent": (30, 90, 200),
        "warm": (210, 40, 40),
        "green": (40, 140, 80),
        "blue": (30, 90, 200),
        "yellow": (235, 185, 60),
        "lw": 5,
        "caption": "plain",
        "box_fill": (255, 255, 255),
        "box_edge": (35, 35, 35),
        "headband": (210, 40, 40),
        "sun": (235, 185, 60),
        "moon": (30, 90, 200),
        "fire": ((210, 40, 40), (235, 140, 40)),
        "whiteboard": True,
        "hand_font": True,
        "env": "class",
        "wall_top": (216, 233, 223),
        "wall_bottom": (180, 206, 191),
        "desk": (152, 120, 82),
        "desk_dark": (126, 96, 62),
        "shadow": (168, 184, 172),
        "board_bg": (253, 254, 251),
    },
    "classic": {
        # A1 Classic Black & White: black paper, white lines,
        # maximum contrast, no colour at all.
        "label": "A1 · Classic Black & White",
        "bg": (0, 0, 0),
        "grid": False,
        "grid_color": None,
        "grid_alpha": 0,
        "ink": (255, 255, 255),
        "accent": (255, 255, 255),
        "warm": (255, 255, 255),
        "green": (255, 255, 255),
        "blue": (255, 255, 255),
        "yellow": (255, 255, 255),
        "lw": 5,
        "caption": "plain",
        "box_fill": (10, 10, 10),
        "box_edge": (120, 120, 120),
        "headband": (255, 255, 255),
        "sun": (255, 255, 255),
        "moon": (255, 255, 255),
        "fire": ((255, 255, 255), (200, 200, 200)),
    },
}

DEFAULT_STYLE = "colorful"


def get_style(name: str):
    """Return a deep copy of the named style (unknown name -> default)."""
    if name not in STYLES:
        print(f"[style] unknown style '{name}' — using '{DEFAULT_STYLE}'.")
        name = DEFAULT_STYLE
    return copy.deepcopy(STYLES[name]), name


def list_styles():
    return [(k, v["label"]) for k, v in STYLES.items()]
