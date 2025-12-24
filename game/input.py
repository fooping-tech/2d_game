from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass
class InputState:
    left: bool = False
    right: bool = False
    jump_down: bool = False
    jump_pressed: bool = False
    jump_released: bool = False
    confirm: bool = False
    back: bool = False


def read_input(prev: InputState | None, events: list[pygame.event.Event]) -> InputState:
    state = InputState()
    keys = pygame.key.get_pressed()
    state.left = bool(keys[pygame.K_LEFT] or keys[pygame.K_a])
    state.right = bool(keys[pygame.K_RIGHT] or keys[pygame.K_d])
    state.jump_down = bool(keys[pygame.K_SPACE] or keys[pygame.K_z])

    if prev is None:
        prev = InputState()
    state.jump_pressed = (not prev.jump_down) and state.jump_down
    state.jump_released = prev.jump_down and (not state.jump_down)

    for e in events:
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                state.confirm = True
            if e.key == pygame.K_ESCAPE:
                state.back = True
    return state
