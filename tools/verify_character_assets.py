"""Verify the pinned, unmodified character originals and their license."""

import hashlib
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent / "assets" / "characters"
EXPECTED_SHA256 = {
    "original/Maru_original.png": "89c99dabae628a7b564a0a5eeaceae8f49175f1e07eb481848734d9435ecb5b2",
    "original/Kadoka_original.png": "27b66678c13629b8acdf1fd908ea788ff94fb59a7c3a63bb074425a933ef91e4",
    "LICENSE.md": "7488f81f4381507888e1c2e9534274f19802827f28873ea4c57e5bfaa403f4a6",
}


def verify(root: Path = ROOT) -> bool:
    valid = True
    for relative, expected in EXPECTED_SHA256.items():
        path = root / relative
        try:
            content = path.read_bytes()
            if relative == "LICENSE.md":
                content = content.replace(b"\r\n", b"\n")
            actual = hashlib.sha256(content).hexdigest()
        except OSError as exc:
            print(f"{relative}: cannot read ({exc})", file=sys.stderr)
            valid = False
            continue
        if actual != expected:
            print(f"{relative}: SHA-256 mismatch", file=sys.stderr)
            valid = False
        else:
            print(f"{relative}: OK")
    return valid


if __name__ == "__main__":
    raise SystemExit(0 if verify() else 1)
