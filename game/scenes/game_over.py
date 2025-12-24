from __future__ import annotations

import pygame

from game.constants import HEIGHT, WIDTH
from game.audio import AudioManager
from game.fonts import FontStack
from game.scenes.base import Scene, SceneChange
from game.storage import RunRecord, ScoreStore


class GameOverScene(Scene):
    name = "game_over"

    def __init__(self, font: FontStack, small: FontStack, audio: AudioManager, scores: ScoreStore) -> None:
        self._font = font
        self._small = small
        self._audio = audio
        self._scores = scores
        self._payload: dict = {}
        self._ranking: list[RunRecord] = []

    def enter(self, payload: dict) -> None:
        self._payload = payload
        self._audio.play("game_over")
        floor = int(payload.get("floor", 0))
        reason = str(payload.get("reason", "defeated"))
        prompt = str(payload.get("prompt", ""))
        try:
            self._scores.record(RunRecord.create(floor=floor, reason=reason, prompt=prompt))
        except Exception:
            pass
        self._ranking = self._scores.top(10)

    def update(self, dt: float, inp) -> SceneChange | None:  # type: ignore[override]  # noqa: ARG002
        if inp.confirm:
            self._audio.play("ui_confirm")
            return SceneChange("guardian", {})
        if inp.back:
            self._audio.play("ui_confirm")
            return SceneChange("title", {})
        return None

    def draw(self, surf: pygame.Surface) -> None:
        surf.fill((8, 8, 10))
        title = self._font.render("GAME OVER", (255, 220, 220))
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 140))

        floor = self._payload.get("floor", 0)
        reason = self._payload.get("reason", "defeated")
        line1 = self._small.render(f"FLOOR: {floor}", (230, 230, 240))
        hs = self._scores.highscore
        line2 = self._small.render(f"HIGHSCORE: {hs}", (200, 200, 210))
        line3 = self._small.render(f"REASON: {reason}", (180, 180, 195))
        surf.blit(line1, (WIDTH // 2 - line1.get_width() // 2, 220))
        surf.blit(line2, (WIDTH // 2 - line2.get_width() // 2, 250))
        surf.blit(line3, (WIDTH // 2 - line3.get_width() // 2, 278))

        y = 320
        header = self._small.render("RANKING (TOP 10)", (230, 230, 240))
        surf.blit(header, (WIDTH // 2 - header.get_width() // 2, y))
        y += 28
        for i, r in enumerate(self._ranking[:10], start=1):
            p = (r.prompt or "")[:18]
            row = self._small.render(f"{i:2d}. {r.floor:4d}F  {p}", (200, 200, 210))
            surf.blit(row, (WIDTH // 2 - 240, y))
            y += 22
            if y > HEIGHT - 160:
                break

        hint = self._small.render("Enter: retry   Esc: title", (190, 190, 210))
        surf.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 120))
