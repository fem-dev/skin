# Roblox Story Shorts Studio

A practical Roblox machinima / Shorts production skill with project templates and validation scripts.

## Start
1. Copy `templates/project/` into a working folder.
2. Add permitted source assets under `assets/` and fill in the manifest.
3. Edit the script, shot list, project settings and timeline.
4. Run `python scripts/validate_project.py path/to/project`.
5. If FFmpeg is installed, inspect a render with `python scripts/inspect_media.py output.mp4`.

This repository is a production skill and toolkit, not a bundled Roblox renderer, avatar converter, TTS service or animation engine. It requires the agent to detect real tool availability and state limitations honestly. See SKILL.md.
