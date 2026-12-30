"""Keep gameplay timing modules independent of the Pygame application layer."""

import ast
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent.parent
CORE_MODULES = (
    "bullet_patterns.py",
    "collision_timing.py",
    "safe_path_stage.py",
    "stage_loader.py",
    "stage_progress.py",
)
FORBIDDEN_IMPORTS = {"main", "character_sprites", "pygame"}


class DependencyDirectionTests(unittest.TestCase):
    def test_timing_modules_do_not_import_application_or_pygame(self):
        for filename in CORE_MODULES:
            with self.subTest(module=filename):
                tree = ast.parse((ROOT / filename).read_text(encoding="utf-8"))
                imports = []
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        imports.extend(alias.name.split(".")[0] for alias in node.names)
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            imports.append(node.module.split(".")[0])
                        else:
                            imports.extend(
                                alias.name.split(".")[0] for alias in node.names
                            )
                self.assertFalse(
                    FORBIDDEN_IMPORTS.intersection(imports),
                    f"{filename} imports an application or Pygame module: {imports}",
                )


if __name__ == "__main__":
    unittest.main()
