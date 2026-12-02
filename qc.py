"""Acceptance pass (v2) — frame-sampled QC on the actual MP4.

From the Stickman Video Director skill's QA rules: inspect the
encoded video, not the plan. This checks:
  1. Motion: two frames 1s apart mid-scene must actually differ
     (a slideshow or frozen render fails). Mean abs pixel diff
     is reported per scene; anything under 0.5 is suspicious.
  2. Frames: one PNG per scene (mid-scene) + one at 0.5s into
     scene 1, saved for a human visual read (clipping, text
     overlap, leg angles). A contact sheet is built for that read.
  3. Audio: mean volume via volumedetect (must not be silent).

Visual judgement itself is human — this script produces the
evidence and the numbers; a person reads the contact sheet.
"""
import os

from PIL import Image

from render import extract_frames, mean_volume_db


def _mean_abs_diff(p1, p2):
    a = Image.open(p1).convert("L").resize((180, 320))
    b = Image.open(p2).convert("L").resize((180, 320))
    import math
    pa, pb = list(a.getdata()), list(b.getdata())
    return sum(abs(x - y) for x, y in zip(pa, pb)) / len(pa)


def qc_check(video_path, scenes, workdir):
    """scenes: list of dicts with 'duration' (s). Returns report dict."""
    os.makedirs(workdir, exist_ok=True)
    starts, total = [], 0.0
    for s in scenes:
        starts.append(total)
        total += s["duration_s"]

    report = {"video": video_path, "total_s": round(total, 2),
              "scenes": [], "mean_volume_db": mean_volume_db(video_path)}

    # one mid-scene frame per scene (the visual sample)
    mid_times = [starts[i] + scenes[i]["duration_s"] / 2
                 for i in range(len(scenes))]
    sample_times = [0.5] + mid_times
    frames = extract_frames(video_path, sample_times,
                            os.path.join(workdir, "qc_frames"))

    # motion: two frames 1s apart, mid-scene
    motion_frames = []
    for i, s in enumerate(scenes):
        mid = starts[i] + s["duration_s"] / 2
        t1 = max(starts[i] + 0.3, mid - 0.5)
        t2 = min(starts[i] + s["duration_s"] - 0.2, mid + 0.5)
        motion_frames += [t1, t2]
    mpaths = extract_frames(video_path, motion_frames,
                            os.path.join(workdir, "qc_motion"))

    for i, s in enumerate(scenes):
        diff = _mean_abs_diff(mpaths[2 * i], mpaths[2 * i + 1])
        report["scenes"].append({
            "scene": i + 1, "action": s.get("action"),
            "duration_s": round(s["duration_s"], 2),
            "motion_mean_abs_diff": round(diff, 2),
            "motion_ok": diff > 0.5,
            "sample_frame": frames[i + 1],
        })

    # contact sheet: scene-1 early frame + one mid frame per scene
    thumbs = [Image.open(p) for p in frames]
    tw, th = 180, 320
    cols = len(thumbs)
    sheet = Image.new("RGB", (cols * tw, th), (255, 255, 255))
    for j, im in enumerate(thumbs):
        sheet.paste(im.resize((tw, th)), (j * tw, 0))
    sheet_path = os.path.join(workdir, "qc-contact-sheet.png")
    sheet.save(sheet_path)
    report["contact_sheet"] = sheet_path
    report["sample_frames"] = frames
    return report
