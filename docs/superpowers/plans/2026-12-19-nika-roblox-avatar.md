# NIKA Roblox-Style Avatar Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Build a reproducible pipeline that uses a pinned CC0 blocky character rig to generate and validate the NIKA avatar in GLB and FBX formats.

**Architecture:** Download the pinned Princess GLB from the CC0 sample repository, preserve its Mixamo-named 22-bone armature and animation clips, replace the source mesh with procedural blocky NIKA geometry, and export both formats. GitHub Actions runs tests and Blender in headless mode, then uploads validated artifacts.

**Tech Stack:** Blender 4.5.3 headless + Python, GitHub Actions, GLB/glTF, FBX, Python unittest.

**Spec:** docs/superpowers/specs/2026-12-19-nika-roblox-avatar-design.md

## Global Constraints
- Use only the pinned asset at commit 2c7dcbfcbbc7ebd977e2713c8effc4a635acd363 and verify its CC0 1.0 provenance.
- Preserve the 22-bone source armature and animations; generate new rigidly weighted block geometry.
- Do not claim exact Roblox R15 compatibility; report not_verified.
- Do not commit binary model outputs; publish them as CI artifacts.
- Preserve existing repository history and README content while extending documentation.

## Review Focus
- Asset download returns an HTML error or wrong file: verify GLB magic/header and fail.
- Source armature bone names differ: fail with missing-bone report.
- Animation clips are absent after import/export: fail validation.
- Geometry loses weights or armature modifiers: fail validation.
- Blender export/import regression: reopen GLB and FBX and validate both.

---

### Task 1: Asset provenance and testable contracts

**Files:**
- Create: assets/ATTRIBUTION.md
- Create: assets/manifest.json
- Create: scripts/nika_pipeline.py
- Create: tests/test_nika_pipeline.py

**Interfaces:**
- validate_manifest(manifest: dict) -> bool checks source URL, immutable commit, GLB path, creator, CC0-1.0, and verification evidence.
- validate_config(config: dict) -> bool checks palette, positive dimensions, and flower settings.
- classify_r15(bone_names: list[str]) -> str returns not_verified for this Mixamo rig.
- validate_scene_report(report: dict) -> bool requires meshes, an armature, and weighted vertices.

- [ ] **Step 1: Write failing tests** for accepted CC0 provenance, rejected license/provenance, config validation, honest R15 status, and scene integrity.
- [ ] **Step 2: Run tests** and confirm they fail because the module is absent.
- [ ] **Step 3: Implement** the pure validation helpers and manifest.
- [ ] **Step 4: Run the full unittest suite** and confirm all contract tests pass.
- [ ] **Step 5: Commit** provenance and contract validation.

### Task 2: Procedural NIKA geometry and exports

**Files:**
- Create: scripts/build_nika_avatar.py
- Create: assets/config/nika_avatar.json

**Interfaces:**
- CLI: blender -b --python scripts/build_nika_avatar.py -- --input <source.glb> --output-dir <dir> --config assets/config/nika_avatar.json
- Output: nika-avatar.glb, nika-avatar.fbx, build-report.json.
- Keep source armature/actions; replace source meshes with cuboid torso, head, arms, legs, black hair, and five-petal pink flower.
- Every generated body part must have an armature modifier and a full-weight vertex group for its controlling bone.

- [ ] **Step 1: Implement geometry only after Task 1 tests are green.**
- [ ] **Step 2: Run Blender headless build** on the pinned source asset.
- [ ] **Step 3: Inspect build report** for required bones, generated meshes, and preserved animation actions.
- [ ] **Step 4: Commit** the build script and config.

### Task 3: Export validation

**Files:**
- Create: scripts/validate_exports.py
- Create: tests/test_validation_rules.py

**Interfaces:**
- CLI: blender -b --python scripts/validate_exports.py -- --glb <file> --fbx <file> --report <json>.
- Report includes per-format readability, mesh/armature counts, weighted vertex count, animation clip names, and r15_compatibility=not_verified.

- [ ] **Step 1: Write failing tests** for empty scenes, missing armatures, unweighted meshes, and incorrect R15 status.
- [ ] **Step 2: Run tests** and confirm failure.
- [ ] **Step 3: Implement** Blender re-import checks for GLB and FBX.
- [ ] **Step 4: Run tests and validate both exported files.**
- [ ] **Step 5: Commit** validation scripts and tests.

### Task 4: Reproducible GitHub Actions build

**Files:**
- Create: .github/workflows/build-nika-avatar.yml
- Modify: README.md

**Interfaces:**
- Workflow runs on pull requests, pushes to the feature branch/main, and manual dispatch.
- Pin Blender to 4.5.3 and the source asset to the commit above.
- Successful workflow uploads nika-avatar.glb, nika-avatar.fbx, build-report.json, and validation-report.json.

- [ ] **Step 1: Implement** workflow with Python unit tests, pinned Blender installation, source download, build, validation, and artifact upload.
- [ ] **Step 2: Trigger or observe a workflow run** and inspect its logs and artifacts.
- [ ] **Step 3: Update README** with exact run and artifact retrieval instructions.
- [ ] **Step 4: Commit** workflow and documentation.

---

## Self-review
- Spec coverage: provenance (Task 1); NIKA look and rig preservation (Task 2); export integrity and honest R15 status (Task 3); reproducible CI and artifacts (Task 4).
- The source model is used only as a CC0 rig/animation base; its visible mesh is replaced.
- R15 compatibility is explicitly not claimed.
- Blender runtime behavior remains subject to a real GitHub Actions run; no success claim is made before inspecting that run.
