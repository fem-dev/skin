# Project data contract

All JSON documents include a schema_version string. Reject unknown major versions with an actionable error.

## project.json

    {
      "schema_version": "1.0",
      "title": "Untitled Roblox Short",
      "fps": 30,
      "width": 1080,
      "height": 1920,
      "duration_seconds": 45,
      "language": "en",
      "audio_master": "assets/audio/voice.wav",
      "paths": {"assets":"assets", "scenes":"scenes", "previews":"previews", "renders":"renders", "reports":"reports"}
    }

## shotlist.json
Each shot has stable id, start_seconds, end_seconds, scene, camera preset, actors, action and optional dialogue IDs. Time ranges are half-open [start,end). Shots must be ordered and non-overlapping unless compositing layers are explicit.

## timeline.json
Canonical timing map for audio clips, dialogue/word alignment, captions, expression and gesture cues, sound effects, shot boundaries and transitions. Each item has id, start_seconds and end_seconds. Validate end > start and resolve all references.

## Facial cue example

    {
      "id":"E001", "dialogue_id":"D001",
      "start_seconds":1.2, "end_seconds":2.7,
      "emotion":"surprised", "intensity":0.65, "gaze":"camera",
      "blendshapes":{"brow_raise":0.45,"eye_wide":0.6,"mouth_open":0.25}
    }

Blendshape names are adapter-specific. Clamp weights to [0,1] and provide neutral fallback mappings when a rig lacks a channel.
