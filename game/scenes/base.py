from __future__ import annotations

from dataclasses import dataclass

import pygame

from game.input import InputState


@dataclass(frozen=True)
class SceneChange:
    next_scene: str
    payload: dict


class Scene:
    name: str = "base"

    def enter(self, payload: dict) -> None:  # noqa: ARG002
        return

    def handle_events(self, events: list[pygame.event.Event]) -> None:  # noqa: ARG002
        return

    def update(self, dt: float, inp: InputState) -> SceneChange | None:  # noqa: ARG002
        return None

    def draw(self, surf: pygame.Surface) -> None:  # noqa: ARG002
        return

