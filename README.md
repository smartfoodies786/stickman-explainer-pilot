# Stickman Explainer — v5 (the whole family)

One prompt in, one vertical explainer video out. Inspired by the
Eliro-style stickman Shorts (stick figure + voice + one question),
rebuilt as a free, local, no-GPU pipeline — now **animated frame by
frame**, not a slideshow.

**What it does**

```bash
python main.py "What did ancient humans actually do all day?" --out out/video.mp4
```

1. **Script + storyboard** — Groq (`gpt-oss-20b`) writes 6 scenes
   (narration + action + caption + shot description + location +
   sound cue). No key? A built-in template is used instead, so the
   demo always works. The full storyboard (with real durations) is
   saved as JSON at `out/work/storyboard.json`. One scene is always
   about kids/family (v3), and hunt scenes always include animals
   (v3) — see below.
2. **Voice** — edge-tts first (free, no key), then gTTS, then offline
   flite via ffmpeg (robotic but real, no network), then silent audio
   sized to the text as a last resort. The log always says which one ran.
3. **Visuals** — Pillow draws **every frame at 24 fps** from code:
   one fixed character ("Ogg", same proportions, same red headband
   in every scene and every style — v4: bigger rounder head, real
   eyes with sclera + pupils, angled eyebrows, fur tunic, 8
   expressions), pose timelines per action (walk-in, stretch,
   shrug, point, spear thrust, berry picking, sitting by the fire,
   sleeping under the stars), slow camera zoom, word-by-word
   caption pop-in. No copied images. See him first:
   `out/character-sheet.png` (8 expressions + 4 poses) and
   `out/character-showcase.mp4` (7 s showreel) — build them with
   `python character_showcase.py`.
4. **Style picker** — `--style minimal | colorful | classic | whiteboard | whiteboard-warm | whiteboard-class`
   (default `colorful`). Each style really renders differently:
   paper colour, line weight, grid, caption treatment, prop colours.
   Whiteboard (v6) is marker-on-board: white board, black marker
   lines, red + blue marker accents, handwriting font (Caveat, OFL,
   bundled in `assets/fonts/`), aluminium board frame + marker tray.
5. **Sound** — code-generated quiet chord bed + soft "pop" at each
   scene start + chime on the final payoff, mixed under the voice
   and loudness-normalised (ffmpeg loudnorm, −16 LUFS / −1.5 dBTP).
   `--no-bgm` skips the bed.
6. **Acceptance pass** — `qc.py` samples the real MP4: per-scene
   motion check (two frames 1 s apart must actually differ),
   one frame per scene + a contact sheet for a human visual read,
   and a mean-volume check so a silent video can never pass as voiced.

## Setup (3 steps)

```bash
git clone https://github.com/smartfoodies786/stickman-explainer-pilot.git
cd stickman-explainer-pilot
pip install -r requirements.txt   # needs Python 3.10+ and ffmpeg on PATH
```

Roman-Urdu: pehle repo clone karo, phir `pip install -r requirements.txt`,
phir neeche wala command chalao. `ffmpeg` pehle se installed hona chahiye
(`ffmpeg -version` se check karo).

## Run

```bash
# Demo (no key needed — built-in script + best available free voice)
python main.py "What did ancient humans actually do all day?" --out out/video.mp4

# Pick a style
python main.py "What did ancient humans actually do all day?" --style minimal --out out/video-minimal.mp4
python main.py "What did ancient humans actually do all day?" --style classic --out out/video-classic.mp4

# Quick style preview: first scene only
python main.py "What did ancient humans actually do all day?" --style minimal --scenes 1 --out out/preview.mp4

# No background music (voice + pop SFX only)
python main.py "What did ancient humans actually do all day?" --no-bgm --out out/video.mp4

# With your own script (free Groq key — never paste it in chat or in a file)
export GROQ_API_KEY=<redacted>
python main.py "Why is the sky blue?" --out out/video.mp4

# Different voice (edge-tts voice name)
python main.py "What did ancient humans actually do all day?" --voice en-US-AriaNeural
```

