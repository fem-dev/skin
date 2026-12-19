# NIKA Avatar Build

This repository contains the reproducible build pipeline for the NIKA blocky 3D avatar.

## Build outputs

- `nika-avatar.glb` and `nika-avatar.fbx` — original animated Mixamo-rig version.
- `nika-avatar-r15.glb` and `nika-avatar-r15.fbx` — converted version with the standard Roblox R15 humanoid bone names and 15 separate body meshes.
- JSON build and validation reports for both stages.

## Run it

1. Open the **Actions** tab in GitHub.
2. Select **Build NIKA Roblox-style avatar**.
3. Choose **Run workflow**.
4. When the run finishes successfully, open the run and download its artifact.

The workflow runs Python contract tests, installs Blender 4.5.3, downloads the pinned CC0 source rig, builds NIKA geometry, converts the rig, re-imports the exports, and uploads the files only after validation succeeds.

## Character design

The generated avatar has a blocky segmented body, black hair, a five-petal pink poppy, and a pink-and-black outfit. The appearance is generated procedurally from `assets/config/nika_avatar.json`.

## R15 conversion scope

The conversion creates the standard R15 hierarchy:
`Root > HumanoidRootNode > LowerTorso > UpperTorso`, with the head, arm, and leg chains named according to Roblox's standard humanoid specification. It produces 15 separately skinned body meshes and bakes the source motion onto the converted rig.

The automated Blender checks verify the required bone names, one armature, 15 body meshes, weighted vertices, and re-import of GLB/FBX. **Roblox Studio import and in-game animation playback have not been run here**, so the model is not yet certified for a live Roblox game or Marketplace publication. Marketplace-ready layered clothing also requires additional cage meshes and attachments that are outside this build.

## Source and license

The source rig is the free Princess character from [Vuena's CC0 blocky-character sample](https://github.com/Vuena/free-low-poly-characters-cc0), pinned to commit `2c7dcbfcbbc7ebd977e2713c8effc4a635acd363`. The source's README, LICENSE, and LICENSE.txt were inspected. The CC0 dedication applies to that free sample only. See `assets/ATTRIBUTION.md` and `assets/manifest.json`.

Generated binary files are stored as GitHub Actions artifacts rather than committed to this repository.
