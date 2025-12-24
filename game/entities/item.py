from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass
class Item:
    kind: str
    rect: pygame.Rect
    taken: bool = False

    def draw(self, surf: pygame.Surface, camera: pygame.Vector2, color: tuple[int, int, int]) -> None:
        if self.taken:
            return
        r = self.rect.move(-int(camera.x), -int(camera.y))
        pygame.draw.rect(surf, color, r, border_radius=10)
        pygame.draw.rect(surf, (0, 0, 0), r, width=2, border_radius=10)

