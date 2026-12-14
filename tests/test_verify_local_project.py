import importlib.util
from contextlib import closing
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills/agent-handoff/scripts/verify_local_project.py"
)
PROJECT = "595a09e9-501b-456f-914e-eacaf3742a36"
ROOT = r"F:\Work\Handoff"


class VerifyLocalProjectTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("verify_local_project", SCRIPT)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.database = Path(temporary.name) / "desktop.sqlite"
        with closing(sqlite3.connect(self.database, isolation_level=None)) as connection:
            connection.execute("CREATE TABLE settings (scope, key, value)")

    def register(self, roots, *, key=PROJECT, identifier=PROJECT):
        with closing(sqlite3.connect(self.database, isolation_level=None)) as connection:
            connection.execute(
                "INSERT INTO settings VALUES (?, ?, ?)",
                (
                    "desktop", "local-projects",
                    json.dumps({key: {"id": identifier, "rootPaths": roots}}),
                ),
            )

    def test_verified_registered_project_does_not_need_git_metadata(self):
        self.register([ROOT])
        self.assertEqual(
            self.module.verify_project(self.database, PROJECT, r"\\?\f:\WORK\Handoff" + "/"),
            {"projectId": PROJECT, "hostId": "local", "path": ROOT},
        )

    def test_rejects_source_directory_nested_below_project(self):
        self.register([ROOT])
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.module.verify_project(self.database, PROJECT, ROOT + r"\child")

    def test_same_directory_cannot_substitute_for_source_project_id(self):
        self.register([ROOT], key="other-project", identifier="other-project")
        with self.assertRaisesRegex(ValueError, "unique"):
            self.module.verify_project(self.database, PROJECT, ROOT)

        self.register([r"F:\Other"])
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.module.verify_project(self.database, PROJECT, ROOT)

    def test_rejects_drive_relative_path_even_when_registration_matches(self):
        relative = r"F:Work\Handoff"
        self.register([relative])
        with self.assertRaisesRegex(ValueError, "absolute Windows path"):
            self.module.verify_project(self.database, PROJECT, relative)

    def test_rejects_multi_root_project_even_if_one_root_matches(self):
        self.register([ROOT, r"F:\Other"])
        with self.assertRaisesRegex(ValueError, "one root"):
            self.module.verify_project(self.database, PROJECT, ROOT)

    def test_rejects_missing_or_ambiguous_project_identity(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            self.module.verify_project(self.database, PROJECT, ROOT)
        self.register([ROOT])
        self.register([ROOT])
        with self.assertRaisesRegex(ValueError, "unique"):
            self.module.verify_project(self.database, PROJECT, ROOT)

    def test_rejects_registered_key_with_mismatched_embedded_identity(self):
        self.register([ROOT], identifier="different-project")
        with self.assertRaisesRegex(ValueError, "identity"):
            self.module.verify_project(self.database, PROJECT, ROOT)

    def test_does_not_create_missing_database(self):
        path = self.database.parent / "missing.sqlite"
        with self.assertRaises(sqlite3.Error):
            self.module.verify_project(path, PROJECT, ROOT)
        self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
