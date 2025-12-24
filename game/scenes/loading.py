from __future__ import annotations

import pygame

from game.fonts import FontStack
from game.generation import GenerationJob
from game.scenes.base import Scene, SceneChange
from game.theme import build_theme


class LoadingScene(Scene):
    name = "loading"

    def __init__(self, title: FontStack, small: FontStack) -> None:
        self._title = title
        self._small = small
        self._job: GenerationJob | None = None
        self._prompt = ""
        self._theme_bg = (12, 12, 16)

    def enter(self, payload: dict) -> None:
        self._prompt = str(payload.get("prompt", ""))
        theme = build_theme(self._prompt or "default")
        self._theme_bg = theme.bg
        self._job = GenerationJob(prompt=self._prompt, seed=theme.seed)
        self._job.start()

    def update(self, dt: float, inp) -> SceneChange | None:  # type: ignore[override]  # noqa: ARG002
        job = self._job
        if job is None:
            return None
        prog, done, res = job.snapshot()
        if done and res is not None:
            return SceneChange(
                "play",
                {"prompt": self._prompt, "character": res.spec.to_dict()},
            )
        return None

    def draw(self, surf: pygame.Surface) -> None:
        surf.fill(self._theme_bg)
        title = self._title.render("生成中...", (240, 240, 245))
        surf.blit(title, (surf.get_width() // 2 - title.get_width() // 2, 160))

        prompt = self._prompt[:56]
        if prompt:
            p = self._small.render(prompt, (200, 200, 210))
            surf.blit(p, (surf.get_width() // 2 - p.get_width() // 2, 210))

        prog = 0.0
        if self._job is not None:
            prog, _, _ = self._job.snapshot()

        bar_w = 520
        bar_h = 18
        x = surf.get_width() // 2 - bar_w // 2
        y = 280
        pygame.draw.rect(surf, (0, 0, 0), pygame.Rect(x - 2, y - 2, bar_w + 4, bar_h + 4), border_radius=8)
        pygame.draw.rect(surf, (60, 60, 70), pygame.Rect(x, y, bar_w, bar_h), border_radius=8)
        pygame.draw.rect(surf, (245, 220, 140), pygame.Rect(x, y, int(bar_w * prog), bar_h), border_radius=8)

        pct = self._small.render(f"{int(prog * 100):3d}%", (230, 230, 240))
        surf.blit(pct, (surf.get_width() // 2 - pct.get_width() // 2, y + 30))