The storyboard JSON for each run is saved at `out/work/storyboard.json`
(examples in `examples/storyboard-v2.json` and
`examples/storyboard-v3.json`). A rendered sample is
in `out/sample-v3.mp4`, with one-scene style previews in
`out/style-minimal-scene1.mp4` and `out/style-classic-scene1.mp4`.
The v2 sample is still in `out/sample-v2.mp4`, the v1 slideshow
sample in `out/sample.mp4`.


## What's new in v5 (2026-12-02) — the whole family, nearer to human

Nabil asked for the cast one by one — wife, cat, dog, son, daughter,
2 friends, father, mother, a newborn, a girlfriend — then: "different
clothes, different styles for all, one time bana lo" and "character
or behtar karo, near to human". So v5 is the full cast in one go:

- **Nearer to human (all humans).** Smaller head vs body (r 54, was
  62), longer torso/legs, clear neck + wider shoulders, torso with
  shape, arms/legs that bend at elbow/knee, hands with a hint of
  fingers, shoe-shaped feet, and a nose hint. Still simple stickman,
  still fast Pillow rendering — no realistic humans, no copied
  characters.
- **The cast (12, all in `cast.py`).** Ogg (red headband, fur tunic);
  Mina the wife (teal dress + white apron, long hair + bun, lashes);
  Lila the girlfriend (lavender tunic, purple sash, ponytail);
  Baba the father (brown robe, grey beard + moustache, staff);
  Amma the mother (maroon dress + grey shawl, grey bun);
  Bram friend 1 (tall, blue headband + sash); Gus friend 2 (short,
  green cap + tunic); Kip the son (orange tunic, tiny spear);
  Lulu the daughter (pink dress, pigtails + bows); Pip the newborn
  (yellow blanket, always held by Mina, never alone on the ground);
  Milo the cat (pointy ears, whiskers, orange collar); Bobo the dog
  (floppy ears, snout, red bandana — bigger than the cat).
  No two outfits are the same; identity is carried by hair/hat/
  beard/shawl/props, never by colour alone (classic style is B&W).
