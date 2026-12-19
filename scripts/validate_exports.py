import argparse
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from nika_pipeline import classify_r15, validate_scene_report


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--glb", required=True)
    parser.add_argument("--fbx", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--r15-glb")
    parser.add_argument("--r15-fbx")
    return parser.parse_args(argv)


def inspect_current_scene(label):
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    weighted = sum(
        1 for obj in meshes for vertex in obj.data.vertices if vertex.groups
    )
    bones = [bone.name for armature in armatures for bone in armature.data.bones]
    animations = sorted({action.name for action in bpy.data.actions})
    result = {
        "format": label,
        "mesh_count": len(meshes),
        "armature_count": len(armatures),
        "weighted_vertex_count": weighted,
        "bone_names": bones,
        "animation_clips": animations,
        "r15_compatibility": classify_r15(bones),
    }
    validate_scene_report(result)
    if not animations:
        raise ValueError(label + " export contains no animation clips.")
    return result


def import_and_validate(path, label):
    if not os.path.isfile(path) or os.path.getsize(path) < 16:
        raise ValueError(label + " export is missing or unexpectedly small.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if label == "GLB":
        bpy.ops.import_scene.gltf(filepath=path)
    else:
        bpy.ops.import_scene.fbx(filepath=path, use_anim=True)
    return inspect_current_scene(label)


def inspect_r15(path, label):
    if not os.path.isfile(path) or os.path.getsize(path) < 16:
        raise ValueError(label + " R15 export is missing or unexpectedly small.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if label == "R15 GLB":
        bpy.ops.import_scene.gltf(filepath=path)
    else:
        bpy.ops.import_scene.fbx(filepath=path, use_anim=True)
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    if len(armatures) != 1:
        raise ValueError(label + " must contain exactly one armature.")
    expected = {
        "Root", "HumanoidRootNode", "LowerTorso", "UpperTorso", "Head",
        "LeftUpperArm", "LeftLowerArm", "LeftHand",
        "RightUpperArm", "RightLowerArm", "RightHand",
        "LeftUpperLeg", "LeftLowerLeg", "LeftFoot",
        "RightUpperLeg", "RightLowerLeg", "RightFoot",
    }
    rig = armatures[0]
    actual = {bone.name for bone in rig.data.bones}
    missing = sorted(expected - actual)
    if missing:
        raise ValueError(label + " is missing standard R15 bones: " + ", ".join(missing))
    expected_parts = {
        "LowerTorso", "UpperTorso", "Head",
        "LeftUpperArm", "LeftLowerArm", "LeftHand",
        "RightUpperArm", "RightLowerArm", "RightHand",
        "LeftUpperLeg", "LeftLowerLeg", "LeftFoot",
        "RightUpperLeg", "RightLowerLeg", "RightFoot",
    }
    # Blender may split one multi-material glTF mesh into several objects on re-import.
    # Validate the 15 logical body-part names rather than the importer object count.
    skinned_meshes = [
        obj for obj in meshes
        if any(mod.type == "ARMATURE" and mod.object == armatures[0] for mod in obj.modifiers)
    ]
    logical_parts = {obj.name.split(".")[0] for obj in skinned_meshes}
    missing_parts = sorted(expected_parts - logical_parts)
    if missing_parts or len(skinned_meshes) != 15:
        helpers = [obj.name for obj in meshes if obj not in skinned_meshes]
        raise ValueError(
            label + " skinned body-part set mismatch; missing=%s skinned=%s unskinned_helpers=%s"
            % (missing_parts, sorted(logical_parts), helpers)
        )
    # Non-skinned helper meshes may be emitted by Blender's glTF importer for
    # source custom-shape widgets. They are not avatar body parts.
    weighted = sum(1 for obj in skinned_meshes for vertex in obj.data.vertices if vertex.groups)
    if weighted <= 0:
        raise ValueError(label + " contains no skinned vertices.")
    animations = sorted({action.name for action in bpy.data.actions})
    if not animations:
        raise ValueError(label + " contains no retargeted animation clips.")
    return {
        "format": label,
        "logical_body_part_count": len(logical_parts),
        "skinned_body_mesh_count": len(skinned_meshes),
        "unskinned_helper_meshes": [obj.name for obj in meshes if obj not in skinned_meshes],
        "imported_mesh_object_count": len(meshes),
        "armature_count": len(armatures),
        "weighted_vertex_count": weighted,
        "animation_clips": animations,
        "required_bones_present": True,
    }


def main():
    args = parse_args()
    results = [
        import_and_validate(args.glb, "GLB"),
        import_and_validate(args.fbx, "FBX"),
    ]
    r15_results = []
    if args.r15_glb:
        r15_results.append(inspect_r15(args.r15_glb, "R15 GLB"))
    if args.r15_fbx:
        r15_results.append(inspect_r15(args.r15_fbx, "R15 FBX"))
    report = {
        "status": "passed",
        "r15_compatibility": "standard_r15_structure_verified" if len(r15_results) == 2 else "not_verified",
        "formats": results,
        "r15_formats": r15_results,
        "roblox_studio_import_test": "not_run",
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
    with open(args.report, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
