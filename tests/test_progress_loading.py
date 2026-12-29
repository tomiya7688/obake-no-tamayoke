import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

import main


class ProgressLoadingTests(unittest.TestCase):
    def test_corrupt_files_are_read_without_modification(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            path = Path(directory) / "progress.json"
            for data in (b"\xff", b"[" * 2000, b"1" * 5000):
                with self.subTest(data=data[:10]):
                    path.write_bytes(data)
                    with patch.object(main, "SAVE_PATH", path):
                        self.assertFalse(main.Game.load_progress())
                    self.assertEqual(path.read_bytes(), data)

    def test_loads_only_explicit_true(self):
        for contents, expected in (
            ('{"extra_unlocked": true}', True),
            ('{"extra_unlocked": false}', False),
            ('{"extra_unlocked": 1}', False),
            ("[]", False),
            ("{", False),
        ):
            with (
                self.subTest(contents=contents),
                patch.object(
                    main.SAVE_PATH.__class__, "read_text", return_value=contents
                ),
            ):
                self.assertEqual(main.Game.load_progress(), expected)

    def test_invalid_utf8_and_missing_file_do_not_prevent_startup(self):
        errors = (
            UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte"),
            FileNotFoundError(),
        )
        for error in errors:
            with (
                self.subTest(error=error),
                patch.object(main.SAVE_PATH.__class__, "read_text", side_effect=error),
            ):
                self.assertFalse(main.Game.load_progress())
