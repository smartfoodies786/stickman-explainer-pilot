"""Stickman Explainer v2 — one prompt -> animated stickman video.

Pipeline: script.py (Groq, or built-in fallback) -> storyboard JSON
-> voice.py (edge-tts, gTTS, offline flite, silent) -> animate.py
(24 fps Pillow frames, one fixed character, style palette) ->
render.py (ffmpeg assembly) -> sound.py (code-generated bed + pops,
loudnorm mix) -> qc.py (frame-sampled acceptance pass).

No API key is needed for the demo: without GROQ_API_KEY the built-in
script is used, and voice falls back gracefully. No key ever goes in
the repo or in chat. Free and local: no GPU, no Veo, no paid Flow.

Styles: --style minimal | colorful | classic | whiteboard
(default colorful). Whiteboard demo: python whiteboard_demo.py.
See styles.py for what each one changes. Inspired by the Code Engine
(B) ideas of the Stickman Video Director skill
(https://github.com/kaomei/stickman-video-director, MIT) — our own
code, our own palettes; the skill's paid Model Engine is NOT used.
"""
import argparse
import json
import os
import sys
import time

from animate import FPS, render_scene_frames
from qc import qc_check
from render import (concat_segments, encode_frames, mux_audio,
                    probe_duration)
from script import get_script
from sound import mix_full_audio
from styles import DEFAULT_STYLE, STYLES, get_style
from voice import make_voice


def main() -> int:
    ap = argparse.ArgumentParser(description="Stickman Explainer v2")
    ap.add_argument("question", help="The one question, e.g. "
                    "'What did ancient humans actually do all day?'")
    ap.add_argument("--out", default="out/video.mp4",
                    help="Output mp4 path (default out/video.mp4)")
    ap.add_argument("--workdir", default="out/work",
                    help="Working dir for frames/audio (default out/work)")
    ap.add_argument("--voice", default="en-US-GuyNeural",
                    help="edge-tts voice (default en-US-GuyNeural)")
    ap.add_argument("--style", default=DEFAULT_STYLE,
                    choices=list(STYLES),
                    help="Visual style: minimal, colorful or classic "
                         "(default colorful)")
    ap.add_argument("--scenes", type=int, default=0,
                    help="Render only the first N scenes (0 = all; "
                         "useful for a quick style preview)")
    ap.add_argument("--no-bgm", action="store_true",
                    help="Skip the background-music bed (voice + SFX only)")
    ap.add_argument("--fps", type=int, default=FPS,
                    help=f"Frames per second (default {FPS})")
    ap.add_argument("--skip-qc", action="store_true",
                    help="Skip the frame-sampled acceptance pass")
    args = ap.parse_args()

    style, style_name = get_style(args.style)
    os.makedirs(args.workdir, exist_ok=True)
    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)

    script, script_source = get_script(args.question)
    scenes = script["scenes"]
    if args.scenes:
        scenes = scenes[:args.scenes]
    print(f"[script] source={script_source} scenes={len(scenes)} "
          f"style={style_name} ({style['label']})")

    # ---- voice first: scene durations come from the real audio ----
    t0 = time.time()
    voice_files, durations, voice_sources = [], [], []
    for i, scene in enumerate(scenes, 1):
        audio, voice_source = make_voice(
            scene["narration"], os.path.join(args.workdir, f"scene{i}"),
            voice=args.voice)
        dur = probe_duration(audio)
        voice_files.append(audio)
        durations.append(dur)
        voice_sources.append(voice_source)
        print(f"[scene {i}] action={scene.get('action')} voice={voice_source} "
              f"dur={dur:.1f}s")

    # ---- storyboard JSON: shot, action, caption, duration, sfx ----
    starts, total = [], 0.0
    storyboard = {"question": script["question"], "style": style_name,
                  "style_label": style["label"],
                  "script_source": script_source,
                  "voice_sources": voice_sources, "scenes": []}
    for i, (scene, dur) in enumerate(zip(scenes, durations), 1):
        starts.append(total)
        total += dur
        storyboard["scenes"].append({
            "scene": i, "action": scene.get("action"),
            "shot": scene.get("shot", ""),
            "location": scene.get("location", ""),
            "caption": scene.get("caption", ""),
            "narration": scene.get("narration", ""),
            "sfx": scene.get("sfx", ""),
            "start_s": round(starts[-1], 2), "duration_s": round(dur, 2),
        })
    sb_path = os.path.join(args.workdir, "storyboard.json")
    with open(sb_path, "w", encoding="utf-8") as f:
        json.dump(storyboard, f, indent=2, ensure_ascii=False)
    print(f"[storyboard] {sb_path} total={total:.1f}s")

    # ---- animated frames + per-scene silent segments ----
    seg_files = []
    for i, (scene, dur) in enumerate(zip(scenes, durations), 1):
        fdir = os.path.join(args.workdir, f"frames_s{i}")
        frames = render_scene_frames(scene, style, i, len(scenes), dur,
                                     fdir)
        seg = os.path.join(args.workdir, f"seg{i}.mp4")
        encode_frames(fdir, seg, fps=args.fps)
        seg_files.append(seg)
        print(f"[render] scene {i}: {len(frames)} frames "
              f"({dur:.1f}s @ {args.fps}fps) -> {seg}")

    silent = os.path.join(args.workdir, "silent.mp4")
    concat_segments(seg_files, args.workdir, silent)

    # ---- audio: voice + bed + pops + gag boings, loudnorm ----
    # v3 gag moments (fractions of their scene): hunt trip 0.36,
    # berry steal 0.47, kid trip 0.56 — a boing lands on each.
    gag_frac = {"hunt": 0.36, "gather": 0.47, "kids": 0.56}
    gag_times = [starts[i] + gag_frac[s["action"]] * dur
                 for i, (s, dur) in enumerate(zip(scenes, durations))
                 if s.get("action") in gag_frac]
    audio_mix = os.path.join(args.workdir, "mix.m4a")
    mix_full_audio(voice_files, starts, total, args.workdir, audio_mix,
                   with_bgm=not args.no_bgm, gag_times=gag_times)
    mux_audio(silent, audio_mix, args.out)
    print(f"[done] {args.out} ({total:.1f}s, {len(scenes)} scenes, "
          f"style={style_name}, script={script_source}) "
          f"in {time.time() - t0:.0f}s")
    print("Storyboard JSON:", sb_path)

    if not args.skip_qc:
        report = qc_check(args.out, storyboard["scenes"], args.workdir)
        print("[qc] mean volume: "
              f"{report['mean_volume_db']} dB "
              f"(None = silent audio)")
        for s in report["scenes"]:
            flag = "OK " if s["motion_ok"] else "FAIL"
            print(f"[qc] scene {s['scene']} ({s['action']}): "
                  f"motion diff={s['motion_mean_abs_diff']} [{flag}]")
        print("[qc] contact sheet:", report["contact_sheet"])
        print("[qc] read the contact sheet frames visually before "
              "shipping — numbers alone do not pass a video.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
