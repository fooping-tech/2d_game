from __future__ import annotations

import random

import pygame

from game.audio import AudioManager
from game.constants import FPS, HEIGHT, WIDTH
from game.fonts import load_fonts
from game.input import InputState, read_input
from game.scenes.base import Scene, SceneChange
from game.scenes.game_over import GameOverScene
from game.scenes.guardian import GuardianScene
from game.scenes.title import TitleScene
from game.storage import ScoreStore


def run() -> None:
    pygame.init()
    audio = AudioManager.create()
    pygame.display.set_caption("Vertical Jump")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    fonts = load_fonts()
    print(f"[font] {fonts.title.debug}")
    print(f"[audio] {audio.debug}")

    scores = ScoreStore()
    scores.load()

    scenes: dict[str, Scene] = {
        "title": TitleScene(fonts.title, fonts.small, audio),
        "guardian": GuardianScene(fonts.ui, fonts.small, fonts.tiny, audio),
    }
    scenes["game_over"] = GameOverScene(fonts.title, fonts.small, audio, scores)

    from game.scenes.loading import LoadingScene
    scenes["loading"] = LoadingScene(fonts.title, fonts.small)

    from game.scenes.play import PlayScene  # local import to avoid pygame init ordering issues

    scenes["play"] = PlayScene(fonts.ui, fonts.small, fonts.tiny, audio, rng=random.Random(1234))

    current = scenes["title"]
    current.enter({})

    running = True
    prev_inp: InputState | None = None

    while running:
        dt = clock.tick(FPS) / 1000.0
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                if current.name == "title":
                    running = False

        current.handle_events(events)
        inp = read_input(prev_inp, events)
        prev_inp = inp

        change = current.update(dt, inp)
        if isinstance(change, SceneChange):
            current = scenes[change.next_scene]
            current.enter(change.payload)

        current.draw(screen)
        pygame.display.flip()

    pygame.quit()
