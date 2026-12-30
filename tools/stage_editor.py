"""Standalone developer Stage Editor for おばけの弾除け (stdlib tkinter).

Completely separate from the game runtime (``main.py`` / Pygame).
Workflow:
1. Click inside the arena to add move waypoints for the ghost witness path
   (or use "停止を追加" to hold still at the current spot).
2. Click "弾を逆算生成" to pack dense bullets that strictly miss the path.
3. Click "再生 / 停止" to preview the ghost and bullets animated in real time.
4. Click "stages/ に追加保存" to add the next numbered JSON stage file.

Run from the repository root:
    .venv\\Scripts\\python.exe tools\\stage_editor.py
"""

from __future__ import annotations

import math
from pathlib import Path
import random
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from safe_path_stage import (  # noqa: E402
    ArenaBounds,
    SafePathStage,
    Waypoint,
    build_witness_path,
    min_clearance_to_path,
    position_at,
)
from stage_loader import (  # noqa: E402
    DEFAULT_STAGES_DIR,
    DIFFICULTIES,
    StageDefinition,
    build_stage_from_definition,
    default_boss_position,
    load_stage_definition,
    next_stage_number,
    save_stage_definition,
)

GAME_W, GAME_H = 960, 640
SCALE = 0.8
CANVAS_W, CANVAS_H = int(GAME_W * SCALE), int(GAME_H * SCALE)
MAX_SPEED = 280.0


class StageEditorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("おばけの弾除け — Stage Editor (開発者用)")
        self.bounds = ArenaBounds()
        self.witness: list[Waypoint] = [Waypoint(0.0, 480.0, 545.0)]
        self.generated: SafePathStage | None = None
        self.playing = False
        self.sim_time = 0.0
        self.current_path: Path | None = None
        self._build_ui()
        self._redraw()

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=8)
        outer.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(
            outer,
            width=CANVAS_W,
            height=CANVAS_H,
            bg="#0d1122",
            highlightthickness=1,
            highlightbackground="#394466",
        )
        self.canvas.grid(row=0, column=0, rowspan=2, sticky="nw", padx=(0, 10))
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        panel = ttk.Frame(outer)
        panel.grid(row=0, column=1, sticky="nw")

        self.difficulty_var = tk.StringVar(value="lunatic")
        self.title_var = tk.StringVar(value="Custom Stage")
        self.duration_var = tk.DoubleVar(value=25.0)
        self.seed_var = tk.IntVar(value=1)
        self.interval_var = tk.DoubleVar(value=0.50)
        self.ring_var = tk.IntVar(value=24)
        self.aimed_var = tk.IntVar(value=12)
        self.speed_var = tk.DoubleVar(value=275.0)
        self.margin_var = tk.DoubleVar(value=4.0)
        self.status_var = tk.StringVar(
            value="キャンバスをクリックして移動点を追加（またはランダム生成）"
        )

        row = 0
        ttk.Label(panel, text="難易度").grid(row=row, column=0, sticky="w")
        ttk.Combobox(
            panel,
            textvariable=self.difficulty_var,
            values=DIFFICULTIES,
            state="readonly",
            width=14,
        ).grid(row=row, column=1, sticky="ew", pady=2)
        row += 1

        fields = [
            ("タイトル", self.title_var),
            ("時間 (秒)", self.duration_var),
            ("シード", self.seed_var),
            ("発射間隔 (秒)", self.interval_var),
            ("リング弾数", self.ring_var),
            ("狙い周り弾数", self.aimed_var),
            ("弾速 px/秒", self.speed_var),
            ("余裕幅 px", self.margin_var),
        ]
        for label, var in fields:
            ttk.Label(panel, text=label).grid(row=row, column=0, sticky="w")
            ttk.Entry(panel, textvariable=var, width=18).grid(
                row=row, column=1, sticky="ew", pady=2
            )
            row += 1

        ttk.Separator(panel, orient=tk.HORIZONTAL).grid(
            row=row, column=0, columnspan=2, sticky="ew", pady=8
        )
        row += 1

        buttons = [
            ("停止を追加 (+0.5秒)", self._add_stop),
            ("1つ戻す", self._undo_waypoint),
            ("パス初期化", self._reset_path),
            ("パスをランダム生成", self._random_path),
            ("弾を逆算生成", self._generate_bullets),
            ("再生 / 停止", self._toggle_play),
            ("ステージを開く...", self._open_stage),
            ("stages/ に新規追加", self._add_stage),
            ("上書き保存", self._overwrite_stage),
        ]
        for label, cmd in buttons:
            ttk.Button(panel, text=label, command=cmd).grid(
                row=row, column=0, columnspan=2, sticky="ew", pady=2
            )
            row += 1

        ttk.Label(outer, textvariable=self.status_var, wraplength=CANVAS_W + 240).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(8, 0)
        )

    def _to_canvas(self, x: float, y: float) -> tuple[float, float]:
        return x * SCALE, y * SCALE

    def _to_game(self, cx: float, cy: float) -> tuple[float, float]:
        return self.bounds.clamp(cx / SCALE, cy / SCALE)

    def _on_canvas_click(self, event: tk.Event) -> None:
        gx, gy = self._to_game(event.x, event.y)
        last = self.witness[-1]
        duration = max(1.0, float(self.duration_var.get()))
        if last.t >= duration:
            self.status_var.set(
                "ステージ時間に達しています。戻すか時間を延ばしてください。"
            )
            return
        dist = math.hypot(gx - last.x, gy - last.y)
        dt = max(0.25, dist / (MAX_SPEED * 0.85))
        t_next = min(duration, last.t + dt)
        self.witness.append(Waypoint(t_next, gx, gy))
        self.generated = None
        self.status_var.set(
            f"移動点を追加: ({gx:.0f}, {gy:.0f}) @ t={t_next:.2f}s (計{len(self.witness)}点)"
        )
        self._redraw()

    def _add_stop(self) -> None:
        last = self.witness[-1]
        duration = max(1.0, float(self.duration_var.get()))
        t_next = min(duration, last.t + 0.5)
        if t_next <= last.t:
            self.status_var.set("これ以上停止を追加できません。")
            return
        self.witness.append(Waypoint(t_next, last.x, last.y))
        self.generated = None
        self.status_var.set(f"停止を追加: @ t={t_next:.2f}s")
        self._redraw()

    def _undo_waypoint(self) -> None:
        if len(self.witness) > 1:
            self.witness.pop()
            self.generated = None
            self.status_var.set(f"1点戻しました (計{len(self.witness)}点)")
            self._redraw()

    def _reset_path(self) -> None:
        self.playing = False
        self.sim_time = 0.0
        self.witness = [Waypoint(0.0, 480.0, 545.0)]
        self.generated = None
        self.current_path = None
        self.status_var.set("パスを初期化しました。")
        self._redraw()

    def _random_path(self) -> None:
        seed = int(self.seed_var.get())
        duration = float(self.duration_var.get())
        self.witness = list(
            build_witness_path(
                duration=duration,
                bounds=self.bounds,
                start=(480.0, 545.0),
                max_speed=MAX_SPEED,
                rng=random.Random(seed),
            )
        )
        self.generated = None
        self.status_var.set(
            f"ランダム軌道生成完了 (seed={seed}, {len(self.witness)}点)"
        )
        self._redraw()

    def _current_definition(self, stage_number: int) -> StageDefinition:
        duration = float(self.duration_var.get())
        path = list(self.witness)
        if len(path) < 2:
            path.append(Waypoint(duration, path[0].x, path[0].y))
        elif path[-1].t < duration:
            path.append(Waypoint(duration, path[-1].x, path[-1].y))
        return StageDefinition(
            difficulty=self.difficulty_var.get(),
            stage_number=stage_number,
            title=self.title_var.get().strip() or f"Stage {stage_number:02d}",
            duration=duration,
            seed=int(self.seed_var.get()),
            fire_start=1.0,
            fire_interval=float(self.interval_var.get()),
            ring_count=int(self.ring_var.get()),
            aimed_count=int(self.aimed_var.get()),
            base_speed=float(self.speed_var.get()),
            margin=float(self.margin_var.get()),
            witness=tuple(path),
        )

    def _generate_bullets(self) -> None:
        try:
            definition = self._current_definition(1)
            stage = build_stage_from_definition(definition)
        except Exception as exc:
            messagebox.showerror("生成エラー", str(exc))
            return
        self.generated = stage
        min_gap = min(
            (
                min_clearance_to_path(b, stage.witness, stage.duration)
                - (stage.player_radius + b.radius)
                for b in stage.bullets
            ),
            default=math.inf,
        )
        self.sim_time = 0.0
        self.status_var.set(
            f"生成完了: 弾数 {len(stage.bullets)} / 最小余裕 {min_gap:.2f}px"
        )
        self._redraw()

    def _toggle_play(self) -> None:
        if self.generated is None:
            self._generate_bullets()
            if self.generated is None:
                return
        self.playing = not self.playing
        if self.playing:
            self._tick()

    def _tick(self) -> None:
        if not self.playing or self.generated is None:
            return
        self.sim_time += 1.0 / 30.0
        if self.sim_time > self.generated.duration:
            self.sim_time = 0.0
        self._redraw()
        self.root.after(33, self._tick)

    def _open_stage(self) -> None:
        chosen = filedialog.askopenfilename(
            initialdir=str(DEFAULT_STAGES_DIR),
            filetypes=[("Stage JSON", "*.json")],
        )
        if not chosen:
            return
        try:
            definition = load_stage_definition(Path(chosen))
        except Exception as exc:
            messagebox.showerror("読込エラー", str(exc))
            return
        self.current_path = Path(chosen)
        self.difficulty_var.set(definition.difficulty)
        self.title_var.set(definition.title)
        self.duration_var.set(definition.duration)
        self.seed_var.set(definition.seed)
        self.interval_var.set(definition.fire_interval)
        self.ring_var.set(definition.ring_count)
        self.aimed_var.set(definition.aimed_count)
        self.speed_var.set(definition.base_speed)
        self.margin_var.set(definition.margin)
        self.witness = list(definition.witness)
        self.generated = build_stage_from_definition(definition)
        self.sim_time = 0.0
        self.status_var.set(f"読込完了: {chosen} (弾数 {len(self.generated.bullets)})")
        self._redraw()

    def _add_stage(self) -> None:
        difficulty = self.difficulty_var.get()
        number = next_stage_number(difficulty)
        definition = self._current_definition(number)
        saved = save_stage_definition(definition, overwrite=False)
        self.current_path = saved
        self.status_var.set(f"stages/ に追加保存しました: {saved}")
        messagebox.showinfo("保存完了", f"新規ステージを追加しました:\n{saved}")

    def _overwrite_stage(self) -> None:
        if self.current_path is None:
            self._add_stage()
            return
        stem = self.current_path.stem.removeprefix("stage_")
        number = (
            int(stem)
            if stem.isdigit()
            else next_stage_number(self.difficulty_var.get())
        )
        definition = self._current_definition(number)
        saved = save_stage_definition(definition, overwrite=True)
        self.status_var.set(f"上書き保存しました: {saved}")

    def _redraw(self) -> None:
        self.canvas.delete("all")
        # Arena bounds.
        lx, ly = self._to_canvas(self.bounds.left, self.bounds.top)
        rx, ry = self._to_canvas(self.bounds.right, self.bounds.bottom)
        self.canvas.create_rectangle(lx, ly, rx, ry, outline="#304068", width=1)

        # Boss marker.
        bx, by = self._to_canvas(*default_boss_position(self.sim_time))
        self.canvas.create_oval(
            bx - 12, by - 12, bx + 12, by + 12, outline="#99acff", width=2
        )

        # Witness trajectory.
        if len(self.witness) >= 2:
            coords: list[float] = []
            for wp in self.witness:
                cx, cy = self._to_canvas(wp.x, wp.y)
                coords.extend((cx, cy))
            self.canvas.create_line(*coords, fill="#6ae0b8", width=2, dash=(4, 3))
        for start, end in zip(self.witness, self.witness[1:]):
            if start.x == end.x and start.y == end.y:
                cx, cy = self._to_canvas(start.x, start.y)
                self.canvas.create_oval(
                    cx - 5, cy - 5, cx + 5, cy + 5, outline="#ffd878", width=2
                )

        # Active bullets at sim_time.
        if self.generated is not None:
            for bullet in self.generated.bullets:
                if bullet.spawn_t > self.sim_time:
                    continue
                age = self.sim_time - bullet.spawn_t
                gx = bullet.x + bullet.vx * age
                gy = bullet.y + bullet.vy * age
                if not (-30 <= gx <= GAME_W + 30 and -30 <= gy <= GAME_H + 30):
                    continue
                cx, cy = self._to_canvas(gx, gy)
                r = bullet.radius * SCALE
                self.canvas.create_oval(
                    cx - r, cy - r, cx + r, cy + r, fill="#ff6f87", outline="#ffd5dc"
                )

        # Ghost witness position at sim_time.
        gx, gy = position_at(tuple(self.witness), self.sim_time)
        cx, cy = self._to_canvas(gx, gy)
        pr = 16 * SCALE
        self.canvas.create_oval(
            cx - pr,
            cy - pr,
            cx + pr,
            cy + pr,
            fill="#f5f8ff",
            outline="#6ae0b8",
            width=2,
        )


def main() -> None:
    root = tk.Tk()
    StageEditorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
