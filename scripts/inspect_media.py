#!/usr/bin/env python3
"""Inspect final media using ffprobe (installed with FFmpeg)."""
import json, shutil, subprocess, sys
def main():
    if len(sys.argv) != 2:
        print("Usage: python scripts/inspect_media.py output.mp4"); return 2
    if not shutil.which("ffprobe"):
        print("ERROR: ffprobe not found; install FFmpeg and add it to PATH."); return 2
    cmd = ["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt","-of","json",sys.argv[1]]
    try:
        raw = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
        data = json.loads(raw)
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print("ERROR:", exc); return 1
    streams = data.get("streams", [])
    video = next((x for x in streams if x.get("codec_type") == "video"), None)
    audio = next((x for x in streams if x.get("codec_type") == "audio"), None)
    errors = []
    if not video: errors.append("No video stream")
    elif (video.get("width"), video.get("height")) != (1080, 1920):
        errors.append(f"Expected 1080x1920, got {video.get('width')}x{video.get('height')}")
    if not audio: errors.append("No audio stream")
    print("Video:", video)
    print("Audio:", audio)
    print("Duration:", data.get("format", {}).get("duration"))
    for e in errors: print("ERROR:", e)
    print(f"Media check: {len(errors)} error(s)")
    return 1 if errors else 0
if __name__ == "__main__": raise SystemExit(main())
