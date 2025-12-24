from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

import pygame


@dataclass(frozen=True)
class FontStack:
    fonts: tuple[pygame.font.Font, ...]
    debug: str

    def render(self, text: str, color: tuple[int, int, int], antialias: bool = True) -> pygame.Surface:
        if len(self.fonts) == 1:
            return self.fonts[0].render(text, antialias, color)
        if not text:
            return self.fonts[0].render("", antialias, color)

        # Pick a font per character based on whether metrics exist for that glyph.
        chosen_fonts: list[pygame.font.Font] = []
        for ch in text:
            best = self.fonts[0]
            for f in self.fonts:
                m = f.metrics(ch)
                if m and m[0] is not None:
                    best = f
                    break
            chosen_fonts.append(best)

        # Group consecutive characters by the same font to reduce render calls.
        runs: list[tuple[pygame.font.Font, str]] = []
        run_font = chosen_fonts[0]
        run_text = text[0]
        for f, ch in zip(chosen_fonts[1:], text[1:]):
            if f is run_font:
                run_text += ch
            else:
                runs.append((run_font, run_text))
                run_font = f
                run_text = ch
        runs.append((run_font, run_text))

        rendered: list[tuple[pygame.font.Font, pygame.Surface]] = [
            (f, f.render(s, antialias, color)) for (f, s) in runs
        ]
        widths = [surf.get_width() for _, surf in rendered]
        total_w = sum(widths)
        if total_w <= 0:
            total_w = 1

        max_ascent = max(f.get_ascent() for f, _ in rendered)
        max_descent = max(abs(f.get_descent()) for f, _ in rendered)
        total_h = max(1, max_ascent + max_descent)

        out = pygame.Surface((total_w, total_h), flags=pygame.SRCALPHA)
        x = 0
        for f, surf in rendered:
            y = max_ascent - f.get_ascent()
            out.blit(surf, (x, y))
            x += surf.get_width()
        return out


@dataclass(frozen=True)
class FontSet:
    title: FontStack
    ui: FontStack
    small: FontStack
    tiny: FontStack


_CANDIDATES = [
    # Wide coverage fonts first (often cover more Kanji).
    "Noto Sans CJK JP",
    "Noto Sans JP",
    "Source Han Sans JP",
    "IPAGothic",
    "IPAexGothic",
    # macOS
    "Hiragino Sans",
    "Hiragino Kaku Gothic ProN",
    "Hiragino Kaku Gothic Pro",
    "AppleGothic",
    # Windows
    "Yu Gothic",
    "YuGothic",
    "Meiryo",
    "MS Gothic",
    # Linux (varies)
    "TakaoGothic",
    "VL Gothic",
]


def _split_paths(value: str) -> list[str]:
    parts = []
    for p in value.split(os.pathsep):
        p = p.strip()
        if p:
            parts.append(p)
    return parts


def _resolve_font_paths() -> tuple[list[str], str]:
    paths: list[str] = []

    env_paths = os.environ.get("GAME_FONT_PATHS")
    if env_paths:
        for p in _split_paths(env_paths):
            if os.path.exists(p):
                paths.append(p)
        if paths:
            return _dedupe(paths), f"GAME_FONT_PATHS={env_paths}"

    env_path = os.environ.get("GAME_FONT_PATH")
    if env_path:
        if os.path.exists(env_path):
            return [env_path], f"GAME_FONT_PATH={env_path}"
        return [], f"GAME_FONT_PATH not found: {env_path}"

    # `match_font` returns a file path if the family is installed.
    for name in _CANDIDATES:
        path = pygame.font.match_font(name)
        if path:
            paths.append(path)
    if paths:
        return _dedupe(paths), f"match_font={_CANDIDATES[0]}.. ({paths[0]})"

    return [], "fallback=pygame default"


def _dedupe(paths: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for p in paths:
        if p in seen:
            continue
        out.append(p)
        seen.add(p)
    return out


@lru_cache(maxsize=32)
def _load_stack(size: int) -> tuple[FontStack, str]:
    paths, debug = _resolve_font_paths()
    if not paths:
        f = pygame.font.Font(None, size)
        return FontStack(fonts=(f,), debug=debug), debug

    fonts = tuple(pygame.font.Font(p, size) for p in paths)
    return FontStack(fonts=fonts, debug=debug), debug


def load_fonts() -> FontSet:
    title, dbg = _load_stack(52)
    ui, _ = _load_stack(32)
    small, _ = _load_stack(24)
    tiny, _ = _load_stack(20)
    return FontSet(title=title, ui=ui, small=small, tiny=tiny)
