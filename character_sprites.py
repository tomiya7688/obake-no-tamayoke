"""Load prepared character sprites without changing the original assets."""

import hashlib
import io
from pathlib import Path
import sys

import pygame


def asset_root() -> Path:
    """Locate bundled assets independently of the current working directory."""
    bundle = getattr(sys, "_MEIPASS", None)
    return Path(bundle) if bundle is not None else Path(__file__).resolve().parent


class CharacterSprites:
    def __init__(self, root: Path | None = None) -> None:
        assets = (root if root is not None else asset_root()) / "assets" / "characters"
        directory = assets / "runtime"
        self.images: list[pygame.Surface | None] = []
        self.cache: dict[tuple[int, int, bool], pygame.Surface] = {}
        for name in ("Maru.png", "Kadoka.png"):
            try:
                image = pygame.image.load(str(directory / name)).convert_alpha()
                width, height = image.get_size()
                if not width or not height or width > 4096 or height > 4096:
                    raise ValueError("invalid sprite dimensions")
                bounds = image.get_bounding_rect(min_alpha=1)
                if not bounds.width or not bounds.height:
                    raise ValueError("empty sprite")
                if pygame.mask.from_surface(image, 254).count() == width * height:
                    raise ValueError("sprite is fully opaque")
                self.images.append(image.subsurface(bounds).copy())
            except (OSError, pygame.error, ValueError):
                self.images.append(None)
        self.portraits: list[pygame.Surface | None] = []
        self.portrait_cache: dict[tuple[int, int], pygame.Surface] = {}
        originals = (
            (
                "Maru_original.png",
                "89c99dabae628a7b564a0a5eeaceae8f49175f1e07eb481848734d9435ecb5b2",
            ),
            (
                "Kadoka_original.png",
                "27b66678c13629b8acdf1fd908ea788ff94fb59a7c3a63bb074425a933ef91e4",
            ),
        )
        for name, expected in originals:
            try:
                data = (assets / "original" / name).read_bytes()
                if hashlib.sha256(data).hexdigest() != expected:
                    raise ValueError("original sprite hash mismatch")
                self.portraits.append(
                    pygame.image.load(io.BytesIO(data), name).convert_alpha()
                )
            except (OSError, pygame.error, ValueError):
                self.portraits.append(None)

    @property
    def incomplete(self) -> bool:
        return any(image is None for image in self.images)

    @property
    def portrait_incomplete(self) -> bool:
        return any(image is None for image in self.portraits)

    def draw_portrait(
        self, screen: pygame.Surface, character: int, x: int, y: int, size: int
    ) -> bool:
        image = self.portraits[character]
        if image is None:
            return False
        side = round(size * 2.55)
        key = (character, side)
        if key not in self.portrait_cache:
            self.portrait_cache[key] = pygame.transform.scale(image, (side, side))
        frame = pygame.Rect(0, 0, side + 8, side + 8)
        frame.center = (x, y)
        pygame.draw.rect(screen, (100, 114, 152), frame, border_radius=6)
        screen.blit(self.portrait_cache[key], (frame.x + 4, frame.y + 4))
        return True

    def draw(
        self,
        screen: pygame.Surface,
        character: int,
        x: int,
        y: int,
        size: int,
        dim: bool,
    ) -> bool:
        image = self.images[character]
        if image is None:
            return False
        key = (character, size, dim)
        if key not in self.cache:
            width, height = image.get_size()
            scale = (2 * size) / max(width, height)
            dimensions = (max(1, round(width * scale)), max(1, round(height * scale)))
            rendered = pygame.transform.scale(image, dimensions)
            if dim:
                rendered.fill(
                    (190, 202, 229, 255), special_flags=pygame.BLEND_RGBA_MULT
                )
            self.cache[key] = rendered
        rendered = self.cache[key]
        screen.blit(rendered, rendered.get_rect(center=(x, y)))
        return True
