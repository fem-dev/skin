import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class WorkflowContractTests(unittest.TestCase):
    def test_workflow_pins_blender_and_source_revision(self):
        workflow = (ROOT / ".github/workflows/build-nika-avatar.yml").read_text()
        self.assertIn("version: 4.5.3", workflow)
        self.assertIn("2c7dcbfcbbc7ebd977e2713c8effc4a635acd363", workflow)

    def test_workflow_validates_exports_before_upload(self):
        workflow = (ROOT / ".github/workflows/build-nika-avatar.yml").read_text()
        self.assertIn("scripts/validate_exports.py", workflow)
        self.assertIn("nika-avatar.glb", workflow)
        self.assertIn("nika-avatar.fbx", workflow)
        self.assertIn("actions/upload-artifact@v4", workflow)


if __name__ == "__main__":
    unittest.main()

    def test_workflow_builds_and_reimports_standard_r15_outputs(self):
        workflow = (ROOT / ".github/workflows/build-nika-avatar.yml").read_text()
        converter = (ROOT / "scripts/convert_to_r15.py").read_text()
        self.assertIn("scripts/convert_to_r15.py", workflow)
        self.assertIn("--r15-glb", workflow)
        self.assertIn("--r15-fbx", workflow)
        self.assertIn('"Root"', converter)
        self.assertIn('"HumanoidRootNode"', converter)
        self.assertIn('"LeftUpperArm"', converter)
        self.assertIn('"RightFoot"', converter)
        self.assertIn('if len(meshes) != 15', converter)
