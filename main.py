"""おばけの弾除け - playable prototype."""

from __future__ import annotations

import json
import math
import os
import random
import sys
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path

from bullet_patterns import generate_pattern
from collision_timing import first_contact_at_or_after, path_contact_intervals
from control_bridge import ControlBridge, ControlSnapshot
from game_actions import ControlRequest, controls_for
from safe_path_stage import SafePathStage, generate_safe_path_stage
from stage_progress import ENTRY_SECONDS, StageProgress

try:
    import pygame
except ModuleNotFoundError as exc:  # Give a useful message for a fresh checkout.
    raise SystemExit(
        "Pygame が必要です。`python -m pip install -r requirements.txt` を実行してください。"
    ) from exc

from character_sprites import CharacterSprites


WIDTH, HEIGHT = 960, 640
FPS = 60
PLAYER_SPEED = 280.0
FOCUS_SPEED_FACTOR = 0.5
PLAYER_BULLET_RADIUS = 16
PLAYER_PICKUP_RADIUS = 19
INITIAL_LIVES = 3
MAX_LIVES = 6
INVULNERABLE_SECONDS = 1.5
CHARACTERS = ("まる", "かどか")
DIFFICULTIES = ("easy", "normal", "hard", "lunatic")
SAVE_PATH = Path.home() / ".obake-no-tamayoke" / "progress.json"


@dataclass
class Bullet:
    x: float
    y: float
    vx: float
    vy: float
    radius: int = 7

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt


@dataclass
class Pickup:
    x: float
    y: float
    kind: str
    radius: int = 13


def swept_circle_hit(start: pygame.Vector2, end: pygame.Vector2, radius: float) -> bool:
    """Test whether a relative-motion segment enters the collision circle."""
    delta = end - start
    if delta.length_squared():
        fraction = max(0.0, min(1.0, -start.dot(delta) / delta.length_squared()))
        closest = start + delta * fraction
    else:
        closest = start
    return closest.length_squared() < radius * radius


def player_motion_path(
    start: pygame.Vector2, movement: pygame.Vector2, start_fraction: float
) -> list[tuple[float, pygame.Vector2]]:
    """Split motion at each screen boundary reached during the frame."""
    bounds = ((26, WIDTH - 26), (118, HEIGHT - 35))
    fractions = [start_fraction, 1.0]
    for axis, (lower, upper) in enumerate(bounds):
        if movement[axis]:
            boundary = upper if movement[axis] > 0 else lower
            crossing = (boundary - start[axis]) / movement[axis]
            if start_fraction < crossing < 1.0:
                fractions.append(crossing)
    path = []
    for fraction in sorted(set(fractions)):
        position = start + movement * fraction
        position.x = max(bounds[0][0], min(bounds[0][1], position.x))
        position.y = max(bounds[1][0], min(bounds[1][1], position.y))
        path.append((fraction, position))
    if len(path) == 1:
        path.append(path[0])
    return path


