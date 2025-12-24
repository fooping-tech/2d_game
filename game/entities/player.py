from __future__ import annotations

from dataclasses import dataclass

import pygame

from game.constants import (
    INVULN_SECONDS_ON_HIT,
    JUMP_CHARGE_SECONDS,
    JUMP_MAX_VY,
    JUMP_MIN_VY,
    PLAYER_H,
    PLAYER_MAX_X_SPEED,
    PLAYER_W,
    PLAYER_X_ACCEL,
    PLAYER_X_FRICTION,
)
from game.util import clamp, lerp


@dataclass
class Player:
    pos: pygame.Vector2
    vel: pygame.Vector2
    grounded: bool = False

    hp: int = 3
    max_hp: int = 3
    invuln: float = 0.0

    charge: float = 0.0

    speed_boost: float = 0.0
    jump_boost: float = 0.0
    phase: float = 0.0
    invuln_item: float = 0.0

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.pos.x), int(self.pos.y), PLAYER_W, PLAYER_H)

    def is_invulnerable(self) -> bool:
        return self.invuln > 0.0 or self.invuln_item > 0.0

    def can_phase(self) -> bool:
        return self.phase > 0.0

    def x_speed_mult(self) -> float:
        return 1.55 if self.speed_boost > 0.0 else 1.0

    def jump_mult(self) -> float:
        return 1.45 if self.jump_boost > 0.0 else 1.0

    def update_timers(self, dt: float) -> None:
        self.invuln = max(0.0, self.invuln - dt)
        self.speed_boost = max(0.0, self.speed_boost - dt)
        self.jump_boost = max(0.0, self.jump_boost - dt)
        self.phase = max(0.0, self.phase - dt)
        self.invuln_item = max(0.0, self.invuln_item - dt)

    def apply_damage(self, amount: int) -> bool:
        if self.is_invulnerable():
            return False
        self.hp = max(0, self.hp - amount)
        self.invuln = INVULN_SECONDS_ON_HIT
        return True

    def heal_max_hp(self, amount: int, cap: int = 8) -> None:
        self.max_hp = min(cap, self.max_hp + amount)
        self.hp = min(self.max_hp, self.hp + amount)

    def update_horizontal(self, dt: float, left: bool, right: bool) -> None:
        target = 0.0
        if left and not right:
            target = -1.0
        elif right and not left:
            target = 1.0

        accel = PLAYER_X_ACCEL * self.x_speed_mult()
        if target != 0.0:
            self.vel.x += target * accel * dt
        else:
            if self.vel.x > 0:
                self.vel.x = max(0.0, self.vel.x - PLAYER_X_FRICTION * dt)
            elif self.vel.x < 0:
                self.vel.x = min(0.0, self.vel.x + PLAYER_X_FRICTION * dt)

        max_speed = PLAYER_MAX_X_SPEED * self.x_speed_mult()
        self.vel.x = clamp(self.vel.x, -max_speed, max_speed)

    def update_jump_charge(self, dt: float, jump_down: bool, jump_released: bool) -> bool:
        if self.grounded and jump_down:
            self.charge = clamp(self.charge + dt / JUMP_CHARGE_SECONDS, 0.0, 1.0)
        if self.grounded and jump_released:
            power = lerp(JUMP_MIN_VY, JUMP_MAX_VY, self.charge) * self.jump_mult()
            self.vel.y = -power
            self.grounded = False
            self.charge = 0.0
            return True
        if not jump_down and self.charge > 0.0 and not self.grounded:
            self.charge = 0.0
        return False

    def draw(self, surf: pygame.Surface, camera: pygame.Vector2, theme_color: tuple[int, int, int], style: str) -> None:
        r = self.rect().move(-int(camera.x), -int(camera.y))

        if self.is_invulnerable() and int(pygame.time.get_ticks() / 80) % 2 == 0:
            return

        if style == "round":
            pygame.draw.ellipse(surf, theme_color, r)
        elif style == "spiky":
            cx, cy = r.center
            pts = [(cx, r.top), (r.right, cy), (cx, r.bottom), (r.left, cy)]
            pygame.draw.polygon(surf, theme_color, pts)
        else:
            pygame.draw.rect(surf, theme_color, r, border_radius=8)

        pygame.draw.rect(surf, (0, 0, 0), r, width=2, border_radius=8)

    def draw_face(
        self,
        surf: pygame.Surface,
        camera: pygame.Vector2,
        eye_style: str,
        mouth_style: str,
        hat_style: str,
    ) -> None:
        r = self.rect().move(-int(camera.x), -int(camera.y))
        if r.w < 10 or r.h < 10:
            return

        cx, cy = r.center
        eye_y = r.top + int(r.h * 0.35)
        eye_dx = int(r.w * 0.18)
        eye_r = max(1, int(min(r.w, r.h) * 0.06))

        col = (0, 0, 0)
        if eye_style == "sleepy":
            pygame.draw.line(surf, col, (cx - eye_dx - 6, eye_y), (cx - eye_dx + 6, eye_y), 2)
            pygame.draw.line(surf, col, (cx + eye_dx - 6, eye_y), (cx + eye_dx + 6, eye_y), 2)
        else:
            pygame.draw.circle(surf, col, (cx - eye_dx, eye_y), eye_r)
            pygame.draw.circle(surf, col, (cx + eye_dx, eye_y), eye_r)
            if eye_style == "angry":
                pygame.draw.line(surf, col, (cx - eye_dx - 8, eye_y - 8), (cx - eye_dx + 6, eye_y - 4), 2)
                pygame.draw.line(surf, col, (cx + eye_dx - 6, eye_y - 4), (cx + eye_dx + 8, eye_y - 8), 2)

        mouth_y = r.top + int(r.h * 0.64)
        if mouth_style == "flat":
            pygame.draw.line(surf, col, (cx - 10, mouth_y), (cx + 10, mouth_y), 2)
        elif mouth_style == "fang":
            pygame.draw.line(surf, col, (cx - 12, mouth_y), (cx + 12, mouth_y), 2)
            pygame.draw.polygon(surf, col, [(cx - 2, mouth_y), (cx + 2, mouth_y), (cx, mouth_y + 6)])
        else:
            pygame.draw.arc(surf, col, pygame.Rect(cx - 14, mouth_y - 8, 28, 16), 0.0, 3.14159, 2)

        if hat_style == "triangle":
            pts = [(cx, r.top - 10), (cx - 16, r.top + 8), (cx + 16, r.top + 8)]
            pygame.draw.polygon(surf, col, pts, width=2)
        elif hat_style == "halo":
            pygame.draw.ellipse(surf, col, pygame.Rect(cx - 18, r.top - 14, 36, 10), width=2)
