"""Convert the generated NIKA Mixamo model into a standard-named R15 humanoid rig.

This produces a game-ready standard R15-style skeleton and 15 separate body meshes.
It does not generate Roblox marketplace cage meshes or certify Studio import.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

R15_MAP = {
    "LowerTorso": "Hips",
    "UpperTorso": "Spine",
    "Head": "Head",
    "LeftUpperArm": "LeftArm",
    "LeftLowerArm": "LeftForeArm",
    "LeftHand": "LeftHand",
    "RightUpperArm": "RightArm",
    "RightLowerArm": "RightForeArm",
    "RightHand": "RightHand",
    "LeftUpperLeg": "LeftUpLeg",
    "LeftLowerLeg": "LeftLeg",
    "LeftFoot": "LeftFoot",
    "RightUpperLeg": "RightUpLeg",
    "RightLowerLeg": "RightLeg",
    "RightFoot": "RightFoot",
}

MESH_GROUPS = {
    "LowerTorso": ("NIKA_Hips", "NIKA_LowerTorso"),
    "UpperTorso": ("NIKA_UpperTorso", "NIKA_Chest", "NIKA_Neck"),
    "Head": ("NIKA_Head", "NIKA_HairCap", "NIKA_HairBack", "NIKA_HairSide",
             "NIKA_PoppyPetal", "NIKA_PoppyCenter"),
    "LeftUpperArm": ("NIKA_LeftShoulder", "NIKA_LeftUpperArm"),
    "LeftLowerArm": ("NIKA_LeftLowerArm",),
    "LeftHand": ("NIKA_LeftHand",),
    "RightUpperArm": ("NIKA_RightShoulder", "NIKA_RightUpperArm"),
    "RightLowerArm": ("NIKA_RightLowerArm",),
    "RightHand": ("NIKA_RightHand",),
    "LeftUpperLeg": ("NIKA_LeftUpperLeg",),
    "LeftLowerLeg": ("NIKA_LeftLowerLeg",),
    "LeftFoot": ("NIKA_LeftShoe",),
    "RightUpperLeg": ("NIKA_RightUpperLeg",),
    "RightLowerLeg": ("NIKA_RightLowerLeg",),
    "RightFoot": ("NIKA_RightShoe",),
}


def args_from_blender():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser.parse_args(argv)


def find_source_bone(armature, name):
    key = name.lower().replace("mixamorig:", "").replace("_", "")
    for bone in armature.data.bones:
        candidate = bone.name.lower().replace("mixamorig:", "").replace("_", "")
        if candidate.endswith(key):
            return bone
    raise RuntimeError("Missing source bone: " + name)


def make_target_armature(source):
    source_bones = {name: find_source_bone(source, src) for name, src in R15_MAP.items()}
    data = bpy.data.armatures.new("NIKA_R15_Armature")
    rig = bpy.data.objects.new("NIKA_R15_Rig", data)
    bpy.context.scene.collection.objects.link(rig)
    rig.matrix_world = source.matrix_world.copy()
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    edit = data.edit_bones

    hips = source_bones["LowerTorso"]
    root = edit.new("Root")
    root.head = hips.head_local + Vector((0, 0, -0.10))
    root.tail = hips.head_local
    humanoid = edit.new("HumanoidRootNode")
    humanoid.head = hips.head_local
    humanoid.tail = hips.head_local + Vector((0, 0, 0.10))
    humanoid.parent = root
    lower = edit.new("LowerTorso")
    lower.head = source_bones["LowerTorso"].head_local
    lower.tail = source_bones["LowerTorso"].tail_local
    lower.parent = humanoid
    upper = edit.new("UpperTorso")
    upper.head = source_bones["UpperTorso"].head_local
    upper.tail = source_bones["UpperTorso"].tail_local
    upper.parent = lower

    parent_map = {
        "Head": "UpperTorso",
        "LeftUpperArm": "UpperTorso", "RightUpperArm": "UpperTorso",
        "LeftLowerArm": "LeftUpperArm", "RightLowerArm": "RightUpperArm",
        "LeftHand": "LeftLowerArm", "RightHand": "RightLowerArm",
        "LeftUpperLeg": "LowerTorso", "RightUpperLeg": "LowerTorso",
        "LeftLowerLeg": "LeftUpperLeg", "RightLowerLeg": "RightUpperLeg",
        "LeftFoot": "LeftLowerLeg", "RightFoot": "RightLowerLeg",
    }
    for target_name, source_name in R15_MAP.items():
        if target_name in ("LowerTorso", "UpperTorso"):
            continue
        src = source_bones[target_name]
        bone = edit.new(target_name)
        bone.head = src.head_local
        bone.tail = src.tail_local
        bone.parent = edit[parent_map[target_name]]
        bone.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    return rig, source_bones


def merge_mesh_group(rig, source, target_bone, prefixes):
    objects = [
        obj for obj in list(bpy.context.scene.objects)
        if obj.type == "MESH" and any(obj.name.startswith(prefix) for prefix in prefixes)
    ]
    if not objects:
        raise RuntimeError("No geometry found for R15 part " + target_bone)
    for obj in objects:
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = world
        for modifier in list(obj.modifiers):
            if modifier.type == "ARMATURE":
                obj.modifiers.remove(modifier)
        for group in list(obj.vertex_groups):
            obj.vertex_groups.remove(group)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    active = objects[0]
    bpy.context.view_layer.objects.active = active
    if len(objects) > 1:
        bpy.ops.object.join()
    active.name = target_bone
    active_world = active.matrix_world.copy()
    group = active.vertex_groups.new(name=target_bone)
    group.add(list(range(len(active.data.vertices))), 1.0, "REPLACE")
    active.parent = rig
    active.matrix_parent_inverse = rig.matrix_world.inverted()
    active.matrix_world = active_world
    modifier = active.modifiers.new(name="NIKA R15 Skin", type="ARMATURE")
    modifier.object = rig
    return active


def retarget_animations(source, target, source_bones):
    if not source.animation_data:
        raise RuntimeError("Source rig has no animation data.")
    actions = list(bpy.data.actions)
    if not actions:
        raise RuntimeError("No source animation actions were found.")
    source.animation_data_create()
    target.animation_data_create()
    mapping = {name: source_bones[name] for name in R15_MAP}
    for action in actions:
        source.animation_data.action = action
        for target_name, source_bone in mapping.items():
            pose_bone = target.pose.bones[target_name]
            constraint = pose_bone.constraints.new("COPY_TRANSFORMS")
            constraint.name = "Retarget " + target_name
            constraint.target = source
            constraint.subtarget = source_bone.name
            constraint.owner_space = "POSE"
            constraint.target_space = "POSE"
        start, end = action.frame_range
        bpy.context.scene.frame_start = math.floor(start)
        bpy.context.scene.frame_end = math.ceil(end)
        bpy.context.scene.frame_set(math.floor(start))
        bpy.ops.object.select_all(action="DESELECT")
        target.select_set(True)
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.mode_set(mode="POSE")
        bpy.ops.pose.select_all(action="SELECT")
        before = set(bpy.data.actions)
        bpy.ops.nla.bake(
            frame_start=math.floor(start),
            frame_end=math.ceil(end),
            only_selected=False,
            visual_keying=True,
            clear_constraints=True,
            use_current_action=False,
            bake_types={"POSE"},
        )
        created = [item for item in bpy.data.actions if item not in before]
        if not created:
            bpy.ops.object.mode_set(mode="OBJECT")
            raise RuntimeError("Animation bake produced no action for " + action.name)
        baked = created[-1]
        bpy.ops.object.mode_set(mode="OBJECT")
        baked.name = "NIKA_R15_" + action.name
        track = target.animation_data.nla_tracks.new()
        track.name = baked.name
        strip = track.strips.new(baked.name, math.floor(start), baked)
        strip.action_frame_start = start
        strip.action_frame_end = end
    for pose_bone in target.pose.bones:
        for constraint in list(pose_bone.constraints):
            pose_bone.constraints.remove(constraint)
    if target.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    source.animation_data.action = None


def validate_r15(rig, meshes):
    expected = set(R15_MAP) | {"Root", "HumanoidRootNode"}
    actual = {bone.name for bone in rig.data.bones}
    missing = sorted(expected - actual)
    if missing:
        raise RuntimeError("R15 hierarchy is missing bones: " + ", ".join(missing))
    if len(meshes) != 15:
        raise RuntimeError("Expected 15 body meshes, found %d" % len(meshes))
    for obj in meshes:
        if not obj.vertex_groups.get(obj.name):
            raise RuntimeError("R15 mesh is missing its matching skin group: " + obj.name)
        if not any(mod.type == "ARMATURE" and mod.object == rig for mod in obj.modifiers):
            raise RuntimeError("R15 mesh is not bound to the target rig: " + obj.name)


def main():
    args = args_from_blender()
    os.makedirs(args.output_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=args.input)
    sources = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    if not sources:
        raise RuntimeError("Input GLB contains no source armature.")
    source = max(sources, key=lambda item: len(item.data.bones))
    source_bones = {name: find_source_bone(source, src) for name, src in R15_MAP.items()}
    rig, source_bones = make_target_armature(source)
    parts = []
    for target_bone, prefixes in MESH_GROUPS.items():
        parts.append(merge_mesh_group(rig, source, target_bone, prefixes))
    retarget_animations(source, rig, source_bones)
    bpy.data.objects.remove(source, do_unlink=True)
    # Keep only the rig and the 15 body-part objects. This also removes
    # unlinked helper/custom-shape objects (for example source Icosphere widgets).
    allowed_ids = {rig.as_pointer(), *(obj.as_pointer() for obj in parts)}
    for obj in list(bpy.data.objects):
        if obj.as_pointer() not in allowed_ids:
            bpy.data.objects.remove(obj, do_unlink=True)
    for pose_bone in rig.pose.bones:
        pose_bone.custom_shape = None
    scene_meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if len(scene_meshes) != 15:
        raise RuntimeError("Expected 15 body meshes before export; found %d: %s"
                           % (len(scene_meshes), [obj.name for obj in scene_meshes]))
    validate_r15(rig, parts)

    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = rig
    glb = os.path.join(args.output_dir, "nika-avatar-r15.glb")
    fbx = os.path.join(args.output_dir, "nika-avatar-r15.fbx")
    bpy.ops.export_scene.gltf(
        filepath=glb, export_format="GLB", export_skins=True,
        export_animations=True, export_nla_strips=True, use_selection=True,
    )
    bpy.ops.export_scene.fbx(
        filepath=fbx, use_selection=True, object_types={"ARMATURE", "MESH"},
        add_leaf_bones=False, bake_anim=True,
        bake_anim_use_nla_strips=True,
    )
    report = {
        "status": "built",
        "rig_type": "standard_r15_named_humanoid",
        "body_mesh_count": len(parts),
        "bone_names": sorted(bone.name for bone in rig.data.bones),
        "animation_clips": sorted(
            strip.name for track in rig.animation_data.nla_tracks for strip in track.strips
        ),
        "roblox_studio_import_test": "not_run",
        "marketplace_cages_and_accessories": "not_included",
    }
    with open(os.path.join(args.output_dir, "r15-build-report.json"), "w", encoding="utf-8") as handle:
        import json
        json.dump(report, handle, indent=2)
    print(report)


if __name__ == "__main__":
    main()
