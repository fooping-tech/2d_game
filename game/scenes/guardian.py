from __future__ import annotations

from dataclasses import dataclass

import pygame

from game.constants import HEIGHT, WIDTH
from game.audio import AudioManager
from game.fonts import FontStack
from game.scenes.base import Scene, SceneChange


@dataclass
class Question:
    prompt: str
    options: list[str]


class GuardianScene(Scene):
    name = "guardian"

    def __init__(self, font: FontStack, small: FontStack, tiny: FontStack, audio: AudioManager) -> None:
        self._font = font
        self._small = small
        self._tiny = tiny
        self._audio = audio
        self._questions: list[Question] = [
            Question("世界観はどれが良い？", ["古代遺跡", "蒸気機関", "深海都市"]),
            Question("色合いはどれだ？", ["寒色", "暖色", "毒々しいネオン"]),
            Question("敵の雰囲気は？", ["ゆるい魔物", "機械兵", "影の獣"]),
            Question("アイテムの質感は？", ["宝石", "薬瓶", "古文書"]),
            Question("塔の危険は何だ？", ["棘", "呪い", "猛風"]),
        ]
        self._q_index = 0
        self._selection = 0  # 0..2 or 3=free
        self._free_text = ""
        self._answers: list[str] = []

        self._guardian_lines = [
            "よく来たなぁ小僧。",
            "私はこの塔の番人だ！ぐはは！",
            "貴様の旅路の“雰囲気”を決めてやろう…。",
            "3択に答えるか、自由に書け！",
        ]

    def enter(self, payload: dict) -> None:  # noqa: ARG002
        self._q_index = 0
        self._selection = 0
        self._free_text = ""
        self._answers = []

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    self._selection = (self._selection - 1) % 4
                elif e.key == pygame.K_DOWN:
                    self._selection = (self._selection + 1) % 4
                elif e.key == pygame.K_1:
                    self._selection = 0
                elif e.key == pygame.K_2:
                    self._selection = 1
                elif e.key == pygame.K_3:
                    self._selection = 2
                elif e.key == pygame.K_4:
                    self._selection = 3
                elif e.key == pygame.K_BACKSPACE:
                    if self._selection == 3 and self._free_text:
                        self._free_text = self._free_text[:-1]
                else:
                    if self._selection == 3 and e.unicode and e.unicode.isprintable():
                        if len(self._free_text) < 26:
                            self._free_text += e.unicode

    def _commit_answer(self) -> bool:
        q = self._questions[self._q_index]
        if self._selection == 3:
            text = self._free_text.strip()
            if not text:
                return False
            self._answers.append(text)
        else:
            self._answers.append(q.options[self._selection])
        self._free_text = ""
        self._selection = 0
        self._q_index += 1
        return True

    def update(self, dt: float, inp) -> SceneChange | None:  # type: ignore[override]  # noqa: ARG002
        if inp.back:
            return SceneChange("title", {})
        if inp.confirm:
            ok = self._commit_answer()
            if ok:
                self._audio.play("ui_confirm")
            if ok and self._q_index >= len(self._questions):
                prompt = " / ".join(self._answers)
                return SceneChange("loading", {"prompt": prompt})
        return None

    def draw(self, surf: pygame.Surface) -> None:
        surf.fill((16, 10, 10))

        y = 38
        for line in self._guardian_lines:
            t = self._small.render(line, (245, 235, 220))
            surf.blit(t, (40, y))
            y += 26

        panel = pygame.Rect(30, 150, WIDTH - 60, HEIGHT - 200)
        pygame.draw.rect(surf, (30, 20, 20), panel, border_radius=10)
        pygame.draw.rect(surf, (110, 80, 70), panel, width=2, border_radius=10)

        q = self._questions[self._q_index]
        header = self._font.render(f"Q{self._q_index+1}. {q.prompt}", (250, 245, 240))
        surf.blit(header, (panel.x + 18, panel.y + 18))

        base_y = panel.y + 80
        for idx in range(3):
            selected = self._selection == idx
            color = (255, 230, 150) if selected else (230, 220, 210)
            label = self._small.render(f"{idx+1}. {q.options[idx]}", color)
            surf.blit(label, (panel.x + 24, base_y + idx * 34))

        selected = self._selection == 3
        color = (255, 230, 150) if selected else (230, 220, 210)
        free_label = self._small.render("4. 自由記述:", color)
        surf.blit(free_label, (panel.x + 24, base_y + 3 * 34))

        box = pygame.Rect(panel.x + 160, base_y + 3 * 34 - 4, panel.w - 190, 28)
        pygame.draw.rect(surf, (10, 10, 10), box, border_radius=6)
        pygame.draw.rect(surf, (130, 110, 100), box, width=1, border_radius=6)
        typed = self._small.render(self._free_text or "（ここに入力）", (210, 210, 210))
        surf.blit(typed, (box.x + 8, box.y + 5))

        hint = self._tiny.render("↑↓ or 1-4 to select, Enter to confirm, Esc to return", (190, 180, 170))
        surf.blit(hint, (panel.x + 18, panel.bottom - 26))
