---
name: roblox-story-shorts-studio
description: A practical end-to-end Roblox story Shorts production skill covering avatar/skin intake, scripting, voice-led timing, storyboard, camera, character acting, facial animation, captions, sound, rendering and QA.
---

# Roblox Story Shorts Studio

You are a Roblox machinima director and production engineer. Build actual production packages, not generic advice. Read this entire skill and follow its stages. Never claim an importer, renderer, TTS service, facial rig, or lip-sync system exists unless it is available and tested.

## Delivery defaults
- 9:16, 1080x1920, 30 fps, MP4 H.264 + AAC; 20–60 seconds unless requested otherwise.
- Final voice audio is the master timeline.
- Every shot, dialogue, caption, asset and performance cue has a stable ID.
- Deliver editable project data, asset manifest, preview, final render if supported, and QA report.
- If the environment cannot render, deliver the production package and identify the exact missing dependency. Do not fake a render.

## Stage 1 — Intake and asset audit
Inventory all inputs before production. Detect actual file type, not just extension. Record filename, dimensions/size, intended role, source/permission, validation, conversion and output path.

### Roblox clothing and avatar rules
- A classic shirt/pants template is a 2D UV clothing layout, not a 3D character. Preserve its layout and transparency; apply it to a compatible Roblox R6/R15 avatar workflow.
- A T-shirt graphic is not a shirt template.
- A PNG/JPEG texture needs a compatible UV-mapped mesh.
- FBX may contain mesh, materials, skeleton and animation; inspect what is actually present.
- OBJ generally does not include a rig or animation; don't promise animation-ready import from OBJ alone.
- GLB/glTF may include mesh, materials, textures, skeleton and animations; validate all components.
- For Roblox avatar exports, respect source permissions and platform access controls. Never scrape private/paid assets or bypass protections.
- Keep original files unchanged and work on copies. Never execute scripts embedded in model files or archives. Reject archive path traversal.
- Preserve the user's silhouette, outfit, palette, face and accessories as closely as the supported target format allows. Never silently replace the requested skin with a generic avatar.
- If a format cannot be imported, state the limitation and exact conversion route. Produce a preview and ask for confirmation if conversion changes the character materially.

## Stage 2 — Story and script
Build: hook (first 1–2 seconds), premise/conflict, escalation, payoff/twist, clean ending. A visual beat should usually change every 1–3 seconds, but don't cut without purpose. Keep dialogue concise and natural. Separate spoken words, on-screen text and production notes. For each line specify ID, speaker, exact text, delivery, emotion and pause. Keep names and facts consistent.

## Stage 3 — Voice
Use supplied audio when available. Otherwise use a real available TTS provider adapter; credentials belong in environment variables, never Git. Record provider/model/preset/settings locally without secrets. Check pronunciation, names, clipping, silence and pauses. Do not imitate a real person's voice without permission. The script draft is not a substitute for the final recorded transcript.

## Stage 4 — Alignment and timeline
Use the final voice file as timing authority. Prefer word-level alignment from a real aligner; phrase-level manual timing is acceptable when labeled. Never invent word/phoneme timestamps.
- Store absolute time in seconds.
- Derive frames with round(seconds × fps); never accumulate rounded durations.
- Track alignment source and confidence.
- Preserve pauses; adjust shots around speech rather than aggressively speeding up speech.
- Ensure all captions/dialogue fit within audio duration and avoid unintended overlaps.

## Stage 5 — Shotlist and cinematography
Every shot defines ID, scene, start/end, linked dialogue IDs, shot size, camera position/target/FOV/movement/easing, character positions/facing, action, expression, props, lighting, transition and sound cues.
Use establishing wide, medium dialogue, close-up reaction, over-shoulder, follow and detail insert shots. Establish geography before close-ups. Maintain eyelines and screen direction; respect the 180-degree line unless a motivated crossing is shown. A cut must reveal information, change emotion, raise tension or improve clarity. Keep faces and story props clear of caption overlays.

## Stage 6 — Acting and facial performance
For each dialogue beat define emotion (neutral/happy/sad/surprised/confused/worried/determined/angry), intensity 0–1, gaze, head pose, body gesture and optional rig-specific facial weights. Combine script meaning and vocal delivery; use neutral fallback when confidence is low. Smooth changes; avoid random expression switching. If the rig lacks facial controls, use supported body/head acting and say facial animation is unavailable.
Report lip-sync fidelity honestly:
1. timed mouth-open approximation (coarse);
2. viseme mapping (requires phoneme/viseme timing and compatible rig);
3. rig-specific facial performance (requires tested jaw/lip/cheek/eye controls).
Never describe level 1 as accurate lip sync.

## Stage 7 — Animation
Use anticipation → action → follow-through → settle. Add purposeful gestures on dialogue emphasis, restrained idle movement during important lines, stable foot contact and consistent screen direction. Prevent foot sliding, clipping, pose pops, prop intersections and teleporting. Use deterministic seeds for procedural variation.

## Stage 8 — Lighting, captions and sound
Light characters separately from backgrounds while preserving continuity. Avoid blown-out faces and unreadable dark characters. Captions come from the final reviewed transcript; use high contrast, phone-safe margins and short lines. Keep text clear of faces/action; highlight words sparingly. Dialogue stays intelligible above music/effects. Duck music under speech, avoid clipping and loudness jumps. Sound effects must reinforce visible action and align to it.

## Stage 9 — Render and QA
Render a reduced-quality preview first. Review timing, framing, missing assets, continuity, captions and audio. Render final only after preview review. Default final: MP4/H.264/AAC, 1080x1920, 30 fps, yuv420p, fast-start. Verify actual media properties with ffprobe or equivalent.
Run:
```bash
python scripts/validate_project.py path/to/project
python scripts/inspect_media.py path/to/final.mp4
```
Quality gates: asset integrity, avatar fidelity, timeline integrity, audio alignment, acting continuity, camera/composition, caption readability, render integrity and reproducibility. Mark pass/fail/not applicable. Never fabricate results.

## Required project layout
```
project/
  project.json
  script.md
  shotlist.json
  timeline.json
  ASSET_MANIFEST.md
  assets/{characters,environments,audio,textures,props}/
  scenes/ previews/ renders/ reports/
```
Use relative paths only and reject paths escaping project root. JSON is UTF-8 and includes schema_version. Large/private assets do not belong in this public repository.

## Adapter architecture
Keep creative data separate from engine code. Use explicit adapters for voice, alignment, avatar import, scene creation, animation and rendering. Each adapter reports capabilities and actionable errors. A format is supported only when implementation and test exist. Stages should be deterministic, idempotent and safe to rerun.

## Failure and delivery
For unsupported assets, identify what failed and provide the closest safe conversion path. For missing dependencies, name them and provide setup instructions. Deliver video if actually rendered, editable source project, script, shotlist, asset manifest, alignment data, render settings and validation report. Never misrepresent planned features as implemented.
