import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import character_sprites
import main


class CharacterSpriteTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((32, 32))
        self.addCleanup(pygame.quit)
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.runtime = self.root / "assets" / "characters" / "runtime"
        self.runtime.mkdir(parents=True)

    def save_sprite(self, name, color):
        surface = pygame.Surface((12, 12), pygame.SRCALPHA)
        surface.fill((0, 0, 0, 0))
        pygame.draw.rect(surface, color, (3, 2, 6, 8))
        pygame.image.save(surface, self.runtime / name)

    def test_select_draw_scale_and_dim_transparent_sprites(self):
        self.save_sprite("Maru.png", (255, 255, 255, 255))
        self.save_sprite("Kadoka.png", (255, 0, 0, 255))
        sprites = character_sprites.CharacterSprites(self.root)
        self.assertFalse(sprites.incomplete)
        target = pygame.Surface((64, 64), pygame.SRCALPHA)
        self.assertTrue(sprites.draw(target, 1, 32, 32, 12, False))
        self.assertEqual(target.get_at((32, 32))[:3], (255, 0, 0))
        target.fill((0, 0, 0, 0))
        self.assertTrue(sprites.draw(target, 0, 32, 32, 12, True))
        self.assertEqual(target.get_at((32, 32))[:3], (190, 202, 229))
        self.assertEqual(target.get_at((0, 0)).a, 0)

    def test_missing_corrupt_and_opaque_images_use_fallback(self):
        self.save_sprite("Maru.png", (255, 255, 255, 255))
        (self.runtime / "Kadoka.png").write_bytes(b"not a png")
        sprites = character_sprites.CharacterSprites(self.root)
        self.assertTrue(sprites.incomplete)
        target = pygame.Surface((32, 32), pygame.SRCALPHA)
        self.assertFalse(sprites.draw(target, 1, 16, 16, 8, False))
        opaque = pygame.Surface((8, 8))
        opaque.fill((0, 0, 0))
        pygame.image.save(opaque, self.runtime / "Kadoka.png")
        self.assertIsNone(character_sprites.CharacterSprites(self.root).images[1])
        empty = pygame.Surface((8, 8), pygame.SRCALPHA)
        empty.fill((0, 0, 0, 0))
        pygame.image.save(empty, self.runtime / "Kadoka.png")
        self.assertIsNone(character_sprites.CharacterSprites(self.root).images[1])
        (self.runtime / "Maru.png").unlink()
        self.assertIsNone(character_sprites.CharacterSprites(self.root).images[0])

    def test_game_uses_fallback_when_prepared_image_is_missing(self):
        sprites = character_sprites.CharacterSprites(self.root)
        with (
            patch.object(main, "CharacterSprites", return_value=sprites),
            patch.object(main.Game, "load_progress", return_value=False),
        ):
            game = main.Game()
        game.screen.fill((0, 0, 0))
        game.draw_ghost(100, 100)
        self.assertNotEqual(game.screen.get_at((100, 100))[:3], (0, 0, 0))

    def test_game_draws_selected_prepared_sprite(self):
        self.save_sprite("Maru.png", (255, 255, 255, 255))
        self.save_sprite("Kadoka.png", (255, 0, 0, 255))
        sprites = character_sprites.CharacterSprites(self.root)
        with (
            patch.object(main, "CharacterSprites", return_value=sprites),
            patch.object(main.Game, "load_progress", return_value=False),
        ):
            game = main.Game()
        game.character = 1
        game.screen.fill((0, 0, 0))
        game.draw_ghost(100, 100)
        self.assertEqual(game.screen.get_at((100, 100))[:3], (255, 0, 0))

    def test_verified_originals_are_used_on_title_clear_and_gameover(self):
        with patch.object(main.Game, "load_progress", return_value=False):
            game = main.Game()
        self.assertTrue(
            all(image is not None for image in game.character_sprites.portraits)
        )
        game.state = "title"
        game.character = 0
        game.draw()
        self.assertIn((0, round(33 * 2.55)), game.character_sprites.portrait_cache)
        game.state = "gameover"
        game.character = 1
        game.draw()
        self.assertIn((1, round(58 * 2.55)), game.character_sprites.portrait_cache)
        game.state = "clear"
        for character in (0, 1):
            game.character = character
            game.draw()
            self.assertIn(
                (character, round(48 * 2.55)), game.character_sprites.portrait_cache
            )
        game.state = "playing"
        for character in (0, 1):
            game.character = character
            game.draw()
            self.assertIn(
                (character, round(16 * 2.55)), game.character_sprites.portrait_cache
            )
        game.state = "paused"
        with patch.object(
            game.character_sprites,
            "draw_portrait",
            wraps=game.character_sprites.draw_portrait,
        ) as draw_portrait:
            game.draw()
        draw_portrait.assert_called_once_with(game.screen, 1, 650, 56, 16)

    def test_changed_or_missing_original_uses_fallback(self):
        originals = self.root / "assets" / "characters" / "original"
        originals.mkdir()
        (originals / "Maru_original.png").write_bytes(b"not a verified original")
        sprites = character_sprites.CharacterSprites(self.root)
        target = pygame.Surface((64, 64), pygame.SRCALPHA)
        self.assertFalse(sprites.draw_portrait(target, 0, 32, 32, 12))
        self.assertFalse(sprites.draw_portrait(target, 1, 32, 32, 12))

    def test_clear_screen_uses_fallback_without_original(self):
        sprites = character_sprites.CharacterSprites(self.root)
        with (
            patch.object(main, "CharacterSprites", return_value=sprites),
            patch.object(main.Game, "load_progress", return_value=False),
        ):
            game = main.Game()
        game.state = "clear"
        with patch.object(game, "draw_ghost") as fallback:
            game.draw()
        fallback.assert_called_once_with(main.WIDTH // 2, 255, 48)

    def test_hud_shows_character_name_when_original_is_missing(self):
        sprites = character_sprites.CharacterSprites(self.root)
        with (
            patch.object(main, "CharacterSprites", return_value=sprites),
            patch.object(main.Game, "load_progress", return_value=False),
        ):
            game = main.Game()
        game.character = 1
        game.start()
        with patch.object(game, "text", wraps=game.text) as draw_text:
            game.draw()
        self.assertTrue(
            any(
                call.args[:3] == ("かどか", 650, 56)
                for call in draw_text.call_args_list
            )
        )

    def test_title_warns_when_only_original_portraits_are_missing(self):
        self.save_sprite("Maru.png", (255, 255, 255, 255))
        self.save_sprite("Kadoka.png", (255, 0, 0, 255))
        sprites = character_sprites.CharacterSprites(self.root)
        with (
            patch.object(main, "CharacterSprites", return_value=sprites),
            patch.object(main.Game, "load_progress", return_value=False),
        ):
            game = main.Game()
        with patch.object(game, "text", wraps=game.text) as draw_text:
            game.draw()
        labels = [call.args[0] for call in draw_text.call_args_list]
        self.assertTrue(any("原本画像: 未読込あり" in label for label in labels))
        self.assertFalse(any("プレイ画像: 仮表示" in label for label in labels))

    def test_bundle_root_uses_pyinstaller_location(self):
        with patch.object(
            character_sprites.sys, "_MEIPASS", str(self.root), create=True
        ):
            self.assertEqual(character_sprites.asset_root(), self.root)


if __name__ == "__main__":
    unittest.main()
