"""Story-led sound, code-generated (v2).

From the Stickman Video Director skill's sound system, adapted to
what this free local pipeline can actually do — no licensed music
library, no recorded Foley. Three layers, voice always in front:

1. Ambience bed: a quiet sine-chord pad (196 + 247 + 294 Hz, slow
   swell), generated with ffmpeg's aevalsrc. ~-28 dB under the voice.
2. Action SFX: a short soft "pop" at every scene start (caption
   reveal) and a warm two-note chime on the final scene's payoff.
   Both are sine blips with exponential decay — clearly synthetic,
   but they mark the beat instead of silence.
3. Voice: untouched original TTS, mixed in front.

Final mix is loudness-normalised with ffmpeg loudnorm (target
-16 LUFS integrated, -1.5 dBTP ceiling — the skill's working
starting point for web video). Voice intelligibility is checked
with volumedetect after the mix.
"""
import os
import subprocess

BED_EXPR = (
    "(0.045*sin(2*PI*196*t)+0.035*sin(2*PI*246.9*t)"
    "+0.035*sin(2*PI*293.7*t))*(0.7+0.3*sin(2*PI*0.08*t))"
)
POP_EXPR = "0.5*sin(2*PI*880*t)*exp(-28*t)"
CHIME_EXPR = ("(0.35*sin(2*PI*523.25*t)+0.25*sin(2*PI*783.99*t))"
              "*exp(-4*t)")
# v3 "boing": rising-pitch sine sweep for the visual gags (trip,
# stolen berry, kid falling over) — clearly synthetic, marks the joke.
BOING_EXPR = "0.4*sin(2*PI*(250*t+150*t*t))*exp(-6*t)"


def _run(cmd):
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def make_bed(duration, out_path):
    """Quiet chord pad, exactly `duration` seconds, mono 44.1k WAV."""
    _run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
          "-i", f"aevalsrc={BED_EXPR}:s=44100:d={duration:.2f}",
          "-ac", "1", out_path])
    return out_path


def make_pop(out_path):
    _run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
          "-i", f"aevalsrc={POP_EXPR}:s=44100:d=0.25",
          "-ac", "1", out_path])
    return out_path


def make_chime(out_path):
    _run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
          "-i", f"aevalsrc={CHIME_EXPR}:s=44100:d=1.2",
          "-ac", "1", out_path])
    return out_path


def make_boing(out_path):
    _run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
          "-i", f"aevalsrc={BOING_EXPR}:s=44100:d=0.6",
          "-ac", "1", out_path])
    return out_path


def mix_full_audio(voice_files, scene_starts, total_dur, workdir,
                   out_path, with_bgm=True, gag_times=None):
    """Mix per-scene voice clips (delayed to their scene starts) +
    bed + pops + final chime, then loudnorm to -16 LUFS / -1.5 dBTP.

    voice_files: list of audio paths, one per scene.
    scene_starts: list of start times (s), same order.
    gag_times: optional list of seconds where a 'boing' lands (v3).
    Returns out_path (m4a/AAC)."""
    bed = os.path.join(workdir, "bed.wav")
    pop = os.path.join(workdir, "pop.wav")
    chime = os.path.join(workdir, "chime.wav")
    boing = os.path.join(workdir, "boing.wav")
    make_bed(total_dur + 0.5, bed)
    make_pop(pop)
    make_chime(chime)
    make_boing(boing)

    inputs = []
    filters = []
    # inputs: 0..n-1 voices, n = bed, n+1 = pop, n+2 = chime, n+3 = boing
    for vf in voice_files:
        inputs += ["-i", vf]
    inputs += ["-i", bed, "-i", pop, "-i", chime, "-i", boing]
    n = len(voice_files)

    mix_inputs = []
    for i, start in enumerate(scene_starts):
        ms = int(start * 1000)
        filters.append(
            f"[{i}:a]adelay={ms}|{ms},apad=whole_dur={total_dur + 0.5:.2f}[v{i}]")
        mix_inputs.append(f"[v{i}]")
    # bed, quiet under everything (skipped with --no-bgm)
    if with_bgm:
        filters.append(f"[{n}:a]volume=0.5,apad=whole_dur={total_dur + 0.5:.2f}[bed]")
        mix_inputs.append("[bed]")
    # one pop per scene start
    for j, start in enumerate(scene_starts):
        ms = int(start * 1000)
        filters.append(
            f"[{n + 1}:a]adelay={ms}|{ms},apad=whole_dur={total_dur + 0.5:.2f}[p{j}]")
        mix_inputs.append(f"[p{j}]")
    # chime on the last scene's start (the payoff)
    ms = int(scene_starts[-1] * 1000)
    filters.append(
        f"[{n + 2}:a]adelay={ms}|{ms},apad=whole_dur={total_dur + 0.5:.2f}[ch]")
    mix_inputs.append("[ch]")
    # v3: one boing per gag moment (trip, stolen berry, kid falling)
    for j, gt in enumerate(gag_times or []):
        ms = int(gt * 1000)
        filters.append(
            f"[{n + 3}:a]adelay={ms}|{ms},apad=whole_dur={total_dur + 0.5:.2f}[b{j}]")
        mix_inputs.append(f"[b{j}]")

    # normalize=1 divides by the input count, so the summed voice +
    # bed + pops can never clip above 0 dBFS before loudnorm; the
    # loudnorm stage then restores the programme to -16 LUFS.
    # (normalize=0 summed the layers and clipped: peak +0.84 dB.)
    amix = "".join(mix_inputs) + \
        f"amix=inputs={len(mix_inputs)}:normalize=1:duration=longest[mix]"
    filters.append(amix)
    # loudnorm ALWAYS runs (v6 fix): with_bgm=False used to skip it
    # and leave the amix normalize=1 division (~-17 dB for 7 inputs)
    # in place — the whiteboard demo measured -35.8 dB mean. Only
    # the bed is optional; the level restore is not.
    filters.append("[mix]loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    fc = ";".join(filters)
    _run(["ffmpeg", "-y", "-v", "error", *inputs,
          "-filter_complex", fc, "-map", "[out]",
          "-t", f"{total_dur + 0.3:.2f}",
          "-c:a", "aac", "-b:a", "128k", out_path])
    return out_path
