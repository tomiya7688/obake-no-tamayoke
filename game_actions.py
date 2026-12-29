"""Descriptions of the game controls available on the current screen."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Control:
    id: str
    value: str
    actionable: bool = True
    selectable: bool = False


@dataclass(frozen=True)
class ControlRequest:
    """An operation captured while a particular screen was active."""

    generation: int
    control_id: str
    value: str | None = None


def controls_for(
    state: str, character: int, difficulty: str, focused: bool, unsaved: bool
) -> tuple[Control, ...]:
    """Return the controls available on this screen in display order."""
    if state == "title":
        controls = (
            Control("title.character", str(character), selectable=True),
            Control("title.stage", difficulty, selectable=True),
            Control("title.start", ""),
        )
    elif state == "playing":
        controls = (
            Control("game.status", "", False),
            Control("game.pause", "", focused),
        )
    elif state == "paused":
        controls = (Control("pause.resume", "", focused), Control("pause.title", ""))
    elif state == "gameover":
        controls = (
            Control("gameover.score", "", False),
            Control("gameover.retry", ""),
            Control("gameover.title", ""),
        )
    elif state == "clear":
        controls = (Control("clear.score", "", False), Control("clear.title", ""))
    else:
        controls = ()
    if state in ("title", "clear") and unsaved:
        controls += (
            Control("progress.warning", "", False),
            Control("progress.retry", ""),
        )
    return controls