- **Show it.** `out/character-sheet-v5.png` — 720×1280, all 12 with
  name + role + outfit labels. `out/family-showcase.mp4` — 10 s,
  720×1280, 24 fps, H.264 + AAC, gTTS voice ("Meet the whole
  family!", mean −21.9 dB): Milo steals the fish, Bobo chases him,
  friends arrive, everyone waves. Rebuild both with
  `python character_showcase.py`. The v4 Ogg-only sheet/clip are
  still in `out/character-sheet.png` / `out/character-showcase.mp4`.
- Verified visually: sheet + 3 clip frames read by eye (all 12
  distinct; one label-overlap bug fixed by shortening labels);
  full-pipeline regression: scene 1 re-rendered with the v5
  character, 7.3 s, 720×1280, QC motion OK, audio −16.1 dB.
  `cast.py` exposes `draw_wife/draw_girlfriend/draw_father/
  draw_mother/draw_friend/draw_son/draw_daughter/draw_baby/
  draw_cat/draw_dog` for future scenes; the main video still uses
  Ogg + the v3 family/animal scenes — full-cast scenes are next.

## What's new in v4 (2026-12-02) — the character

Nabil: "character better karo or mujay show karo" — so v4 is the
character pass, shown not just described:
- **Better face.** Bigger, rounder head (r 62) with a thicker
  outline and a short neck; real eyes — white sclera ovals with
  black pupils that look in a direction (plus a glint on wide
  eyes) — instead of bare dots; eyebrows angled per expression;
  hair tuft above the headband; blush cheeks on happy/laugh.
- **8 expressions, each visibly different in a still frame:**
  happy, surprised, sad, angry, determined, sleepy, laugh,
  confused. Old eye/mouth values still work — `expression`
  just overrides them.
- **Better body.** A fur tunic (outlined trapezoid, jagged hem,
  belt) and a shoulder line, so Ogg is a person, not a bare
  line; bigger hands (r 9) and feet; thicker cleaner strokes.
  Same identity — same red headband, same proportions, same
  colours per style.
- **Show it.** `out/character-sheet.png` — 720×1280 sheet, 8
  expressions + 4 poses (walk / point / shrug / sit), labelled.
  `out/character-showcase.mp4` — 7 s, 720×1280, 24 fps, H.264 +
  AAC, gTTS voice ("Hi! I'm Ogg!", mean −25.1 dB over the 7 s —
  the line is ~2 s, the rest is padded silence): Ogg walks in,
  waves happy, goes surprised, sad, determined, points and
  laughs. Rebuild both with `python character_showcase.py`.
- Verified visually before shipping: sheet + 3 clip frames read
  by eye — faces genuinely differ (happy closed-arc eyes + smile,
  sad sclera + frown, laugh open mouth + tongue); one bug fixed
  ("DETERMINED" label was clipped at the left edge). Full-video
  regression: scene 1 re-rendered with the v4 character, 7.3 s,
  720×1280, audio OK.

## What's new in v3 (2026-12-02)

- **Kids / family scene (scene 4).** The old video never said how
  kids were raised — now it does, family-friendly: babies ride in a
  sling on mum's back, little ones learn everything by copying the
  grown-ups — and falling over a lot. Mum (hair bun, baby in sling),
  a little kid with a tiny spear, and Ogg watching them.
- **Fun side.** Three clean visual gags, each with a "boing" SFX:
  Ogg trips over a root mid-hunt (and drops his spear); a little
  kid sneaks in and steals a berry while Ogg gathers; the kid
  tries to hunt, trips, then pops up holding a tiny fish — "got
  one!" No dark or violent humour.
- **Animal second characters.** The hunt is no longer one lonely
  hunter: a stick rabbit hops ahead (long ears, scared hops when
  Ogg does his weird walk) and a stick lion strolls in the distance
  (mane, walking legs, tail tuft). The hunt is a chase and a funny
  miss — the rabbit dashes away, Ogg shrugs — never gore, never a
  kill shown. Inspired by the Mimzo Motion reel "Red's Weird Walk
  Scared All the Monkeys": Ogg's stalk is a weird wobbly walk and
  the animals react scared, with no words needed.
- **Better stick figure.** Ogg has a bigger, rounder head, bigger
  eyes with eyebrows (happy / surprised / sleepy actually read),
  thicker cleaner lines, and real hands and feet instead of bare
  line ends. Same identity — same red headband, same proportions
  in every scene and style.

## Styles

| Flag | Style | Look |
| --- | --- | --- |
| `colorful` (default) | B2 · Colorful Hand-Drawn | Warm paper, coloured props, ivory caption label |
| `minimal` | B1 · Minimal Line Art | Near-white paper, faint grid, fine pen lines, navy accents |
| `classic` | A1 · Classic Black & White | Black paper, white lines, maximum contrast |
| `whiteboard` | Whiteboard · Marker on Board | White board, marker ink, handwriting captions, board frame + tray |
| `whiteboard-warm` | Whiteboard · Warm Studio | Marker board on a warm cream wall + wooden desk, wall clock |
| `whiteboard-class` | Whiteboard · Cozy Classroom | Marker board on a soft sage wall + wooden desk, wall clock |

The character never changes between styles — only the palette does.
That is deliberate: the same person must be recognisable in every shot.

## Verified v6 run — whiteboard + US couple-comedy conversions (2026-12-02)

- New style: `--style whiteboard` (works in `main.py` too — a
  1-scene whiteboard render was verified). Demo:
  `python whiteboard_demo.py` → `out/whiteboard-im-fine.mp4` —
  **13.9 s, 720×1280, 24 fps, H.264 + AAC**, 3 scenes, Ogg + Mina
  (wife), "I'm Fine" — adapted from the trending US couple-comedy
  format (Stick Ziko's "She Said 'I'm Fine'"), same situation +
  twist, our own words and characters. Voice: **gTTS**, mean
  volume **−15.9 dB**, peak −1.2 dB. Frames read visually (3 frames):
  white board + frame + marker tray read clearly, handwriting
  captions readable, no clipped text. Two bugs fixed before
  shipping: a thumbs-up doodle that read as a floating red
  keyhole, and Mina's arms stuck out sideways.
- Audio fix (v6): `sound.py` used to skip loudnorm when the bed
  was off, leaving the amix division in place — the first
  whiteboard render measured −35.8 dB mean. Loudnorm now always
  runs; only the bed is optional.
- US husband-wife conversion list (found 2026-12-02, situations
  only — no video downloaded or copied): Stick Ziko "I'm Fine",
  "Last Slice", "3 Things → 17", "I'm Not Hungry", "Just One
  Bite", "100 Questions"; Funny Toon Shorts "Are you married?"
  phone trap; QuickStick water prank; Ben Stick "honey / mute";
  Stickman07.08 "Your mom" phone call; HB Animation fake-sick
  shopping joke. Adapt the situation + twist, never the exact
  dialogue or footage.

## Verified v7 run — whiteboard environments (2026-12-02)

- The plain white whiteboard looked flat, so it got an environment:
  the board now hangs on a coloured wall above a wooden desk, with a
  soft shadow, a wall clock and markers + eraser on the desk edge.
  Characters and marker text are unchanged — only the environment.
- Two options, same "I'm Fine" scene, both **13.9 s, 720×1280,
  24 fps, H.264 + AAC**, voice gTTS:
  - A — `--style whiteboard-warm` → `out/whiteboard-env-a.mp4`
    (warm cream wall, wooden desk)
  - B — `--style whiteboard-class` → `out/whiteboard-env-b.mp4`
    (soft sage classroom wall, wooden desk)
  - `python whiteboard_demo.py --style whiteboard-warm --out out/whiteboard-env-a.mp4`
- Frames read visually (3 per option): warm/sage wall, board shadow,
  clock and desk all read; captions and characters readable, no
  clipped text. Minor: characters' feet sit right on the board's
  bottom edge (ground line at y=980, board ends at y=1000).
- Recommendation: **A (warm studio)** — the cream wall feels warmer
  and more premium on a phone screen; the sage in B reads slightly
  colder. Both are in the repo; nabil picks.
- Regression: `main.py --style whiteboard-warm --scenes 1` renders
  fine (QC motion diff 8.74 OK); `--style colorful` still works.

## Verified v3 run (2026-12-02, this repo's author machine)

- Question: "What did ancient humans actually do all day?"
- Output: `out/sample-v3.mp4` — **44.6 s, 720×1280, 24 fps,
  H.264 + AAC, 4.50 MB** (1071 frames, 6 scenes)
- Audio: real voice, **mean volume −16.2 dB** (not silent)
- Script path used: **fallback template** (no `GROQ_API_KEY` was set)
- Voice path used: **gTTS** — edge-tts was blocked by that
  machine's network proxy (SSL error); on a normal PC / laptop,
  edge-tts usually works first and sounds much more human.
- Style: `colorful` (full 6 scenes).
- QC: motion check passed on all 6 scenes (mean abs frame diff
  5.1–11.0, threshold 0.5); frames read visually — 4 bugs found
  and fixed before shipping (lion ran off the right edge and
  overlapped the rabbit; the spear crossed Ogg's face when he
  tripped; the baby hid behind mum's head; the fish floated above
  the kid's hands, then on his face — now held out at chest
  height).
- Render: ~135 s for the full 44.6 s video on this machine.

## Verified v2 run (2026-12-02, this repo's author machine)

- Question: "What did ancient humans actually do all day?"
- Output: `out/sample-v2.mp4` — **34.6 s, 720×1280, 24 fps,
  H.264 + AAC, 3.25 MB** (831 frames)
- Audio: real voice, **−16.3 LUFS integrated, peak −1.46 dB,
  mean volume −16.3 dB** (not silent, not clipped)
- Script path used: **fallback template** (no `GROQ_API_KEY` was set)
- Voice path used: **gTTS** — edge-tts was blocked by that
  machine's network proxy (SSL error); gTTS worked this time.
  On a normal PC / laptop, edge-tts usually works first and sounds
  much more human. In the earlier v1 run on the same machine, gTTS
  answered 429 and the offline flite voice ran instead.
- Style: `colorful` (full 5 scenes); `minimal` and `classic`
  verified as 7.3 s scene-1 clips with visibly different rendering.
- QC: motion check passed on all 5 scenes (mean abs frame diff
  4.9–9.8, threshold 0.5); frames read visually — 3 bugs found and
  fixed before shipping (stretch arms crossed the head; gather hand
  never touched the berries; fire "sit" read as standing).
- Render: ~105 s for the full 34.6 s video on this machine.

## Verified v1 run (2026-11-18, this repo's author machine)

- Question: "What did ancient humans actually do all day?"
- Output: `out/sample.mp4` — **28.5 s, 720×1280, H.264 + AAC, 445 KB**
- Audio: real voice, mean volume −16.2 dB (not silent)
- Script path used: **fallback template** (no `GROQ_API_KEY` was set)
- Voice path used: **flite-offline** — edge-tts was blocked by that
  machine's network proxy (SSL error) and gTTS answered 429, so the
  offline flite voice ran instead.
- v1 was one still image per scene (a slideshow). v2 replaces it
  with frame-by-frame animation; `draw.py` (the v1 still renderer)
  is kept in the repo for reference.

## What v2 took from the Stickman Video Director skill

The improvements follow the ideas of
[kaomei/stickman-video-director](https://github.com/kaomei/stickman-video-director)
(MIT, ~9,500 stars) — specifically its **Code Engine (B)**: layered
assets + write/run code to animate locally, style catalogues
(B1 Minimal Line Art, B2 Colorful Hand-Drawn, A1 Classic Black &
White), one fixed character identity across scenes, scene/shot
ledgers, semantic single-line captions, story-led sound (bed + action
SFX + emotional punctuation, voice in front), and frame-sampled QC
of the actual encoded video. All code here is our own; nothing was
copied from that repo. Credit and link are kept in `styles.py`,
`character.py`, `animate.py` and `sound.py`.

Deliberately **left out**:

- **Model Engine (A) / Google Flow video generation** — it needs
  paid video-model credits. This pipeline stays free and local.
- **The "1B free credits / VPN / redeem code" method** from the
  Mr Secret reel about this skill — unverified claims; not used,
  not recommended, not in this repo.
- The skill's licensed music/SFX library — our bed and pops are
  sine waves generated in code, so there is nothing to license.

## Honest limits

- **Stickman only.** No realistic video, no Veo, no GPU — that is the
  point: it is cheap and free, but it will never look like a filmed scene.
- **Voice is TTS, not a human.** edge-tts sounds decent; gTTS is
  plainer; the offline flite fallback sounds robotic. Pick the voice
  with `--voice`.
- **Script quality = Groq free tier.** Without a key you only get the
  built-in ancient-humans script (other questions reuse its 6 beats
  with your question in scene 1). With a key, Groq writes a fresh
  script per question, within its free-tier rate limits.
- **Sound is synthetic.** The bed is a sine chord and the pops are
  sine blips — they mark beats and fill silence, but they are not
  recorded Foley or real music.
- **No viral guarantee.** The Eliro channel this copies has 21 videos,
  171K subscribers and one 18M-view video — the tool can copy the
  *format*, not the views. Views depend on the question, the script
  and distribution.
