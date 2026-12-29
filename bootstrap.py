"""Prepare a local environment before launching or packaging the game."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PYTHON = ENV / "Scripts" / "python.exe"
REQUIREMENTS = ROOT / "requirements.txt"
MARKER = ENV / "requirements.sha256"


def subprocess_environment() -> dict[str, str]:
    environment = os.environ.copy()
    scratch = ROOT / "build" / "temp"
    cache = ROOT / "build" / "pip-cache"
    pyinstaller_cache = ROOT / "build" / "pyinstaller-cache"
    scratch.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    pyinstaller_cache.mkdir(parents=True, exist_ok=True)
    environment.update(
        TEMP=str(scratch),
        TMP=str(scratch),
        PIP_CACHE_DIR=str(cache),
        PYINSTALLER_CONFIG_DIR=str(pyinstaller_cache),
    )
    return environment


def run(*args: str) -> None:
    subprocess.run(args, cwd=ROOT, check=True, env=subprocess_environment())


def available(module: str) -> bool:
    return (
        subprocess.run(
            [str(PYTHON), "-c", f"import {module}"],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=subprocess_environment(),
        ).returncode
        == 0
    )


def prepare() -> None:
    if not PYTHON.exists():
        venv.EnvBuilder(with_pip=False).create(ENV)
    if not available("pip"):
        attempt = subprocess.run(
            [str(PYTHON), "-m", "ensurepip", "--upgrade"],
            cwd=ROOT,
            env=subprocess_environment(),
        )
        if attempt.returncode:
            run(sys.executable, "-m", "pip", "--python", str(PYTHON), "install", "pip")
    fingerprint = hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()
    installed = MARKER.read_text(encoding="ascii").strip() if MARKER.exists() else ""
    if installed != fingerprint or not available("pygame"):
        run(str(PYTHON), "-m", "pip", "install", "-r", str(REQUIREMENTS))
        # Only a successful installation marks the environment as ready.
        MARKER.write_text(fingerprint, encoding="ascii")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--build", action="store_true")
    mode.add_argument("--setup-only", action="store_true")
    mode.add_argument("--dev", action="store_true")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        print("Python 3.10 or later is required.", file=sys.stderr)
        return 1
    try:
        prepare()
        if args.dev:
            run(
                str(PYTHON),
                "-m",
                "pip",
                "install",
                "-r",
                str(ROOT / "requirements-dev.txt"),
            )
        elif args.build:
            character_assets = ROOT / "assets" / "characters"
            license_file = character_assets / "LICENSE.md"
            if not license_file.is_file():
                print(
                    f"Required character license not found: {license_file}",
                    file=sys.stderr,
                )
                return 1
            from tools.verify_character_assets import verify

            if not verify(character_assets):
                print("Character asset verification failed.", file=sys.stderr)
                return 1
            data_args = [
                "--add-data",
                f"{license_file}:assets/characters",
            ]
            for directory in ("original", "runtime"):
                source = character_assets / directory
                if source.is_dir():
                    data_args.extend(
                        ["--add-data", f"{source}:assets/characters/{directory}"]
                    )
            run(
                str(PYTHON),
                "-m",
                "pip",
                "install",
                "-r",
                str(ROOT / "requirements-build.txt"),
            )
            run(
                str(PYTHON),
                "-m",
                "PyInstaller",
                "--noconfirm",
                "--clean",
                "--onefile",
                "--windowed",
                *data_args,
                "--name",
                "ObakeNoTamayoke",
                str(ROOT / "main.py"),
            )
            print("Build complete: dist/ObakeNoTamayoke.exe")
        elif not args.setup_only:
            run(str(PYTHON), str(ROOT / "main.py"))
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Could not complete startup/build: {exc}", file=sys.stderr)
        print(
            "Run the batch file again after resolving the error above.", file=sys.stderr
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
