import unittest
from unittest.mock import patch

from update import ARCHIVE, MANIFEST, latest, update

DIGEST = "a" * 64
FORMULA_TEXT = f"""
  url "https://github.com/cliffom/turbo-go/releases/download/v0.9.0/{ARCHIVE}"
  version "0.9.0"
  sha256 "{'b' * 64}"
"""


def release(tag, **flags):
    return dict(tag_name=tag, draft=False, prerelease=False, assets=[
        {"name": MANIFEST, "state": "uploaded"},
        {"name": ARCHIVE, "state": "uploaded", "digest": "sha256:" + DIGEST},
    ]) | flags


class UpdateTests(unittest.TestCase):
    def test_stable_ide_versions_only(self):
        target = release("v0.10.0")
        self.assertEqual(latest([
            release("v0.9.9"), target, release("graphics/v2.0.0"),
            release("v3.0.0", draft=True), release("v4.0.0", prerelease=True),
            release("v5.0.0-beta"), release("v6.0.0/other"),
        ]), target)

    @patch("update.subprocess.check_output", return_value=f"{DIGEST}  {ARCHIVE}\n")
    def test_update_and_retry(self, download):
        target = release("v0.10.0")
        new = update(FORMULA_TEXT, target)
        self.assertIn('/v0.10.0/', new)
        self.assertIn('version "0.10.0"', new)
        self.assertIn(f'sha256 "{DIGEST}"', new)
        self.assertEqual(new, update(new, target))

    @patch("update.subprocess.check_output")
    def test_invalid_manifest(self, download):
        line = f"{DIGEST}  {ARCHIVE}\n"
        for manifest in ["", line * 2, line.replace(DIGEST, "b" * 64), line.strip() + ".bad"]:
            with self.subTest(manifest=manifest), self.assertRaises(ValueError):
                download.return_value = manifest
                update(FORMULA_TEXT, release("v0.10.0"))

    @patch("update.subprocess.check_output", return_value=f"{DIGEST}  {ARCHIVE}\n")
    def test_rejects_downgrade_replacement_and_missing_assets(self, download):
        for target in [release("v0.8.1"), release("v0.9.0"), release("v0.10.0", assets=[])]:
            with self.subTest(target=target), self.assertRaises(ValueError):
                update(FORMULA_TEXT, target)