class Game:
    @property
    def state(self) -> str:
        return self._state

    @state.setter
    def state(self, value: str) -> None:
        if getattr(self, "_state", None) != value:
            self._control_generation = getattr(self, "_control_generation", 0) + 1
            self._state = value

    def __init__(self, control_bridge: ControlBridge | None = None) -> None:
        self.control_bridge = control_bridge
        pygame.init()
        pygame.display.set_caption("おばけの弾除け")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.character_sprites = CharacterSprites()
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(
            "yugothic,meiryo,notosanscjk,japanesegothic", 23
        )
        self.small_font = pygame.font.SysFont(
            "yugothic,meiryo,notosanscjk,japanesegothic", 17
        )
        self.big_font = pygame.font.SysFont(
            "yugothic,meiryo,notosanscjk,japanesegothic", 48, bold=True
        )
        self.character = 0
        self.difficulty = 1
        self.extra_unlocked = self.load_progress()
        self.progress_unsaved = False
        self.extra_selected = False
        self.window_focused = True
        self.window_minimized = False
        self.safe_path_seed: int | None = None
        self._safe_stage: SafePathStage | None = None
        self._safe_bullet_index = 0
        self.state = "title"
        self.reset_run()

    @staticmethod
    def load_progress() -> bool:
        try:
            return (
                json.loads(SAVE_PATH.read_text(encoding="utf-8")).get(
                    "extra_unlocked", False
                )
                is True
            )
        except (OSError, ValueError, RecursionError, AttributeError):
            return False

    def save_progress(self) -> bool:
        temporary_path = None
        try:
            SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=SAVE_PATH.parent, delete=False
            ) as temporary:
                temporary_path = Path(temporary.name)
                json.dump({"extra_unlocked": self.extra_unlocked}, temporary, indent=2)
            os.replace(temporary_path, SAVE_PATH)
            return True
        except OSError:
            return False
        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass

    def retry_progress_save(self) -> None:
        if self.progress_unsaved:
            self.progress_unsaved = not self.save_progress()

    def reset_run(self) -> None:
        self.player = pygame.Vector2(WIDTH / 2, HEIGHT - 95)
        self.lives = INITIAL_LIVES
        self.score = 0
        self.hits = 0
        self.collected = {"score": 0, "pass": 0, "fruit": 0}
        self.bullets: list[Bullet] = []
        self.pickups: list[Pickup] = []
        self.elapsed = 0.0
        self.spawn_clock = 0.0
        self.pickup_clock = 7.0
        self.invulnerable = 0.0
        self.pass_seconds = 0.0
        self.hit_flash = 0.0
        self.focus_mode = False
        self.wave_index = 0
        self.encounter = StageProgress(extra=self.extra_selected)
        self._prepare_safe_stage()

    def _prepare_safe_stage(self) -> None:
        if self.safe_path_seed is None:
            self._safe_stage = None
            self._safe_bullet_index = 0
            return
        self._safe_stage = generate_safe_path_stage(
            duration=self.encounter.duration,
            boss_position_fn=lambda t: (
                WIDTH / 2 + math.sin(t * 0.65) * 260,
                165.0,
            ),
            seed=self.safe_path_seed + self.phase,
            start=(WIDTH / 2, HEIGHT - 95),
            max_speed=PLAYER_SPEED,
            player_radius=PLAYER_BULLET_RADIUS,
            fire_start=ENTRY_SECONDS,
            fire_interval=0.45 if self.extra_selected else 0.55,
            ring_count=28 if self.extra_selected else 22,
            aimed_count=14 if self.extra_selected else 10,
            base_speed=300.0 if self.extra_selected else 255.0,
        )
        self._safe_bullet_index = 0

    def start(self) -> None:
        self.reset_run()
        self.state = "playing"

    @property
    def phase(self) -> int:
        return self.encounter.phase

    def boss_position(self) -> pygame.Vector2:
        travel = (
            1.0 - self.encounter.entrance_fraction
            if self.encounter.entering
            else self.encounter.departure_fraction
        )
        return pygame.Vector2(
            WIDTH / 2 + math.sin(self.elapsed * 0.65) * 260,
            165 - 230 * travel,
        )

    def available_controls(self):
        difficulty = "extra" if self.extra_selected else DIFFICULTIES[self.difficulty]
        controls = controls_for(
            self.state,
            self.character,
            difficulty,
            self.window_focused and not self.window_minimized,
            self.progress_unsaved,
        )
        values = {
            "game.status": f"{CHARACTERS[self.character]} / 残機 {self.lives} / 得点 {self.score} / {self.encounter.label} / 無敵 {max(self.invulnerable, self.pass_seconds):.1f}秒",
            "gameover.score": str(self.score),
            "clear.score": str(self.score),
            "progress.warning": "進行状況を保存できませんでした",
        }
        return tuple(
            replace(control, value=values.get(control.id, control.value))
            for control in controls
        )

    def invoke_control(self, control_id: str) -> bool:
        """Apply a currently available action on the game loop thread."""
        if not any(
            control.id == control_id and control.actionable
            for control in self.available_controls()
        ):
            return False
        if control_id == "title.start" or control_id == "gameover.retry":
            self.start()
        elif control_id == "game.pause":
            self.state = "paused"
        elif control_id == "pause.resume":
            self.state = "playing"
        elif control_id in ("pause.title", "gameover.title", "clear.title"):
            self.state = "title"
        elif control_id == "progress.retry":
            self.retry_progress_save()
        else:
            return False
        return True

    def control_request(
        self, control_id: str, value: str | None = None
    ) -> ControlRequest | None:
        """Capture a request for the current screen on the game loop thread."""
        if not any(
            control.id == control_id
            and (
                control.selectable
                if value is not None
                else control.actionable and not control.selectable
            )
            for control in self.available_controls()
        ):
            return None
        return ControlRequest(self._control_generation, control_id, value)

    def apply_control_request(self, request: ControlRequest) -> bool:
        """Reject requests captured before the most recent screen transition."""
        if request.generation != self._control_generation:
            return False
        if request.value is None:
            return self.invoke_control(request.control_id)
        return self.select_control(request.control_id, request.value)

    def select_control(self, control_id: str, value: str) -> bool:
        """Select an available title option on the game loop thread."""
        if self.state != "title":
            return False
        previous = (self.character, self.difficulty, self.extra_selected)
        if control_id == "title.character" and value in ("0", "1"):
            self.character = int(value)
        elif control_id == "title.stage" and value in DIFFICULTIES:
            self.difficulty = DIFFICULTIES.index(value)
            self.extra_selected = False
        elif control_id == "title.stage" and value == "extra" and self.extra_unlocked:
            self.extra_selected = True
        else:
            return False
        if previous != (self.character, self.difficulty, self.extra_selected):
            self._control_generation += 1
        return True

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            self.state = "closed"
            pygame.quit()
            raise SystemExit
        if event.type == pygame.WINDOWFOCUSGAINED:
            self.window_focused = True
            return
        if event.type == pygame.WINDOWRESTORED:
            self.window_minimized = False
            return
        if event.type in (pygame.WINDOWFOCUSLOST, pygame.WINDOWMINIMIZED):
            self._control_generation += 1
            self.window_focused = False
            if event.type == pygame.WINDOWMINIMIZED:
                self.window_minimized = True
            if self.state == "playing":
                self.state = "paused"
            return
        if event.type != pygame.KEYDOWN:
            return
        if (
            self.state in ("title", "clear")
            and event.key == pygame.K_s
            and self.progress_unsaved
        ):
            self.invoke_control("progress.retry")
            return
        if self.state in ("playing", "paused"):
            if (
                event.key == pygame.K_p
                and not getattr(event, "repeat", False)
                and self.window_focused
                and not self.window_minimized
            ):
                self.invoke_control(
                    "game.pause" if self.state == "playing" else "pause.resume"
                )
            elif self.state == "paused" and event.key == pygame.K_t:
                self.invoke_control("pause.title")
            return
        if self.state == "title":
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.select_control("title.character", str(1 - self.character))
            elif event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.extra_unlocked:
                    choices = len(DIFFICULTIES) + 1
                    selected = (
                        len(DIFFICULTIES) if self.extra_selected else self.difficulty
                    )
                    selected = (
                        selected + (1 if event.key == pygame.K_DOWN else -1)
                    ) % choices
                    value = (
                        "extra"
                        if selected == len(DIFFICULTIES)
                        else DIFFICULTIES[selected]
                    )
                else:
                    delta = 1 if event.key == pygame.K_DOWN else -1
                    selected = max(
                        0, min(len(DIFFICULTIES) - 1, self.difficulty + delta)
                    )
                    value = DIFFICULTIES[selected]
                self.select_control("title.stage", value)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.invoke_control("title.start")
        elif self.state == "gameover" and event.key == pygame.K_r:
            self.invoke_control("gameover.retry")
        elif self.state in ("gameover", "clear"):
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.invoke_control(f"{self.state}.title")

    def fire_pattern(self) -> None:
        if self._safe_stage is not None:
            if self._safe_bullet_index >= len(self._safe_stage.bullets):
                self.spawn_clock = self.encounter.duration
                return
            next_t = self._safe_stage.bullets[self._safe_bullet_index].spawn_t
            while (
                self._safe_bullet_index < len(self._safe_stage.bullets)
                and self._safe_stage.bullets[self._safe_bullet_index].spawn_t
                <= next_t + 1e-9
            ):
                spec = self._safe_stage.bullets[self._safe_bullet_index]
                self.bullets.append(
                    Bullet(spec.x, spec.y, spec.vx, spec.vy, spec.radius)
                )
                self._safe_bullet_index += 1
            if self._safe_bullet_index < len(self._safe_stage.bullets):
                upcoming_t = self._safe_stage.bullets[self._safe_bullet_index].spawn_t
                self.spawn_clock = max(0.01, upcoming_t - next_t)
            else:
                self.spawn_clock = self.encounter.duration
            self.wave_index += 1
            return
        difficulty = DIFFICULTIES[self.difficulty]
        origin_x, origin_y = self.boss_position()
        specs, interval = generate_pattern(
            difficulty=difficulty,
            phase=self.phase,
            wave_index=self.wave_index,
            elapsed=self.elapsed,
            origin_x=origin_x,
            origin_y=origin_y,
            target_x=self.player.x,
            target_y=self.player.y,
            extra=self.extra_selected,
        )
        for spec in specs:
            self.bullets.append(
                Bullet(origin_x, origin_y, spec.vx, spec.vy, spec.radius)
            )
        self.wave_index += 1
        self.spawn_clock = interval

    def advance_encounter(self, dt: float) -> bool:
        if not self.encounter.advance(dt):
            return False
        self.bullets.clear()
        self.spawn_clock = 0.0
        self.wave_index = 0
        self._prepare_safe_stage()
        if self.encounter.complete:
            if self.difficulty == 3 and not self.extra_selected:
                newly_unlocked = not self.extra_unlocked
                self.extra_unlocked = True
                if newly_unlocked or self.progress_unsaved:
                    self.progress_unsaved = True
                    self.retry_progress_save()
            self.state = "clear"
        return True

    def update(self, dt: float) -> None:
        if self.state != "playing":
            return
        if not math.isfinite(dt) or dt < 0:
            raise ValueError("Elapsed time must be finite and nonnegative")
        keys = pygame.key.get_pressed()
        remaining = dt
        first = True
        while self.state == "playing":
            spawned = False
            if (
                self.spawn_clock <= 0
                and not self.encounter.departing
                and not self.encounter.entering
            ):
                self.fire_pattern()
                spawned = True
            if self.pickup_clock <= 0:
                kinds = ["score", "pass", "orange" if self.character else "apple"]
                kind = random.choices(kinds, weights=(4, 2, 1), k=1)[0]
                self.pickups.append(Pickup(random.randint(60, WIDTH - 60), -20, kind))
                self.pickup_clock = random.uniform(7.0, 10.0)
                spawned = True
            if remaining <= 0:
                if first or spawned:
                    self._advance_segment(0, keys)
                return
            first = False
            boundaries = [remaining, self.pickup_clock]
            if self.encounter.departing:
                boundaries.append(self.encounter.departure_remaining)
            elif self.encounter.entering:
                boundaries.append(ENTRY_SECONDS - self.encounter.elapsed)
            else:
                boundaries.extend(
                    [self.encounter.duration - self.encounter.elapsed, self.spawn_clock]
                )
            step = min(boundaries)
            if step <= 0:
                raise RuntimeError("Encounter timing did not advance")
            self._advance_segment(step, keys)
            remaining = 0.0 if step == remaining else remaining - step

    def _advance_segment(self, dt: float, keys) -> None:
        if self.state != "playing":
            return
        # Finish collisions up to the departure boundary before removing bullets.
        crosses_departure = (
            self.encounter.departing and dt >= self.encounter.departure_remaining
        )
        invulnerable_before = self.invulnerable
        pass_before = self.pass_seconds
        self.elapsed += dt
        self.invulnerable = max(0.0, self.invulnerable - dt)
        self.pass_seconds = max(0.0, self.pass_seconds - dt)
        self.hit_flash = max(0.0, self.hit_flash - dt)
        if not crosses_departure:
            self.advance_encounter(dt)
            if self.state != "playing":
                return

        player_before = self.player.copy()
        move = pygame.Vector2(
            float(keys[pygame.K_RIGHT] or keys[pygame.K_d])
            - float(keys[pygame.K_LEFT] or keys[pygame.K_a]),
            float(keys[pygame.K_DOWN] or keys[pygame.K_s])
            - float(keys[pygame.K_UP] or keys[pygame.K_w]),
        )
        if move.length_squared():
            move = move.normalize()
        self.focus_mode = bool(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])
        speed = PLAYER_SPEED
        if self.focus_mode:
            speed *= FOCUS_SPEED_FACTOR
        player_movement = move * speed * dt
        self.player += player_movement
        self.player.x = max(26, min(WIDTH - 26, self.player.x))
        self.player.y = max(118, min(HEIGHT - 35, self.player.y))

        self.spawn_clock -= dt
        bullet_starts = [
            (bullet, pygame.Vector2(bullet.x, bullet.y)) for bullet in self.bullets
        ]
        for bullet in self.bullets:
            bullet.update(dt)

        self.pickup_clock -= dt
        pickup_starts = [
            (item, pygame.Vector2(item.x, item.y)) for item in self.pickups
        ]
        for item in self.pickups:
            item.y += 105 * dt

        player_path = player_motion_path(player_before, player_movement, 0.0)
        bullet_intervals = [
            path_contact_intervals(
                before,
                pygame.Vector2(bullet.x, bullet.y),
                player_path,
                bullet.radius + PLAYER_BULLET_RADIUS,
            )
            for bullet, before in bullet_starts
        ]
        pickup_events = []
        for index, (item, before) in enumerate(pickup_starts):
            intervals = path_contact_intervals(
                before,
                pygame.Vector2(item.x, item.y),
                player_path,
                item.radius + PLAYER_PICKUP_RADIUS,
            )
            when = first_contact_at_or_after(intervals, 0.0)
            if when is not None:
                pickup_events.append((when, index, item))
        pickup_events.sort(key=lambda event: (event[0], event[1]))

        invulnerable_until = invulnerable_before
        pass_until = pass_before
        cursor = 0.0
        while bullet_intervals or pickup_events:
            protected_until = max(invulnerable_until, pass_until)
            earliest = (
                max(cursor, protected_until / dt)
                if dt
                else (math.inf if protected_until > 0 else cursor)
            )
            hit_times = [
                when
                for intervals in bullet_intervals
                if (when := first_contact_at_or_after(intervals, earliest)) is not None
            ]
            hit_event = min(hit_times, default=(math.inf, 0))
            pickup_event = pickup_events[0][0] if pickup_events else (math.inf, 0)
            if hit_event[0] == math.inf and pickup_event[0] == math.inf:
                break
            if hit_event <= pickup_event:
                cursor = hit_event[0]
                self.lives -= 1
                self.hits += 1
                invulnerable_until = cursor * dt + INVULNERABLE_SECONDS
                self.hit_flash = max(0.0, 0.35 - (1.0 - cursor) * dt)
                self.bullets.clear()
                bullet_intervals.clear()
                if self.lives <= 0:
                    self.state = "gameover"
                    break
            else:
                (cursor, _), _, item = pickup_events.pop(0)
                if item.kind == "score":
                    self.score += 100
                    self.collected["score"] += 1
                elif item.kind == "pass":
                    pass_until = max(pass_until, cursor * dt + 3.0)
                    self.collected["pass"] += 1
                elif item.kind in ("orange", "apple"):
                    self.lives = min(MAX_LIVES, self.lives + 1)
                    self.collected["fruit"] += 1
                self.pickups.remove(item)
        self.invulnerable = max(0.0, invulnerable_until - dt)
        self.pass_seconds = max(0.0, pass_until - dt)
        self.bullets = [
            b
            for b in self.bullets
            if -30 < b.x < WIDTH + 30 and -30 < b.y < HEIGHT + 30
        ]
        if self.state != "playing":
            return
        self.pickups = [p for p in self.pickups if p.y < HEIGHT + 24]

        if crosses_departure:
            self.advance_encounter(dt)

    def draw_boss(self) -> None:
        x, y = (round(value) for value in self.boss_position())
        color = (153, 172, 255) if self.phase % 2 == 0 else (255, 165, 116)
        pygame.draw.circle(self.screen, color, (x, y), 25, width=2)
        pygame.draw.polygon(
            self.screen, color, [(x, y - 17), (x + 17, y), (x, y + 17), (x - 17, y)]
        )
        pygame.draw.circle(self.screen, (34, 40, 65), (x, y), 6)
        if self.encounter.departing:
            self.text(
                f"{self.encounter.label}は飽きて帰っていく…",
                WIDTH // 2,
                128,
                color,
                self.small_font,
                center=True,
            )

    def draw_ghost(self, x: int, y: int, size: int = 25, dim: bool = False) -> None:
        if self.character_sprites.draw(self.screen, self.character, x, y, size, dim):
            return
        white = (190, 202, 229) if dim else (245, 248, 255)
        edge = (100, 114, 152)
        if self.character == 0:
            pygame.draw.circle(self.screen, edge, (x, y), size + 2)
            pygame.draw.circle(self.screen, white, (x, y), size)
            pygame.draw.rect(self.screen, white, (x - size, y, size * 2, size))
            for offset in (-size, -size // 3, size // 3, size):
                pygame.draw.circle(
                    self.screen, edge, (x + offset, y + size), max(2, size // 4)
                )
                pygame.draw.circle(
                    self.screen,
                    white,
                    (x + offset, y + size - 1),
                    max(2, size // 4 - 2),
                )
        else:
            points = [
                (x, y - size - 2),
                (x + size - 2, y - size // 2),
                (x + size, y + size - 3),
                (x + size // 2, y + size),
                (x, y + size - 3),
                (x - size // 2, y + size),
                (x - size, y + size - 3),
                (x - size + 2, y - size // 2),
            ]
            pygame.draw.polygon(self.screen, edge, points)
            inner = [
                (x + int((px - x) * 0.91), y + int((py - y) * 0.91))
                for px, py in points
            ]
            pygame.draw.polygon(self.screen, white, inner)
            hand_radius = max(3, size // 5)
            pygame.draw.circle(
                self.screen, edge, (x - size - hand_radius, y + 3), hand_radius + 2
            )
            pygame.draw.circle(
                self.screen, edge, (x + size + hand_radius, y + 3), hand_radius + 2
            )
            pygame.draw.circle(
                self.screen, white, (x - size - hand_radius, y + 3), hand_radius
            )
            pygame.draw.circle(
                self.screen, white, (x + size + hand_radius, y + 3), hand_radius
            )
        pygame.draw.ellipse(self.screen, (30, 39, 63), (x - size // 2, y - 4, 5, 9))
        pygame.draw.ellipse(self.screen, (30, 39, 63), (x + size // 4, y - 4, 5, 9))

    def text(
        self, value: str, x: int, y: int, color=(230, 234, 247), font=None, center=False
    ) -> None:
        surface = (font or self.font).render(value, True, color)
        rect = (
            surface.get_rect(center=(x, y))
            if center
            else surface.get_rect(topleft=(x, y))
        )
        self.screen.blit(surface, rect)

    def draw_background(self) -> None:
        self.screen.fill((13, 17, 34))
        for y in range(132, HEIGHT, 36):
            pygame.draw.line(self.screen, (22, 28, 50), (0, y), (WIDTH, y))
        for x in range(20, WIDTH, 48):
            pygame.draw.line(self.screen, (19, 25, 45), (x, 132), (x, HEIGHT))

    def draw(self) -> None:
        self.draw_background()
        if self.state == "title":
            self.text(
                "おばけの弾除け", WIDTH // 2, 118, font=self.big_font, center=True
            )
            self.text(
                "飛んでくる弾をよけて、ふたりのボスが帰るまで耐えよう",
                WIDTH // 2,
                178,
                center=True,
            )
            if not self.character_sprites.draw_portrait(
                self.screen, self.character, WIDTH // 2, 260, 33
            ):
                self.draw_ghost(WIDTH // 2, 260, 33)
            self.text(
                f"自機: {CHARACTERS[self.character]}   ← → で選択",
                WIDTH // 2,
                336,
                center=True,
            )
            selection = (
                "Extra" if self.extra_selected else DIFFICULTIES[self.difficulty]
            )
            self.text(
                f"ステージ: {selection}   ↑ ↓ で選択",
                WIDTH // 2,
                378,
                center=True,
            )
            if self.extra_unlocked:
                self.text(
                    "Extraステージ解放済み",
                    WIDTH // 2,
                    414,
                    (165, 231, 206),
                    font=self.small_font,
                    center=True,
                )
            self.text("移動: 矢印 / WASD   Shift: 低速", WIDTH // 2, 462, center=True)
            self.text(
                "果物で残機 +1 / すり抜けカードで3秒無敵 / スコアカードで得点",
                WIDTH // 2,
                496,
                font=self.small_font,
                center=True,
            )
            self.text(
                "Enter または Space で開始",
                WIDTH // 2,
                548,
                (255, 216, 120),
                center=True,
            )
            messages = []
            if self.character_sprites.incomplete:
                messages.append("プレイ画像: 仮表示")
            if self.character_sprites.portrait_incomplete:
                messages.append("原本画像: 未読込あり")
            if any(image is not None for image in self.character_sprites.portraits):
                messages.append("素材: github.com/tomiya7688/Obake_Lisense")
            if messages:
                self.text(
                    " / ".join(messages),
                    WIDTH // 2,
                    580,
                    (165, 175, 205),
                    font=self.small_font,
                    center=True,
                )
        elif self.state in ("playing", "paused"):
            self.draw_boss()
            pygame.draw.rect(self.screen, (49, 61, 98), (0, 0, WIDTH, 112))
            self.text(f"残機  {self.lives}/{MAX_LIVES}", 24, 20)
            self.text(f"スコア  {self.score}", 240, 20)
            mode = "Extra" if self.extra_selected else DIFFICULTIES[self.difficulty]
            self.text(f"{mode}  |  {self.encounter.label}", WIDTH - 245, 20)
            if not self.character_sprites.draw_portrait(
                self.screen, self.character, 650, 56, 16
            ):
                self.text(
                    CHARACTERS[self.character],
                    650,
                    56,
                    font=self.small_font,
                    center=True,
                )
            self.text(
                "帰っていく" if self.encounter.departing else "飽きるまで",
                24,
                63,
                font=self.small_font,
            )
            bar = pygame.Rect(130, 68, 270, 10)
            pygame.draw.rect(self.screen, (81, 89, 117), bar, border_radius=5)
            pygame.draw.rect(
                self.screen,
                (255, 206, 111),
                (
                    bar.x,
                    bar.y,
                    int(
                        bar.width
                        * min(1, self.encounter.elapsed / self.encounter.duration)
                    ),
                    bar.height,
                ),
                border_radius=5,
            )
            if self.pass_seconds > 0:
                self.text(
                    f"すり抜け {self.pass_seconds:.1f}秒",
                    430,
                    57,
                    (106, 221, 244),
                    font=self.small_font,
                )
            elif self.invulnerable > 0:
                self.text(
                    f"被弾後無敵 {self.invulnerable:.1f}秒",
                    430,
                    57,
                    (255, 191, 145),
                    font=self.small_font,
                )
            self.text("Shift: 低速   P: ポーズ", WIDTH - 255, 60, font=self.small_font)
            for bullet in self.bullets:
                pygame.draw.circle(
                    self.screen,
                    (255, 111, 135),
                    (round(bullet.x), round(bullet.y)),
                    bullet.radius,
                )
                pygame.draw.circle(
                    self.screen,
                    (255, 213, 220),
                    (round(bullet.x), round(bullet.y)),
                    max(2, bullet.radius // 3),
                )
            colors = {
                "score": (255, 219, 96),
                "pass": (106, 221, 244),
                "orange": (255, 158, 68),
                "apple": (239, 87, 112),
            }
            labels = {"score": "★", "pass": "◇", "orange": "み", "apple": "り"}
            for item in self.pickups:
                pygame.draw.circle(
                    self.screen,
                    colors[item.kind],
                    (round(item.x), round(item.y)),
                    item.radius,
                )
                self.text(
                    labels[item.kind],
                    round(item.x),
                    round(item.y),
                    (28, 33, 51),
                    self.small_font,
                    center=True,
                )
            protected = self.invulnerable > 0 or self.pass_seconds > 0
            if not protected or int(self.elapsed * 12) % 2 == 0:
                self.draw_ghost(
                    round(self.player.x),
                    round(self.player.y),
                    dim=protected,
                )
            if self.state == "playing" and self.focus_mode:
                pygame.draw.circle(
                    self.screen,
                    (255, 84, 106),
                    (round(self.player.x), round(self.player.y)),
                    PLAYER_BULLET_RADIUS,
                    width=2,
                )
            self.text(
                "★ スコア   ◇ すり抜け   果物 残機+1",
                20,
                HEIGHT - 29,
                font=self.small_font,
                color=(163, 175, 207),
            )
            if self.hit_flash > 0:
                pygame.draw.rect(
                    self.screen,
                    (255, 91, 116),
                    (3, 3, WIDTH - 6, HEIGHT - 6),
                    width=6,
                    border_radius=8,
                )
                self.text(
                    "被弾！",
                    WIDTH - 78,
                    91,
                    (255, 133, 146),
                    font=self.small_font,
                    center=True,
                )
            if self.state == "paused":
                shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                shade.fill((8, 12, 27, 185))
                self.screen.blit(shade, (0, 0))
                self.text(
                    "一時停止",
                    WIDTH // 2,
                    HEIGHT // 2 - 24,
                    (255, 244, 215),
                    font=self.big_font,
                    center=True,
                )
                self.text(
                    "P: 再開   T: タイトル   Esc: 終了",
                    WIDTH // 2,
                    HEIGHT // 2 + 34,
                    center=True,
                )
        elif self.state == "gameover":
            if not self.character_sprites.draw_portrait(
                self.screen, self.character, WIDTH // 2, 242, 58
            ):
                self.draw_ghost(WIDTH // 2, 242, 58)
            bubble = pygame.Rect(WIDTH // 2 + 82, 185, 205, 72)
            pygame.draw.polygon(
                self.screen,
                (247, 241, 229),
                [
                    (bubble.left + 8, bubble.bottom - 8),
                    (bubble.left - 16, bubble.bottom + 14),
                    (bubble.left + 37, bubble.bottom - 5),
                ],
            )
            pygame.draw.rect(self.screen, (247, 241, 229), bubble, border_radius=16)
            pygame.draw.rect(
                self.screen, (91, 101, 131), bubble, width=2, border_radius=16
            )
            line = "痛いのだ..." if self.character == 0 else "いたい..."
            self.text(line, bubble.centerx, bubble.centery, (40, 46, 65), center=True)
            self.text(
                "ゲームオーバー", WIDTH // 2, 422, font=self.big_font, center=True
            )
            self.text(f"スコア  {self.score}", WIDTH // 2, 486, center=True)
            self.text(
                "R でリトライ    Enter でタイトルへ", WIDTH // 2, 534, center=True
            )
        else:
            if not self.character_sprites.draw_portrait(
                self.screen, self.character, WIDTH // 2, 255, 48
            ):
                self.draw_ghost(WIDTH // 2, 255, 48)
            self.text(
                "ボスたちは飽きて帰っていった！",
                WIDTH // 2,
                360,
                (255, 226, 151),
                center=True,
            )
            self.text(
                f"クリア！   スコア  {self.score}",
                WIDTH // 2,
                423,
                font=self.big_font,
                center=True,
            )
            if self.difficulty == 3 and not self.extra_selected:
                self.text(
                    "Extraステージ解放！ タイトルで ↑ ↓ を押して選択",
                    WIDTH // 2,
                    482,
                    (165, 231, 206),
                    center=True,
                )
            elif self.extra_selected:
                self.text(
                    "Extraステージをクリア！",
                    WIDTH // 2,
                    482,
                    (165, 231, 206),
                    center=True,
                )
            self.text("Enter でタイトルへ", WIDTH // 2, 542, center=True)
        if self.state in ("gameover", "clear"):
            self.text(
                f"被弾 {self.hits}  果物 {self.collected['fruit']}  "
                f"得点カード {self.collected['score']}  "
                f"すり抜けカード {self.collected['pass']}",
                WIDTH // 2,
                574,
                font=self.small_font,
                center=True,
            )
        if self.progress_unsaved and self.state in ("title", "clear"):
            self.text(
                "Extra解放を保存できませんでした。Sで再保存（終了すると失われます）",
                WIDTH // 2,
                HEIGHT - 35,
                (255, 165, 145),
                self.small_font,
                center=True,
            )
        pygame.display.flip()

    def run(self) -> None:
        try:
            while True:
                dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
                for event in pygame.event.get():
                    self.handle_event(event)
                if self.control_bridge is not None:
                    self.control_bridge.drain(self.apply_control_request)
                self.update(dt)
                self.draw()
                if self.control_bridge is not None:
                    self.control_bridge.publish(
                        ControlSnapshot(
                            self._control_generation, self.available_controls()
                        )
                    )
        finally:
            if self.control_bridge is not None:
                self.control_bridge.close()


if __name__ == "__main__":
    try:
        Game().run()
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit(0)
