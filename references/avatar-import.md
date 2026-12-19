# Avatar / skin import guide

Identify the real file type before selecting an importer.

- Classic shirt/pants template: 2D clothing UV layout, not a complete 3D body or face. Apply through a compatible Roblox clothing workflow.
- T-shirt graphic: front-facing image, not a shirt template.
- PNG/JPEG texture: requires a compatible UV-mapped mesh.
- FBX: inspect whether it actually contains mesh, materials, skeleton and animation.
- OBJ: commonly mesh/UV only; rigging and animation may require a separate stage.
- GLB/glTF: inspect mesh, materials, textures, skeleton and animations.
- Roblox avatar export: check source permissions and preserve accessories/layered clothing only when target pipeline supports them.

Acceptance checklist:
- [ ] File type and size verified
- [ ] Original preserved
- [ ] Mesh and texture references resolve
- [ ] UVs, scale and orientation checked
- [ ] Skeleton and bind pose checked if present
- [ ] Materials and transparency checked
- [ ] Silhouette/outfit compared to source
- [ ] Preview approved
- [ ] Conversion and limitations recorded

Never run scripts embedded in model/archive files. Reject archive entries that escape the extraction directory. Never bypass platform access controls.
