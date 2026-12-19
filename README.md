# NIKA Avatar Build

This repository contains the reproducible build pipeline for the NIKA blocky 3D avatar.

## What it creates

- `nika-avatar.glb` — animated glTF binary.
- `nika-avatar.fbx` — FBX export.
- `build-report.json` — source rig, bone, animation, and source fingerprint details.
- `validation-report.json` — fresh Blender re-import checks for both formats.

## Run it

1. Open the **Actions** tab in GitHub.
2. Select **Build NIKA Roblox-style avatar**.
3. Choose **Run workflow**.
4. When the run finishes successfully, open the run and download the `nika-avatar-<commit>` artifact.

The workflow runs Python contract tests, installs Blender 4.5.3, downloads the pinned source GLB, builds the NIKA geometry, re-imports both exports, and uploads the files only after validation succeeds.

## Character design

The generated avatar has a blocky segmented body, black hair, a five-petal pink poppy, and a pink-and-black outfit. The appearance is generated procedurally from `assets/config/nika_avatar.json`.

## Rig compatibility

The source asset has a 22-bone Mixamo-named humanoid rig and includes animation clips. This is useful for general animation, but it is **not the Roblox R15 rig**. The build report therefore states `r15_compatibility: not_verified`. Do not treat the exported model as Roblox R15-ready without a separate rig conversion and an import/animation test in Roblox Studio.

## Source and license

The source rig is the free Princess character from [Vuena's CC0 blocky-character sample](https://github.com/Vuena/free-low-poly-characters-cc0), pinned to commit `2c7dcbfcbbc7ebd977e2713c8effc4a635acd363`. The source's README, LICENSE, and LICENSE.txt were inspected. The CC0 dedication applies to that free sample only. See [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md) and [assets/manifest.json](assets/manifest.json).

Generated binary files are stored as GitHub Actions artifacts rather than committed to this repository.
