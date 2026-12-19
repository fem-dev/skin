# NIKA Roblox-Style Avatar Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Build a reproducible pipeline that converts a verified CC0 humanoid base into the blocky NIKA avatar and exports validated GLB and FBX files.

**Architecture:** A Blender Python pipeline downloads or receives a pinned CC0 source asset, inspects it, creates the blocky NIKA appearance while retaining/adapting a humanoid rig, and exports both formats. GitHub Actions runs the pipeline and publishes artifacts; Python validation checks the generated files and rig metadata.

**Tech Stack:** Blender headless + Python, GitHub Actions, GLB/glTF, FBX, pytest or Blender-run validation scripts.

**Spec:** docs/superpowers/specs/2026-12-19-nika-roblox-avatar-design.md

## Global Constraints
- Use only an asset whose downloadable license is verified; prefer CC0.
- Do not claim exact Roblox R15 compatibility without passing structural and animation checks.
- Do not commit generated binary model files through the text-only GitHub file API.
- Pin external asset URLs/versions and Blender version; record provenance and license.
- Preserve the existing README and repository history.

## Review Focus
- Asset source changes or download failures: fail closed with a clear message.
- License ambiguity or mismatch: block asset use and do not package it.
- Unexpected armature/bone naming or missing skin weights: fail validation.
- Blender export/import regression: reopen both exports and validate non-empty mesh and armature.
- CI environment/version drift: pin Blender and report its version in logs.

---

### Task 1: Repository scaffolding and asset provenance

**Files:**
- Create: assets/ATTRIBUTION.md
- Create: scripts/inspect_source.py
- Create: tests/test_asset_manifest.py
- Modify: README.md

**Interfaces:**
- assets/ATTRIBUTION.md records source URL, creator, SPDX license, retrieval date, and verification evidence.
- scripts/inspect_source.py accepts a local GLB path and prints machine-readable JSON containing mesh count, armature/bone names, skin-weight presence, and scene bounds.

- [ ] **Step 1: Write failing tests** for missing provenance fields, non-CC0 license, absent source URL, and malformed asset metadata.
- [ ] **Step 2: Run tests** and confirm they fail before implementation.
- [ ] **Step 3: Implement** manifest parsing and source inspection; do not download/use a model until its actual file license is verified.
- [ ] **Step 4: Run tests** and confirm manifest validation passes/fails for the intended cases.
- [ ] **Step 5: Commit** the provenance gate and inspection utility.

### Task 2: NIKA avatar build pipeline

**Files:**
- Create: scripts/build_nika_avatar.py
- Create: assets/config/nika_avatar.json
- Create: tests/test_avatar_config.py

**Interfaces:**
- build_nika_avatar.py --input <source.glb> --output-dir <dir> --config assets/config/nika_avatar.json returns exit code 0 on success and non-zero on any failed precondition/export.
- Config defines palette, accessory placement, hair, outfit, scale, and block-body proportions; visual values are data, not hard-coded in geometry functions.

- [ ] **Step 1: Write failing config tests** for required palette keys, valid dimensions, and accessory/material names.
- [ ] **Step 2: Run tests** and confirm failure.
- [ ] **Step 3: Implement** Blender-side construction/adaptation: blocky segmented torso, head, arms, legs; black hair; pink poppy; pink/black outfit. Preserve/adapt source rig and skin weights; if the source skeleton cannot support the intended joints safely, stop rather than exporting a misleading rig.
- [ ] **Step 4: Run Blender headless build** on a verified fixture asset and confirm both exports are created.
- [ ] **Step 5: Commit** the pipeline and config.

### Task 3: Export and rig validation

**Files:**
- Create: scripts/validate_exports.py
- Create: tests/test_validation_rules.py

**Interfaces:**
- validate_exports.py --glb <file> --fbx <file> --report <json> emits a JSON report and exits non-zero if any required check fails.
- Report includes format readability, mesh/armature counts, bone names/hierarchy, weighted vertices, and an explicit r15_compatibility value of verified, not_verified, or failed.

- [ ] **Step 1: Write failing tests** for empty files, missing armature, unweighted meshes, broken hierarchy, and honest R15 status.
- [ ] **Step 2: Run tests** and confirm failure.
- [ ] **Step 3: Implement** Blender import/reopen checks and rig assertions. Treat a generic humanoid skeleton as not verified R15.
- [ ] **Step 4: Validate** known-good and intentionally-invalid fixtures.
- [ ] **Step 5: Commit** validation scripts and tests.

### Task 4: Reproducible GitHub Actions build

**Files:**
- Create: .github/workflows/build-nika-avatar.yml
- Create: requirements-test.txt
- Modify: README.md

**Interfaces:**
- Workflow supports manual dispatch and runs on relevant changes to scripts/config.
- Successful workflow uploads nika-avatar.glb, nika-avatar.fbx, and validation-report.json as artifacts.
- Failed license, build, or validation checks fail the workflow and do not publish model artifacts.

- [ ] **Step 1: Write workflow/config tests** for pinned Blender version, required validation invocation, and artifact paths.
- [ ] **Step 2: Run tests** and confirm failure.
- [ ] **Step 3: Implement** the workflow with pinned tool versions, cache only safe dependencies, and upload artifacts only after validation.
- [ ] **Step 4: Run the workflow** on GitHub Actions and inspect its logs/artifacts; do not claim success until the run is observed.
- [ ] **Step 5: Commit** workflow and usage documentation.

---

## Self-review
- Spec coverage: license/provenance (Task 1); NIKA look and rig adaptation (Task 2); export integrity and honest R15 status (Task 3); reproducible CI and artifacts (Task 4).
- Step granularity: each task separates failing tests, implementation, verification, and commit.
- Type/interface consistency: CLI flags and report fields are defined at the owning task.
- Review focus: all five principal failure classes are assigned to explicit tests/validation.
- Proportion: four independently reviewable tasks; no binary assets are embedded in this plan.
