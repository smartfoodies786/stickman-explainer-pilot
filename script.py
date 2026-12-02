"""Script generation: Groq (gpt-oss-20b) when GROQ_API_KEY is set, else a
built-in template so the demo works offline with no key at all.

A script is: {"question": str, "scenes": [{"narration": str,
"action": str, "caption": str}, ...]} — 6 scenes, ~40-45s total.
v3: one scene is always about kids/family (babies in a sling,
kids learning by copying — and falling over), family-friendly
and funny, never graphic.
"""
import json
import os

import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "gpt-oss-20b"

# Built-in fallback, written for the demo question. For any other
# question the template is adapted: the same 6 beats, question in scene 1.
FALLBACK_SCENES = [
    {"narration": "What did ancient humans actually do all day? "
                  "No phones, no jobs, no alarms. Just survival.",
     "action": "wake", "caption": "No phones. No jobs. Just survival.",
     "shot": "Ogg walks in, stretches awake, shrugs at the camera, "
             "then points up at the question.",
     "location": "Open ground at sunrise",
     "sfx": "pop on question reveal"},
    {"narration": "First, they hunted. A small group, wooden spears, "
                  "hours of walking just to find one meal.",
     "action": "hunt", "caption": "Hunting took hours — for one meal.",
     "shot": "Ogg stalks a hopping rabbit with a weird wobbly walk — "
             "the rabbit hops away scared and a lion watches wide-eyed "
             "in the distance; Ogg trips, thrusts, the rabbit dashes "
             "away, and Ogg shrugs — funny miss.",
     "location": "Open ground, spear in hand",
     "sfx": "pop on scene start, boing on the trip"},
    {"narration": "Then they gathered. Berries, roots, and nuts — "
                  "food the whole family could share.",
     "action": "gather", "caption": "Gathering fed the whole family.",
     "shot": "Ogg bends to the berry bush, picks berries one by one, "
             "then holds them up proudly — while a little kid sneaks "
             "in and steals one berry.",
     "location": "Berry bush",
     "sfx": "pop on scene start, boing when the kid steals a berry"},
    {"narration": "And the kids? Babies rode in a sling on mum's back, "
                  "and little ones learned everything by copying the "
                  "grown-ups — and falling over a lot.",
     "action": "kids", "caption": "Kids learned by copying — and falling over!",
     "shot": "Mum carries the baby in a sling while a little kid "
             "tries to hunt with a tiny spear, trips over, then pops "
             "up holding a tiny fish — got one!",
     "location": "Family camp",
     "sfx": "boing on the trip, pop when the fish goes up"},
    {"narration": "At night, fire was everything. Warmth, light, "
                  "protection — and the first stories ever told.",
     "action": "fire", "caption": "Fire was warmth, light, and stories.",
     "shot": "Ogg sits by the fire, warms his hands, looks up at "
             "the stars while the flames flicker.",
     "location": "Campfire at night",
     "sfx": "pop on scene start"},
    {"narration": "Then they slept, early, under the stars. And the "
                  "next morning, it all started again.",
     "action": "sleep", "caption": "Sleep early. Repeat tomorrow.",
     "shot": "Ogg lies under the stars, breathing slowly, 'z's "
             "floating up as the night settles.",
     "location": "Under the stars at night",
     "sfx": "pop on scene start, chime on the payoff"},
]

SYSTEM_PROMPT = (
    "You write 40-second stickman explainer videos. Return ONLY valid JSON, "
    "no markdown, no extra text: "
    '{"scenes": [{"narration": "...", "action": "...", "caption": "...", '
    '"shot": "...", "location": "...", "sfx": "..."}]} '
    "Exactly 6 scenes. Each narration is 1-2 short sentences, 12-20 words. "
    "Each caption is under 8 words. Action is one word from: "
    "wake, hunt, gather, kids, fire, sleep, walk, talk, cook, build, think. "
    "One scene MUST use action 'kids' and be about kids/family: babies "
    "carried in a sling, kids learning by copying adults and falling "
    "over — family-friendly and funny, never graphic or sexual. "
    "Add 2-3 clean visual gags across the video (a trip, a stolen "
    "berry, a surprised face) with a 'boing' or 'pop' sfx cue. "
    "Hunt scenes must include stick animals as second characters: "
    "a rabbit hopping away and a lion walking in the distance. "
    "The hunt is a chase and a funny miss — never gore, never a "
    "kill shown. Scenes should never be one lonely stickman when "
    "the story is about hunting or family. "
    "Shot is one sentence describing what the stickman visibly does. "
    "Location is a short place name. Sfx is one short sound cue "
    "(e.g. 'pop on scene start')."
)


def _groq_script(question: str):
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key:
        return None, "no GROQ_API_KEY set"
    try:
        r = requests.post(GROQ_URL, timeout=60, headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json"},
            json={"model": MODEL, "temperature": 0.7, "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Question: {question}"}]})
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"].strip()
        text = text.strip("`").removeprefix("json").strip()
        data = json.loads(text)
        scenes = data["scenes"]
        assert isinstance(scenes, list) and len(scenes) == 6
        for s in scenes:
            assert s["narration"] and s["caption"] and s["action"]
            s.setdefault("shot", f"Ogg acts out: {s['action']}.")
            s.setdefault("location", "Open ground")
            s.setdefault("sfx", "pop on scene start")
        return {"question": question, "scenes": scenes}, "groq"
    except Exception as e:  # network, bad key, bad JSON -> fallback
        return None, f"groq failed ({type(e).__name__}: {e})"


def get_script(question: str):
    """Return (script, source). Source is 'groq' or 'fallback-template'."""
    script, why = _groq_script(question)
    if script:
        return script, "groq"
    print(f"[script] Groq unavailable: {why} — using built-in template.")
    scenes = [dict(s) for s in FALLBACK_SCENES]
    if "ancient human" not in question.lower():
        scenes[0]["narration"] = (
            f"{question} Let's find out — the simple way, in 30 seconds.")
        scenes[0]["caption"] = question
    return {"question": question, "scenes": scenes}, "fallback-template"
