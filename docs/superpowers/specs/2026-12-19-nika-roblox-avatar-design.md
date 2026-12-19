# NIKA Roblox-Style Avatar — Design Specification

**Status:** Implemented and CI-validated; R15 compatibility not verified  
**Date:** 2026-12-19  
**Repository:** fem-dev/skin

## Goal
Create a reusable, animated, Roblox-inspired 3D avatar for the NIKA channel, using a legally reusable blocky character rig and a reproducible GitHub Actions build.

## Character requirements
- Clearly blocky Roblox-inspired proportions and segmented body silhouette.
- Black hair; pink poppy flower accessory on the head, matching the channel's existing visual identity.
- Pink-and-black outfit.
- Female-presenting stylization without realistic body proportions being a design target.
- Neutral pose suitable for animation and preview.

## Rig and export requirements
- Produce GLB and FBX artifacts.
- Preserve the source humanoid armature and animation clips.
- Generate new blocky body geometry and rigidly weight each part to its corresponding source bone.
- Source rig is a 22-bone Mixamo-named humanoid rig, not Roblox R15. Report R15 as not verified; do not imply exact Roblox avatar compatibility.
- Validate file existence, non-zero size, mesh/armature presence, weighted vertices, animation clips, and export readability.

## Approved base asset
- Repository: https://github.com/Vuena/free-low-poly-characters-cc0
- Pinned source commit: 2c7dcbfcbbc7ebd977e2713c8effc4a635acd363
- Asset path: GLB/blocky_19_princess.glb
- Creator: Vuena
- License: CC0 1.0 Universal
- Evidence: source repository README, LICENSE, and LICENSE.txt were inspected. README identifies eight rigged blocky characters sharing a 22-bone Mixamo-compatible skeleton and ten animations; LICENSE.txt explicitly dedicates this free sample pack under CC0.
- The build retains the source Princess armature/actions but discards the source character mesh and procedurally creates the NIKA block geometry. This avoids inheriting the source character's appearance.

## Asset and licensing policy
- Fetch the source GLB from the immutable commit URL, not a mutable branch.
- Record the source URL, creator, commit, asset path, CC0 identifier, and computed SHA-256 in the build report.
- The CC0 dedication applies to the free sample repository only, not the creator's separate paid pack.
- Do not commit generated binary model files; publish them as GitHub Actions artifacts.
- If the asset cannot be fetched, the rig bone mapping differs, or animation data is absent, fail the build rather than silently substituting another asset.

## Technical approach
- Use Blender headless mode and Python.
- Import the pinned source GLB, preserve its armature and actions, remove its visible mesh objects, and generate segmented cuboid geometry weighted to the source bones.
- Add black block hair and a five-petal pink poppy attached to the head bone.
- Export GLB and FBX.
- Use GitHub Actions with a pinned Blender version to run tests, build, re-import both exports, validate the scene, and upload artifacts.

## Acceptance criteria
1. Pinned source asset and CC0 provenance are recorded.
2. Build is reproducible from a clean GitHub Actions runner.
3. GLB and FBX are produced and can be reopened by Blender.
4. Avatar has the NIKA visual elements and blocky silhouette.
5. Validation confirms meshes, armature, weights, and animation clips.
6. R15 status is honestly reported as not verified.
7. README explains how to run the build and retrieve artifacts.
