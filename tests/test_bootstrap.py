import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import bootstrap


class EnvironmentSetupTests(unittest.TestCase):
    def test_build_bundles_character_directory(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            assets = root / "assets" / "characters"
            assets.mkdir(parents=True)
            (assets / "LICENSE.md").write_text("test license", encoding="utf-8")
            with (
                patch.object(sys, "argv", ["bootstrap.py", "--build"]),
                patch.object(bootstrap, "ROOT", root),
                patch.object(bootstrap, "prepare"),
                patch.object(bootstrap, "run") as run,
                patch("tools.verify_character_assets.verify", return_value=True),
            ):
                self.assertEqual(bootstrap.main(), 0)
                arguments = run.call_args_list[-1].args
                self.assertEqual(arguments.count("--add-data"), 1)
                self.assertIn(f"{assets / 'LICENSE.md'}:assets/characters", arguments)
                (assets / "runtime").mkdir(parents=True)
                (assets / "original").mkdir()
                run.reset_mock()
                self.assertEqual(bootstrap.main(), 0)
                arguments = run.call_args_list[-1].args
                self.assertEqual(arguments.count("--add-data"), 3)
                self.assertIn(
                    f"{assets / 'runtime'}:assets/characters/runtime", arguments
                )
                self.assertIn(
                    f"{assets / 'original'}:assets/characters/original", arguments
                )

    def test_build_reports_missing_character_license(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            with (
                patch.object(sys, "argv", ["bootstrap.py", "--build"]),
                patch.object(bootstrap, "ROOT", Path(directory)),
                patch.object(bootstrap, "prepare"),
                patch.object(bootstrap, "run") as run,
            ):
                self.assertEqual(bootstrap.main(), 1)
                run.assert_not_called()

    def test_build_rejects_modified_character_assets(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            assets = root / "assets" / "characters"
            assets.mkdir(parents=True)
            (assets / "LICENSE.md").write_text("test license", encoding="utf-8")
            with (
                patch.object(sys, "argv", ["bootstrap.py", "--build"]),
                patch.object(bootstrap, "ROOT", root),
                patch.object(bootstrap, "prepare"),
                patch.object(bootstrap, "run") as run,
                patch("tools.verify_character_assets.verify", return_value=False),
            ):
                self.assertEqual(bootstrap.main(), 1)
                run.assert_not_called()

    def test_build_subprocess_uses_project_scratch_and_cache(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            with (
                patch.object(bootstrap, "ROOT", root),
                patch.object(bootstrap.subprocess, "run") as process,
            ):
                bootstrap.run("python", "-m", "pip", "--version")
                environment = process.call_args.kwargs["env"]
                self.assertEqual(environment["TEMP"], str(root / "build" / "temp"))
                self.assertEqual(environment["TMP"], environment["TEMP"])
                self.assertEqual(
                    environment["PIP_CACHE_DIR"], str(root / "build" / "pip-cache")
                )
                self.assertTrue((root / "build" / "temp").is_dir())
                self.assertEqual(
                    environment["PYINSTALLER_CONFIG_DIR"],
                    str(root / "build" / "pyinstaller-cache"),
                )

    def test_import_probe_uses_project_environment(self):
        with (
            patch.object(
                bootstrap, "subprocess_environment", return_value={"TEMP": "E:/scratch"}
            ),
            patch.object(bootstrap.subprocess, "run") as process,
        ):
            process.return_value.returncode = 0
            self.assertTrue(bootstrap.available("pygame"))
            self.assertEqual(process.call_args.kwargs["env"], {"TEMP": "E:/scratch"})

    def test_ensurepip_environment_and_fallback(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            python = root / "interpreter.txt"
            python.touch()
            requirements = root / "requirements.txt"
            requirements.write_text("pygame-ce==2.5.8\n")
            marker = root / "requirements.sha256"
            marker.write_text(hashlib.sha256(requirements.read_bytes()).hexdigest())
            for result in (0, 1):
                with (
                    self.subTest(ensurepip_exit=result),
                    patch.multiple(
                        bootstrap,
                        ROOT=root,
                        PYTHON=python,
                        REQUIREMENTS=requirements,
                        MARKER=marker,
                    ),
                    patch.object(
                        bootstrap,
                        "available",
                        side_effect=lambda module: module != "pip",
                    ),
                    patch.object(bootstrap.subprocess, "run") as ensure,
                    patch.object(bootstrap, "run") as fallback,
                ):
                    ensure.return_value.returncode = result
                    bootstrap.prepare()
                    self.assertEqual(
                        ensure.call_args.kwargs["env"]["TEMP"],
                        str(root / "build" / "temp"),
                    )
                    if result:
                        fallback.assert_called_once_with(
                            sys.executable,
                            "-m",
                            "pip",
                            "--python",
                            str(python),
                            "install",
                            "pip",
                        )
                    else:
                        fallback.assert_not_called()

    def test_development_tools_use_shared_installer(self):
        with (
            patch.object(sys, "argv", ["bootstrap.py", "--dev"]),
            patch.object(bootstrap, "prepare") as prepare,
            patch.object(bootstrap, "run") as installer,
        ):
            self.assertEqual(bootstrap.main(), 0)
            prepare.assert_called_once()
            installer.assert_called_once_with(
                str(bootstrap.PYTHON),
                "-m",
                "pip",
                "install",
                "-r",
                str(bootstrap.ROOT / "requirements-dev.txt"),
            )

    def test_retry_and_requirement_changes(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            python = root / "interpreter.txt"
            python.touch()
            requirements = root / "requirements.txt"
            requirements.write_text("pygame-ce>=2.5.7,<3\n")
            marker = root / "requirements.sha256"
            with (
                patch.multiple(
                    bootstrap, PYTHON=python, REQUIREMENTS=requirements, MARKER=marker
                ),
                patch.object(bootstrap, "available", return_value=True),
                patch.object(bootstrap, "run") as install,
            ):
                install.side_effect = subprocess.CalledProcessError(1, "pip")
                with self.assertRaises(subprocess.CalledProcessError):
                    bootstrap.prepare()
                self.assertFalse(marker.exists())
                install.side_effect = None
                bootstrap.prepare()
                self.assertEqual(
                    marker.read_text(),
                    hashlib.sha256(requirements.read_bytes()).hexdigest(),
                )
                install.reset_mock()
                bootstrap.prepare()
                install.assert_not_called()
                requirements.write_text("pygame-ce==2.5.8\n")
                bootstrap.prepare()
                install.assert_called_once()

    def test_missing_package_repaired_even_with_current_marker(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            python = root / "interpreter.txt"
            python.touch()
            requirements = root / "requirements.txt"
            requirements.write_text("pygame-ce\n")
            marker = root / "requirements.sha256"
            marker.write_text(hashlib.sha256(requirements.read_bytes()).hexdigest())
            with (
                patch.multiple(
                    bootstrap, PYTHON=python, REQUIREMENTS=requirements, MARKER=marker
                ),
                patch.object(
                    bootstrap, "available", side_effect=lambda module: module == "pip"
                ),
                patch.object(bootstrap, "run") as install,
            ):
                bootstrap.prepare()
                install.assert_called_once()


if __name__ == "__main__":
    unittest.main()
