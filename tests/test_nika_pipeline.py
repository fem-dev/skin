import unittest

from scripts.nika_pipeline import (
    validate_manifest,
    validate_config,
    classify_r15,
    validate_scene_report,
)


class ManifestTests(unittest.TestCase):
    def test_accepts_verified_cc0_asset(self):
        manifest = {
            "source_url": "https://github.com/Vuena/free-low-poly-characters-cc0",
            "source_commit": "2c7dcbfcbbc7ebd977e2713c8effc4a635acd363",
            "asset_path": "GLB/blocky_19_princess.glb",
            "creator": "Vuena",
            "license": "CC0-1.0",
            "verification_evidence": "Repository LICENSE and LICENSE.txt inspected",
        }
        self.assertTrue(validate_manifest(manifest))

    def test_rejects_non_cc0_asset(self):
        with self.assertRaises(ValueError):
            validate_manifest({"license": "CC-BY-4.0"})

    def test_rejects_missing_provenance(self):
        with self.assertRaises(ValueError):
            validate_manifest({"license": "CC0-1.0"})


class ConfigTests(unittest.TestCase):
    def test_accepts_nika_palette_and_dimensions(self):
        config = {
            "palette": {
                "pink": "#F28AB2",
                "black": "#17131B",
                "skin": "#F3C6A5",
                "white": "#FFF4F7",
            },
            "proportions": {
                "head": [0.72, 0.72, 0.72],
                "torso": [0.95, 0.48, 0.9],
            },
            "flower": {"petals": 5, "radius": 0.18},
        }
        self.assertTrue(validate_config(config))

    def test_rejects_missing_palette_color(self):
        with self.assertRaises(ValueError):
            validate_config({"palette": {"pink": "#F28AB2"}})

    def test_rejects_non_positive_dimensions(self):
        config = {
            "palette": {
                "pink": "#F28AB2",
                "black": "#17131B",
                "skin": "#F3C6A5",
                "white": "#FFF4F7",
            },
            "proportions": {
                "head": [0, 0.72, 0.72],
                "torso": [0.95, 0.48, 0.9],
            },
            "flower": {"petals": 5, "radius": 0.18},
        }
        with self.assertRaises(ValueError):
            validate_config(config)


class RigAndSceneTests(unittest.TestCase):
    def test_mixamo_skeleton_is_not_claimed_as_roblox_r15(self):
        names = [
            "mixamorig:Hips",
            "mixamorig:Spine",
            "mixamorig:Head",
            "mixamorig:LeftArm",
        ]
        self.assertEqual(classify_r15(names), "not_verified")

    def test_scene_requires_mesh_and_armature(self):
        with self.assertRaises(ValueError):
            validate_scene_report(
                {"mesh_count": 0, "armature_count": 1, "weighted_vertex_count": 1}
            )
        with self.assertRaises(ValueError):
            validate_scene_report(
                {"mesh_count": 1, "armature_count": 0, "weighted_vertex_count": 1}
            )

    def test_scene_requires_weighted_vertices(self):
        with self.assertRaises(ValueError):
            validate_scene_report(
                {"mesh_count": 1, "armature_count": 1, "weighted_vertex_count": 0}
            )


if __name__ == "__main__":
    unittest.main()
