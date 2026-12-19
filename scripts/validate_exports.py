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


def main():
    args = parse_args()
    results = [
        import_and_validate(args.glb, "GLB"),
        import_and_validate(args.fbx, "FBX"),
    ]
    report = {
        "status": "passed",
        "r15_compatibility": "not_verified",
        "formats": results,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
    with open(args.report, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
