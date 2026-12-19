# NIKA avatar execution ledger

Plan: docs/superpowers/plans/2026-12-19-nika-roblox-avatar.md

## Rulings
- Ruling: use Vuena's pinned CC0 blocky Princess asset as the rig/animation source instead of the earlier Innerscene anatomical base candidate — it is already blocky, clothed, animated, explicitly CC0 in the free sample repository, and closer to the intended channel avatar; replace its visible mesh with procedural NIKA geometry. Cost if wrong: the Mixamo rig may require additional retargeting before use in Roblox.
- Ruling: report Roblox R15 compatibility as not_verified — the source is a 22-bone Mixamo rig, and a successful Blender export is not proof of Roblox R15 compatibility. Cost if wrong: the avatar may need a separate R15 conversion before Roblox Studio use.
- Ruling: continue with Superpowers and do not claim KnowzCode is initialized — the available GitHub connector can write repository files but cannot run the required local KnowzCode CLI or verify its installation. Cost if wrong: the repository lacks KnowzCode project metadata until the user runs setup in a local shell.

## Task evidence
- Task 1: complete. Added pinned CC0 manifest, attribution, config validation, and tests. Local unittest run: 14 tests passed.
- Task 2: complete. GitHub Actions Blender 4.5.3 build created a 30-mesh NIKA model, retained one 22-bone armature, and preserved ten animation clips.
- Task 3: complete. Blender re-imported both GLB and FBX; validation report passed for both. R15 remains not_verified.
- Task 4: complete. GitHub Actions run 50499172695 completed successfully and uploaded the GLB, FBX, build report, and validation report.

## First-run debugging
- Initial workflow run exposed Blender's script-directory import path issue and Blender's default zero exit code on Python exceptions.
- Added explicit script-directory path setup and --python-exit-code 1 to both Blender invocations.
- Regression tests were observed RED before the fix and GREEN after it; the final workflow run passed all steps.

## Artifact evidence
- Workflow run: https://github.com/fem-dev/skin/actions/runs/50499172695
- Artifact name: nika-avatar-ba63f827a95c4070acfc335811f9dbb1a012965b
- Files: nika-avatar.glb (259604 bytes), nika-avatar.fbx (1926460 bytes), build-report.json, validation-report.json.
- GLB magic header verified as glTF; FBX binary header verified as Kaydara FBX Binary.
- Final review: self-review (no subagent tool).

## R15 conversion continuation
- Added `scripts/convert_to_r15.py`: creates the standard 17-bone hierarchy (15 articulated body-part bones plus Root and HumanoidRootNode), combines NIKA geometry into 15 logical body meshes, and bakes the ten source animation clips onto the converted rig.
- Updated the GitHub Actions workflow to export R15 GLB/FBX and re-import them for validation.
- Added contract tests for the conversion workflow; the Python contract-test step passed in run 16.
- Run 14: conversion completed; validation caught a 16th imported GLB object caused by multi-material/helper geometry.
- Run 15: validation identified an unrecognized Icosphere helper mesh; conversion was updated to remove non-body helper meshes before export.
- Run 16 (commit `9da2473e3c19ff445e764face3ddcd5ba7827bff`) is currently in progress. Do not claim final artifact validation until the run completes.
- Roblox Studio import and in-game animation playback have not been tested. Marketplace cage meshes and the full attachment set are not included.
