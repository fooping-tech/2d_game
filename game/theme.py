from __future__ import annotations

import colorsys
import hashlib
import random
from dataclasses import dataclass


def _seed_from_text(text: str) -> int:
    digest = hashlib.sha256(text.strip().encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big", signed=False)


def _hsv_to_rgb255(h: float, s: float, v: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


@dataclass(frozen=True)
class Theme:
    prompt: str
    seed: int
    bg: tuple[int, int, int]
    fg: tuple[int, int, int]
    accent: tuple[int, int, int]
    danger: tuple[int, int, int]
    shape_style: str
    item_names: dict[str, str]


def build_theme(prompt: str) -> Theme:
    seed = _seed_from_text(prompt)
    rng = random.Random(seed)

    base_h = rng.random()
    bg = _hsv_to_rgb255(base_h, 0.35, 0.12)
    fg = _hsv_to_rgb255((base_h + 0.08) % 1.0, 0.30, 0.82)
    accent = _hsv_to_rgb255((base_h + 0.52) % 1.0, 0.70, 0.92)
    danger = _hsv_to_rgb255((base_h + 0.95) % 1.0, 0.85, 0.92)

    shape_style = rng.choice(["round", "blocky", "spiky"])

    vocab = [
        "魔導",
        "蒸気",
        "海底",
        "古代",
        "砂漠",
        "夜会",
        "蛍光",
        "毒霧",
        "お菓子",
        "機械",
    ]
    word = rng.choice(vocab)
    item_names = {
        "speed": f"{word}の脚",
        "jump": f"{word}の跳躍",
        "phase": f"{word}の虚ろ",
        "invuln": f"{word}の護り",
        "hp": f"{word}の心臓",
    }

    return Theme(
        prompt=prompt,
        seed=seed,
        bg=bg,
        fg=fg,
        accent=accent,
        danger=danger,
        shape_style=shape_style,
        item_names=item_names,
    )

