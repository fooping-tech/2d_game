from __future__ import annotations

import pygame

from game.constants import HEIGHT, WIDTH
from game.fonts import FontStack
from game.audio import AudioManager
from game.scenes.base import Scene, SceneChange


class TitleScene(Scene):
    name = "title"

    def __init__(self, font: FontStack, small: FontStack, audio: AudioManager) -> None:
        self._font = font
        self._small = small
        self._audio = audio
        self._t = 0.0

    def update(self, dt: float, inp) -> SceneChange | None:  # type: ignore[override]
        self._t += dt
        if inp.confirm:
            self._audio.play("ui_confirm")
            return SceneChange("guardian", {})
        return None

    def draw(self, surf: pygame.Surface) -> None:
        surf.fill((10, 10, 16))
        title = self._font.render("VERTICAL JUMP", (240, 240, 245))
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 130))
        hint = self._small.render("Enter: start   Esc: quit", (190, 190, 210))
        surf.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 210))
        msg = self._small.render("←/→ move  Space/Z charge jump", (200, 200, 220))
        surf.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 250))

        if int(self._t * 2) % 2 == 0:
            press = self._small.render("PRESS ENTER", (255, 240, 150))
            surf.blit(press, (WIDTH // 2 - press.get_width() // 2, HEIGHT - 110))
