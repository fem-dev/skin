#!/usr/bin/env python3
"""Validate a Roblox Story Shorts project (Python standard library only)."""
import json, sys
from pathlib import Path

errors, warnings = [], []
def error(s): errors.append(s)
def warn(s): warnings.append(s)
def read_json(path):
    try: return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError: error(f"Missing {path.name}")
    except (UnicodeDecodeError, json.JSONDecodeError) as exc: error(f"{path.name}: {exc}")
    return None
def isnum(x): return isinstance(x, (int, float)) and not isinstance(x, bool)
def interval(obj, label, duration):
    a, b = obj.get("start_seconds"), obj.get("end_seconds")
    if not isnum(a) or not isnum(b): error(f"{label}: times must be numeric"); return
    if a < 0 or b <= a: error(f"{label}: invalid interval [{a}, {b})")
    if b > duration + 1e-6: error(f"{label}: ends beyond project duration")

def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    for name in ("project.json", "script.md", "shotlist.json", "timeline.json"):
        if not (root / name).is_file(): error(f"Missing {name}")
    if errors: return report()
    p, s, t = (read_json(root / n) for n in ("project.json", "shotlist.json", "timeline.json"))
    if any(x is None for x in (p, s, t)): return report()
    if p.get("schema_version") != "1.0": error("project schema_version must be 1.0")
    fps, w, h, duration = p.get("fps"), p.get("width"), p.get("height"), p.get("duration_seconds")
    if not isnum(fps) or fps <= 0: error("fps must be positive")
    if not isinstance(w, int) or not isinstance(h, int) or w <= 0 or h <= 0: error("width/height must be positive integers")
    elif w / h >= 1: warn("Output is not portrait")
    if not isnum(duration) or duration <= 0: error("duration_seconds must be positive"); duration = 0
    if t.get("schema_version") != "1.0": error("timeline schema_version must be 1.0")
    if t.get("fps") != fps: error("timeline fps differs from project")
    if t.get("duration_seconds") != duration: error("timeline duration differs from project")
    shots = s.get("shots")
    if not isinstance(shots, list) or not shots: error("shotlist.shots must be a non-empty array"); shots = []
    ids, last_end = set(), 0
    for shot in shots:
        sid = shot.get("id")
        if not sid or sid in ids: error(f"Missing/duplicate shot id: {sid}")
        ids.add(sid)
        interval(shot, f"shot {sid}", duration)
        a, b = shot.get("start_seconds"), shot.get("end_seconds")
        if isnum(a) and isnum(b):
            if a < last_end - 1e-6: error(f"shot {sid}: overlap or unordered")
            last_end = b
        for key in ("scene_id", "shot_size", "camera", "actors"):
            if key not in shot: error(f"shot {sid}: missing {key}")
    if shots and last_end < duration - .05: warn("Shot list ends before project duration")
    for group in ("audio", "dialogue", "captions", "performance", "sound_effects"):
        items = t.get(group, [])
        if not isinstance(items, list): error(f"timeline.{group} must be an array"); continue
        seen = set()
        for item in items:
            iid = item.get("id")
            if not iid or iid in seen: error(f"{group}: missing/duplicate id {iid}")
            seen.add(iid); interval(item, f"{group} {iid}", duration)
            if group == "performance":
                v = item.get("intensity")
                if not isnum(v) or not 0 <= v <= 1: error(f"performance {iid}: intensity must be 0..1")
    master = p.get("audio_master")
    if master:
        target = (root / master).resolve()
        if root not in target.parents and target != root: error("audio_master escapes project root")
        elif not target.exists(): warn(f"audio_master not present yet: {master}")
    return report()

def report():
    for x in warnings: print("WARN:", x)
    for x in errors: print("ERROR:", x)
    print(f"\nValidation: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0
if __name__ == "__main__": raise SystemExit(main())
