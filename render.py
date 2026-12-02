"""Render (v2): per-scene frame sequences -> silent segment mp4s,
concat to the full silent video, then mux the mixed audio track.

Also: probe_duration, mean_volume (volumedetect) and loudnorm stats
for the acceptance pass.
"""
import json
import os
import re
import subprocess


def _run(cmd):
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def probe_duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_format", path], capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


def probe_streams(path: str):
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_streams", "-show_format", path],
        capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def mean_volume_db(path: str):
    """Mean volume in dB from ffmpeg volumedetect (None if no audio)."""
    out = subprocess.run(
        ["ffmpeg", "-i", path, "-af", "volumedetect", "-vn", "-sn", "-dn",
         "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+)\s*dB", out.stderr)
    return float(m.group(1)) if m else None


def encode_frames(frames_dir, out_path, fps=24):
    """Encode a directory of fNNNN.png frames into a silent mp4."""
    _run(["ffmpeg", "-y", "-v", "error",
          "-framerate", str(fps), "-i",
          os.path.join(frames_dir, "f%04d.png"),
          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps),
          "-movflags", "+faststart", out_path])
    return out_path


def concat_segments(seg_files, workdir, out_path):
    lst = os.path.join(workdir, "concat.txt")
    with open(lst, "w") as f:
        for s in seg_files:
            # absolute paths: the concat demuxer resolves entries
            # relative to the list file's own directory
            f.write(f"file '{os.path.abspath(s)}'\n")
    _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
          "-i", lst, "-c", "copy", out_path])
    return out_path


def mux_audio(video_path, audio_path, out_path):
    # audio is already AAC (from the loudnorm mix) — copy it, never
    # re-encode: a second AAC pass adds inter-sample overshoot
    # (measured +0.84 dB peak) and loses quality for nothing.
    _run(["ffmpeg", "-y", "-v", "error", "-i", video_path, "-i", audio_path,
          "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy",
          "-shortest", out_path])
    return out_path


def extract_frames(video_path, times, out_dir):
    """Extract one PNG per time (seconds). Returns list of paths."""
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for i, t in enumerate(times):
        p = os.path.join(out_dir, f"qc_t{t:05.1f}.png")
        _run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.1f}",
              "-i", video_path, "-frames:v", "1", p])
        paths.append(p)
    return paths
