from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass
class Platform:
    rect: pygame.Rect

    def draw(self, surf: pygame.Surface, camera: pygame.Vector2, color: tuple[int, int, int]) -> None:
        r = self.rect.move(-int(camera.x), -int(camera.y))
        pygame.draw.rect(surf, color, r, border_radius=6)

