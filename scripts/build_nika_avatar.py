import argparse
import hashlib
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from nika_pipeline import classify_r15, validate_config, validate_manifest, validate_scene_report


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--manifest", default="assets/manifest.json")
    return parser.parse_args(argv)


def read_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def material(name, hex_color):
    rgb = tuple(int(hex_color[index:index + 2], 16) / 255.0 for index in (1, 3, 5))
    mat = bpy.data.materials.new(name=name)
    mat.diffuse_color = (*rgb, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    if shader:
        shader.inputs["Base Color"].default_value = (*rgb, 1.0)
        shader.inputs["Roughness"].default_value = 0.78
    return mat


def normalized_bone_name(name):
    return name.lower().replace("mixamorig:", "").replace("_", "").replace(" ", "")


def find_bone(armature, token):
    target = normalized_bone_name(token)
    for bone in armature.data.bones:
        if normalized_bone_name(bone.name).endswith(target):
            return bone
    return None


def box_vertices(start, end, width, depth):
    axis = (end - start)
    length = axis.length
    if length < 0.025:
        return None
    axis.normalize()
    side = axis.cross(Vector((0.0, 1.0, 0.0)))
    if side.length < 0.001:
        side = axis.cross(Vector((1.0, 0.0, 0.0)))
    side.normalize()
    other = axis.cross(side).normalized()
    center = (start + end) * 0.5
    vertices = []
    for along in (-0.5, 0.5):
        for across in (-0.5, 0.5):
            for depth_sign in (-0.5, 0.5):
                point = center + axis * (along * length) + side * (across * width) + other * (depth_sign * depth)
                vertices.append(tuple(point))
    faces = [
        (0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
        (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3),
    ]
    return vertices, faces


def axis_box_vertices(center, dimensions):
    x, y, z = (dimension * 0.5 for dimension in dimensions)
    cx, cy, cz = center
    vertices = [
        (cx - x, cy - y, cz - z), (cx + x, cy - y, cz - z),
        (cx + x, cy + y, cz - z), (cx - x, cy + y, cz - z),
        (cx - x, cy - y, cz + z), (cx + x, cy - y, cz + z),
        (cx + x, cy + y, cz + z), (cx - x, cy + y, cz + z),
    ]
    faces = [
        (0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
        (1, 5, 6, 2), (2, 6, 7, 3), (4, 0, 3, 7),
    ]
    return vertices, faces


def add_weighted_mesh(armature, bone_name, name, geometry, mat):
    if geometry is None:
        return None
    vertices, faces = geometry
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = armature
    obj.matrix_parent_inverse = Matrix.Identity(4)
    group = obj.vertex_groups.new(name=bone_name)
    group.add(list(range(len(vertices))), 1.0, "REPLACE")
    modifier = obj.modifiers.new(name="NIKA Armature", type="ARMATURE")
    modifier.object = armature
    return obj


def add_segment(armature, token, width, depth, mat, label):
    bone = find_bone(armature, token)
    if bone is None:
        raise RuntimeError("Required source bone is missing: " + token)
    return add_weighted_mesh(
        armature,
        bone.name,
        label,
        box_vertices(bone.head_local, bone.tail_local, width, depth),
        mat,
    )


def add_cube_at(armature, head_bone, name, center, dimensions, mat):
    return add_weighted_mesh(
        armature,
        head_bone.name,
        name,
        axis_box_vertices(center, dimensions),
        mat,
    )


def build_character(armature, config):
    palette = config["palette"]
    mats = {key: material("NIKA_" + key, value) for key, value in palette.items()}

    # Each part is a rigid cuboid weighted to its matching source bone.
    segments = [
        ("Hips", 0.34, 0.28, "black", "NIKA_Hips"),
        ("Spine", 0.42, 0.30, "pink", "NIKA_LowerTorso"),
        ("Spine1", 0.44, 0.31, "pink", "NIKA_UpperTorso"),
        ("Spine2", 0.39, 0.27, "pink", "NIKA_Chest"),
        ("Neck", 0.15, 0.15, "skin", "NIKA_Neck"),
        ("LeftShoulder", 0.20, 0.20, "black", "NIKA_LeftShoulder"),
        ("RightShoulder", 0.20, 0.20, "black", "NIKA_RightShoulder"),
        ("LeftArm", 0.21, 0.21, "pink", "NIKA_LeftUpperArm"),
        ("RightArm", 0.21, 0.21, "pink", "NIKA_RightUpperArm"),
        ("LeftForeArm", 0.18, 0.18, "black", "NIKA_LeftLowerArm"),
        ("RightForeArm", 0.18, 0.18, "black", "NIKA_RightLowerArm"),
        ("LeftHand", 0.16, 0.14, "skin", "NIKA_LeftHand"),
        ("RightHand", 0.16, 0.14, "skin", "NIKA_RightHand"),
        ("LeftUpLeg", 0.27, 0.27, "black", "NIKA_LeftUpperLeg"),
        ("RightUpLeg", 0.27, 0.27, "black", "NIKA_RightUpperLeg"),
        ("LeftLeg", 0.23, 0.23, "black", "NIKA_LeftLowerLeg"),
        ("RightLeg", 0.23, 0.23, "black", "NIKA_RightLowerLeg"),
        ("LeftFoot", 0.22, 0.34, "pink", "NIKA_LeftShoe"),
        ("RightFoot", 0.22, 0.34, "pink", "NIKA_RightShoe"),
    ]
    torso_width, torso_depth, _ = config["proportions"]["torso"]
    for token, width, depth, color, label in segments:
        if token in {"Spine", "Spine1", "Spine2"}:
            width *= torso_width
            depth *= torso_depth
        add_segment(armature, token, width, depth, mats[color], label)

    head = find_bone(armature, "Head")
    if head is None:
        raise RuntimeError("Required source bone is missing: Head")
    head_center = (head.head_local + head.tail_local) * 0.5
    head_dims = config["proportions"]["head"]
    add_cube_at(armature, head, "NIKA_Head", head_center, head_dims, mats["skin"])

    # Simple black block hair cap, rear block, and side locks.
    hx, hy, hz = head_dims
    add_cube_at(armature, head, "NIKA_HairCap",
                head_center + Vector((0.0, 0.0, hz * 0.48)),
                (hx * 1.12, hy * 1.12, hz * 0.28), mats["black"])
    add_cube_at(armature, head, "NIKA_HairBack",
                head_center + Vector((0.0, hy * 0.43, -hz * 0.18)),
                (hx * 0.92, hy * 0.38, hz * 0.86), mats["black"])
    for side in (-1.0, 1.0):
        add_cube_at(armature, head, "NIKA_HairSide",
                    head_center + Vector((side * hx * 0.47, 0.0, -hz * 0.12)),
                    (hx * 0.20, hy * 0.92, hz * 0.72), mats["black"])

    # Five rounded-looking cuboid petals and a warm center make the poppy readable.
    flower_center = head_center + Vector((0.0, -hy * 0.12, hz * 0.72))
    petal_count = config["flower"]["petals"]
    radius = config["flower"]["radius"]
    for index in range(petal_count):
        angle = (2.0 * math.pi * index) / petal_count
        center = flower_center + Vector((math.cos(angle) * radius, math.sin(angle) * radius, 0.0))
        add_cube_at(armature, head, "NIKA_PoppyPetal",
                    center, (radius * 0.92, radius * 0.62, 0.075), mats["pink"])
    add_cube_at(armature, head, "NIKA_PoppyCenter",
                flower_center, (radius * 0.62, radius * 0.62, 0.09), mats["white"])


def main():
    args = parse_args()
    config = read_json(args.config)
    manifest = read_json(args.manifest)
    validate_config(config)
    validate_manifest(manifest)
    with open(args.input, "rb") as source_file:
        if source_file.read(4) != b"glTF":
            raise RuntimeError("Downloaded source is not a valid GLB file.")
    with open(args.input, "rb") as source_file:
        source_sha256 = hashlib.sha256(source_file.read()).hexdigest()
    os.makedirs(args.output_dir, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=args.input)
    armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    if not armatures:
        raise RuntimeError("The pinned source GLB contains no armature.")
    armature = max(armatures, key=lambda item: len(item.data.bones))

    expected = [
        "Hips", "Spine", "Spine1", "Spine2", "Neck", "Head",
        "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand",
        "RightShoulder", "RightArm", "RightForeArm", "RightHand",
        "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase",
        "RightUpLeg", "RightLeg", "RightFoot", "RightToeBase",
    ]
    missing = [name for name in expected if find_bone(armature, name) is None]
    if missing:
        raise RuntimeError("Source rig is missing required Mixamo bones: " + ", ".join(missing))

    # Keep only the rig object and its animation data; replace all source geometry.
    for obj in list(bpy.context.scene.objects):
        if obj != armature:
            bpy.data.objects.remove(obj, do_unlink=True)

    build_character(armature, config)
    animation_names = sorted({action.name for action in bpy.data.actions})
    if not animation_names:
        raise RuntimeError("Source GLB did not provide animation actions.")

    mesh_objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    weighted = sum(
        1 for obj in mesh_objects for vertex in obj.data.vertices if vertex.groups
    )
    scene_report = {
        "mesh_count": len(mesh_objects),
        "armature_count": 1,
        "weighted_vertex_count": weighted,
        "bone_names": [bone.name for bone in armature.data.bones],
        "animation_clips": animation_names,
        "r15_compatibility": classify_r15([bone.name for bone in armature.data.bones]),
        "source_asset": manifest["asset_path"],
        "source_commit": manifest["source_commit"],
        "source_sha256": source_sha256,
    }
    validate_scene_report(scene_report)

    bpy.ops.object.select_all(action="DESELECT")
    armature.select_set(True)
    for obj in mesh_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = armature

    glb_path = os.path.join(args.output_dir, "nika-avatar.glb")
    fbx_path = os.path.join(args.output_dir, "nika-avatar.fbx")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        export_animations=True,
        export_skins=True,
    )
    bpy.ops.export_scene.fbx(
        filepath=fbx_path,
        use_selection=True,
        object_types={"ARMATURE", "MESH"},
        add_leaf_bones=False,
        bake_anim=True,
    )
    report_path = os.path.join(args.output_dir, "build-report.json")
    with open(report_path, "w", encoding="utf-8") as handle:
        json.dump(scene_report, handle, indent=2)
    print(json.dumps(scene_report, indent=2))


if __name__ == "__main__":
    main()
