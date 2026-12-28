"""Regression coverage for the exact README privacy projection."""
import hashlib
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("mirror", Path(__file__).with_name("check_mirror.py"))
mirror = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mirror)


class MirrorProjectionTests(unittest.TestCase):
    def setUp(self):
        path = "example-owner/private-source/tree/main/example-space"
        self.original = f"Source: <https://github.com/{path}>\n".encode()
        self.projected = f"Source: `{path}` (private repository; link removed)\n".encode()
        self.lock = {
            "source": mirror.SOURCE,
            "schema": "space-lock/v1",
            "revision": "a" * 40,
            "files": {
                "README.md": {"bytes": len(self.original), "sha256": hashlib.sha256(self.original).hexdigest()},
                "app.py": {"bytes": 4, "sha256": hashlib.sha256(b"x=1\n").hexdigest()},
            },
            "readme_projection": {
                "schema": mirror.README_PROJECTION_SCHEMA,
                "occurrences": 1,
                "rendered_sha256": hashlib.sha256(self.projected).hexdigest(),
            },
        }
        self.files = {"README.md": self.projected, "app.py": b"x=1\n"}

    def test_reviewed_projection_matches_original_source_lock(self):
        mirror.check(self.lock, self.files)

    def test_unrelated_readme_edit_is_rejected(self):
        self.files["README.md"] = b"unreviewed\n" + self.projected
        with self.assertRaisesRegex(ValueError, "rendered README content mismatch"):
            mirror.check(self.lock, self.files)

    def test_other_mirrored_file_is_still_covered(self):
        self.files["app.py"] = b"x=2\n"
        with self.assertRaisesRegex(ValueError, "content mismatch: app.py"):
            mirror.check(self.lock, self.files)

    def test_missing_duplicate_or_altered_projection_fails(self):
        for data in (self.original, self.projected * 2, self.projected.replace(b"removed", b"hidden")):
            with self.subTest(data=data), self.assertRaisesRegex(ValueError, "exactly once"):
                mirror.check(self.lock, {**self.files, "README.md": data})

    def test_original_link_cannot_be_reintroduced_alongside_projection(self):
        self.files["README.md"] += self.original
        self.lock["readme_projection"]["rendered_sha256"] = hashlib.sha256(self.files["README.md"]).hexdigest()
        with self.assertRaisesRegex(ValueError, "original private link"):
            mirror.check(self.lock, self.files)

    def test_unknown_projection_policy_fails(self):
        self.lock["readme_projection"]["schema"] = "unknown-policy/v1"
        with self.assertRaisesRegex(ValueError, "invalid README projection"):
            mirror.check(self.lock, self.files)

    def test_relocking_rendered_digest_cannot_hide_unrelated_edit(self):
        self.files["README.md"] += b"unreviewed\n"
        self.lock["readme_projection"]["rendered_sha256"] = hashlib.sha256(self.files["README.md"]).hexdigest()
        with self.assertRaisesRegex(ValueError, "content mismatch: README.md"):
            mirror.check(self.lock, self.files)

    def test_malformed_projection_metadata_is_rejected(self):
        for value in ([], {}, {**self.lock["readme_projection"], "occurrences": True},
                      {**self.lock["readme_projection"], "rendered_sha256": 1}):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "invalid README projection"):
                mirror.check({**self.lock, "readme_projection": value}, self.files)

    def test_new_or_missing_mirror_paths_fail(self):
        for files in ({"README.md": self.projected}, {**self.files, "extra.txt": b"x"}):
            with self.subTest(files=files), self.assertRaisesRegex(ValueError, "path set"):
                mirror.check(self.lock, files)

    def test_unmodified_historical_lock_remains_supported(self):
        del self.lock["readme_projection"]
        self.files["README.md"] = self.original
        mirror.check(self.lock, self.files)

    def test_local_projection_does_not_pass_without_declaration(self):
        del self.lock["readme_projection"]
        with self.assertRaisesRegex(ValueError, "content mismatch: README.md"):
            mirror.check(self.lock, self.files)


if __name__ == "__main__":
    unittest.main()
