import re


_REQUIRED_MANIFEST_FIELDS = (
    "source_url",
    "source_commit",
    "asset_path",
    "creator",
    "license",
    "verification_evidence",
)
_REQUIRED_PALETTE = ("pink", "black", "skin", "white")


def validate_manifest(manifest: dict) -> bool:
    if not isinstance(manifest, dict):
        raise ValueError("Asset manifest must be a JSON object.")
    missing = [key for key in _REQUIRED_MANIFEST_FIELDS if not manifest.get(key)]
    if missing:
        raise ValueError("Missing provenance fields: " + ", ".join(missing))
    if manifest["license"] != "CC0-1.0":
        raise ValueError("Only the verified CC0-1.0 source asset is allowed.")
    if not str(manifest["source_url"]).startswith("https://"):
        raise ValueError("Source URL must use HTTPS.")
    if not re.fullmatch(r"[0-9a-f]{40}", str(manifest["source_commit"])):
        raise ValueError("Source commit must be a full immutable 40-character SHA.")
    if not str(manifest["asset_path"]).lower().endswith(".glb"):
        raise ValueError("Source asset must be a GLB file.")
    return True


def validate_config(config: dict) -> bool:
    if not isinstance(config, dict):
        raise ValueError("Avatar config must be a JSON object.")
    palette = config.get("palette")
    if not isinstance(palette, dict):
        raise ValueError("Config is missing its palette.")
    missing = [key for key in _REQUIRED_PALETTE if key not in palette]
    if missing:
        raise ValueError("Missing palette colors: " + ", ".join(missing))
    for name in _REQUIRED_PALETTE:
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(palette[name])):
            raise ValueError(f"Palette color {name!r} must be a six-digit hex value.")

    proportions = config.get("proportions")
    if not isinstance(proportions, dict):
        raise ValueError("Config is missing proportions.")
    for name in ("head", "torso"):
        values = proportions.get(name)
        if not isinstance(values, list) or len(values) != 3:
            raise ValueError(f"Proportion {name!r} must contain three dimensions.")
        if any(not isinstance(value, (int, float)) or value <= 0 for value in values):
            raise ValueError(f"Proportion {name!r} dimensions must be positive numbers.")

    flower = config.get("flower")
    if not isinstance(flower, dict):
        raise ValueError("Config is missing flower settings.")
    if not isinstance(flower.get("petals"), int) or flower["petals"] < 5:
        raise ValueError("The poppy must have at least five petals.")
    if not isinstance(flower.get("radius"), (int, float)) or flower["radius"] <= 0:
        raise ValueError("Flower radius must be positive.")
    return True


def classify_r15(bone_names: list[str]) -> str:
    # The approved base uses a 22-bone Mixamo rig, not Roblox's R15 body rig.
    # A name-based guess is not enough to certify R15 import/animation behavior.
    return "not_verified"


def validate_scene_report(report: dict) -> bool:
    if not isinstance(report, dict):
        raise ValueError("Scene report must be a JSON object.")
    for key in ("mesh_count", "armature_count", "weighted_vertex_count"):
        value = report.get(key)
        if not isinstance(value, int) or value <= 0:
            raise ValueError(f"Scene must contain a positive {key}.")
    return True
