from __future__ import annotations

from dataclasses import dataclass
import math

import pygame

from game.util import clamp


@dataclass
class Enemy:
    kind: str
    rect: pygame.Rect
    vel: pygame.Vector2
    alive: bool = True
    can_stomp: bool = True

    t: float = 0.0
    state: int = 0

    def update(self, dt: float) -> None:
        self.t += dt
        self.rect.x += int(self.vel.x * dt)
        self.rect.y += int(self.vel.y * dt)

    def draw(self, surf: pygame.Surface, camera: pygame.Vector2, color: tuple[int, int, int], danger: tuple[int, int, int]) -> None:
        if not self.alive:
            return
        r = self.rect.move(-int(camera.x), -int(camera.y))
        base = color
        if self.kind == "spiker" and self.state == 1:
            base = danger
        pygame.draw.rect(surf, base, r, border_radius=10)
        pygame.draw.rect(surf, (0, 0, 0), r, width=2, border_radius=10)

        if self.kind == "spiker" and self.state == 1:
            cx, cy = r.center
            spikes = [
                (cx - 14, r.top),
                (cx, r.top - 14),
                (cx + 14, r.top),
            ]
            pygame.draw.polygon(surf, danger, spikes)


def make_walker(x: int, y: int) -> Enemy:
    return Enemy(kind="walker", rect=pygame.Rect(x, y, 42, 34), vel=pygame.Vector2(70, 0), can_stomp=True)


def make_flyer(x: int, y: int) -> Enemy:
    return Enemy(kind="flyer", rect=pygame.Rect(x, y, 46, 30), vel=pygame.Vector2(110, 0), can_stomp=True)


def make_jumper(x: int, y: int) -> Enemy:
    return Enemy(kind="jumper", rect=pygame.Rect(x, y, 40, 36), vel=pygame.Vector2(0, 0), can_stomp=True)


def make_spiker(x: int, y: int) -> Enemy:
    return Enemy(kind="spiker", rect=pygame.Rect(x, y, 46, 40), vel=pygame.Vector2(0, 0), can_stomp=True)


def make_giant(x: int, y: int) -> Enemy:
    e = Enemy(kind="giant", rect=pygame.Rect(x, y, 130, 90), vel=pygame.Vector2(40, 0), can_stomp=False)
    return e


def update_enemy_behavior(enemy: Enemy, dt: float, world_bounds_x: tuple[int, int]) -> None:
    if not enemy.alive:
        return
    left_x, right_x = world_bounds_x
    r = enemy.rect

    if enemy.kind == "walker":
        if r.left < left_x or r.right > right_x:
            enemy.vel.x *= -1
            r.clamp_ip(pygame.Rect(left_x, -10**9, right_x - left_x, 2 * 10**9))
    elif enemy.kind == "flyer":
        enemy.vel.y = 70.0 * math.sin(enemy.t * 2.3)
        if r.left < left_x or r.right > right_x:
            enemy.vel.x *= -1
        enemy.vel.x = clamp(enemy.vel.x, -150, 150)
    elif enemy.kind == "jumper":
        if enemy.t - int(enemy.t) < dt and enemy.state == 0:
            enemy.state = 1
            enemy.vel.y = -680
        enemy.vel.y += 1800 * dt
        if enemy.rect.y > 10**8:
            enemy.rect.y = 10**8
    elif enemy.kind == "spiker":
        period = 1.8
        phase = (enemy.t % period) / period
        enemy.state = 1 if phase > 0.62 else 0
    elif enemy.kind == "giant":
        if r.left < left_x or r.right > right_x:
            enemy.vel.x *= -1
