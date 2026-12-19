import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class BlenderScriptImportPathTests(unittest.TestCase):
    def test_build_script_adds_its_directory_to_python_path(self):
        source = (ROOT / "scripts/build_nika_avatar.py").read_text()
        self.assertIn("sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))", source)

    def test_validator_adds_its_directory_to_python_path(self):
        source = (ROOT / "scripts/validate_exports.py").read_text()
        self.assertIn("sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))", source)

    def test_workflow_fails_on_blender_python_exceptions(self):
        workflow = (ROOT / ".github/workflows/build-nika-avatar.yml").read_text()
        self.assertGreaterEqual(workflow.count("--python-exit-code 1"), 2)


if __name__ == "__main__":
    unittest.main()
