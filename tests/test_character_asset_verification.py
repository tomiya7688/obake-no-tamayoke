import contextlib
import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import verify_character_assets


class CharacterAssetVerificationTests(unittest.TestCase):
    def test_matching_missing_and_changed_file(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            asset = root / "original" / "example.png"
            asset.parent.mkdir()
            asset.write_bytes(b"original")
            expected = hashlib.sha256(b"original").hexdigest()
            with (
                patch.object(
                    verify_character_assets,
                    "EXPECTED_SHA256",
                    {"original/example.png": expected},
                ),
                contextlib.redirect_stdout(io.StringIO()),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                self.assertTrue(verify_character_assets.verify(root))
                asset.write_bytes(b"modified")
                self.assertFalse(verify_character_assets.verify(root))
                asset.unlink()
                self.assertFalse(verify_character_assets.verify(root))

    def test_license_allows_lf_or_crlf_but_not_changed_text(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            license_file = root / "LICENSE.md"
            expected = hashlib.sha256(b"first\nsecond\n").hexdigest()
            with (
                patch.object(
                    verify_character_assets, "EXPECTED_SHA256", {"LICENSE.md": expected}
                ),
                contextlib.redirect_stdout(io.StringIO()),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                for content in (b"first\nsecond\n", b"first\r\nsecond\r\n"):
                    license_file.write_bytes(content)
                    self.assertTrue(verify_character_assets.verify(root))
                license_file.write_bytes(b"changed\nsecond\n")
                self.assertFalse(verify_character_assets.verify(root))


if __name__ == "__main__":
    unittest.main()
