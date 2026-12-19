# Timeline and acting contract

All timing uses absolute seconds. Frames are derived by round(seconds * fps). Use supplied final voice audio as master. Do not accumulate rounded durations.

Every performance cue includes id, dialogue_id, start_seconds, end_seconds, emotion, intensity, gaze, head pose, body gesture and optional rig-specific facial weights.

Emotion labels: neutral, happy, sad, surprised, confused, worried, determined, angry. Intensity is 0–1. Combine script meaning and vocal delivery; use neutral fallback when confidence is low. Smooth changes rather than randomly switching.

Lip-sync levels:
1. Timed mouth-open approximation — coarse.
2. Viseme mapping — requires phoneme/viseme timing and a compatible rig.
3. Rig-specific facial performance — requires tested jaw/lip/cheek/eye controls.

Report the level actually used. Phrase timestamps are not phoneme-level lip sync.
