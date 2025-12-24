from __future__ import annotations

import math
import os
import random
from array import array
from dataclasses import dataclass

import pygame

SAMPLE_RATE = 44100


def _env(t: float, attack: float, release: float, duration: float) -> float:
    if duration <= 0:
        return 0.0
    if t < 0:
        return 0.0
    if t < attack:
        return t / max(attack, 1e-6)
    if t > duration - release:
        return max(0.0, (duration - t) / max(release, 1e-6))
    return 1.0


def _sine(phase: float) -> float:
    return math.sin(phase)


def _tri(phase: float) -> float:
    x = (phase / (2.0 * math.pi)) % 1.0
    return 4.0 * abs(x - 0.5) - 1.0


def _noise(rng: random.Random) -> float:
    return rng.uniform(-1.0, 1.0)


def synth_beep(
    *,
    f0: float,
    f1: float | None = None,
    duration: float = 0.10,
    volume: float = 0.35,
    wave: str = "sine",
    attack: float = 0.004,
    release: float = 0.050,
    seed: int = 0,
) -> bytes:
    n = max(1, int(SAMPLE_RATE * duration))
    out = array("h")
    phase = 0.0
    rng = random.Random(seed)
    for i in range(n):
        t = i / SAMPLE_RATE
        f = f0 if f1 is None else (f0 + (f1 - f0) * (t / max(duration, 1e-6)))
        phase += 2.0 * math.pi * f / SAMPLE_RATE
        if wave == "tri":
            s = _tri(phase)
        elif wave == "noise":
            s = _noise(rng)
        else:
            s = _sine(phase)
        amp = _env(t, attack, release, duration)
        v = int(max(-1.0, min(1.0, s * amp * volume)) * 32767)
        out.append(v)
    return out.tobytes()


def _safe_load_sound(path: str) -> pygame.mixer.Sound | None:
    try:
        if os.path.exists(path):
            return pygame.mixer.Sound(path)
    except Exception:
        return None
    return None


@dataclass
class AudioManager:
    enabled: bool
    master_volume: float = 0.7
    sfx_volume: float = 0.9

    def __post_init__(self) -> None:
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._last_play_s: dict[str, float] = {}
        self._cooldown_s: dict[str, float] = {}
        self._loop_channels: dict[str, pygame.mixer.Channel] = {}
        self.debug: str = "disabled"

    @classmethod
    def create(cls) -> AudioManager:
        try:
            pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
            mgr = cls(enabled=True)
            mgr.debug = f"mixer ok ({pygame.mixer.get_init()})"
            mgr._load_defaults()
            return mgr
        except Exception as e:
            mgr = cls(enabled=False)
            mgr.debug = f"mixer disabled: {type(e).__name__}"
            return mgr

    def _add(self, name: str, sound: pygame.mixer.Sound, cooldown_s: float = 0.0) -> None:
        self._sounds[name] = sound
        self._cooldown_s[name] = cooldown_s

    def _load_defaults(self) -> None:
        base_dir = os.path.join(os.path.dirname(__file__), "..", "assets", "sfx")
        base_dir = os.path.normpath(base_dir)

        def load_or_synth(name: str, filename: str, synth: bytes, cooldown_s: float = 0.0) -> None:
            sound = _safe_load_sound(os.path.join(base_dir, filename))
            if sound is None:
                sound = pygame.mixer.Sound(buffer=synth)
            self._add(name, sound, cooldown_s=cooldown_s)

        load_or_synth(
            "ui_confirm",
            "ui_confirm.wav",
            synth_beep(f0=880, f1=1320, duration=0.07, volume=0.22, wave="tri", seed=1),
            cooldown_s=0.06,
        )
        load_or_synth(
            "jump",
            "jump.wav",
            synth_beep(f0=420, f1=760, duration=0.10, volume=0.30, wave="tri", seed=2),
            cooldown_s=0.06,
        )
        load_or_synth(
            "land",
            "land.wav",
            synth_beep(f0=220, f1=160, duration=0.06, volume=0.28, wave="noise", seed=3),
            cooldown_s=0.05,
        )
        load_or_synth(
            "pickup",
            "pickup.wav",
            synth_beep(f0=980, f1=1560, duration=0.10, volume=0.23, wave="sine", seed=4),
            cooldown_s=0.05,
        )
        load_or_synth(
            "stomp",
            "stomp.wav",
            synth_beep(f0=180, f1=90, duration=0.12, volume=0.45, wave="noise", seed=5),
            cooldown_s=0.06,
        )
        load_or_synth(
            "hit",
            "hit.wav",
            synth_beep(f0=140, f1=70, duration=0.14, volume=0.45, wave="noise", seed=6),
            cooldown_s=0.12,
        )
        load_or_synth(
            "game_over",
            "game_over.wav",
            synth_beep(f0=320, f1=120, duration=0.35, volume=0.28, wave="tri", seed=7),
            cooldown_s=0.5,
        )
        load_or_synth(
            "water_warn",
            "water_warn.wav",
            synth_beep(f0=740, f1=740, duration=0.06, volume=0.18, wave="sine", seed=8),
            cooldown_s=0.9,
        )
        load_or_synth(
            "charge",
            "charge.wav",
            synth_beep(f0=520, f1=720, duration=0.22, volume=0.12, wave="tri", seed=9),
            cooldown_s=0.0,
        )

    def set_master_volume(self, volume: float) -> None:
        self.master_volume = max(0.0, min(1.0, volume))

    def play(self, name: str, *, volume: float = 1.0) -> None:
        if not self.enabled:
            return
        sound = self._sounds.get(name)
        if sound is None:
            return

        now_s = pygame.time.get_ticks() / 1000.0
        last_s = self._last_play_s.get(name, -1e9)
        cooldown_s = self._cooldown_s.get(name, 0.0)
        if now_s - last_s < cooldown_s:
            return

        self._last_play_s[name] = now_s
        sound.set_volume(max(0.0, min(1.0, volume * self.master_volume * self.sfx_volume)))
        try:
            sound.play()
        except Exception:
            return

    def play_loop(self, name: str, *, volume: float = 1.0) -> None:
        if not self.enabled:
            return
        sound = self._sounds.get(name)
        if sound is None:
            return

        ch = self._loop_channels.get(name)
        if ch is not None and ch.get_busy():
            return

        try:
            ch = pygame.mixer.find_channel(True)
            ch.set_volume(max(0.0, min(1.0, volume * self.master_volume * self.sfx_volume)))
            ch.play(sound, loops=-1)
            self._loop_channels[name] = ch
        except Exception:
            return

    def stop_loop(self, name: str) -> None:
        ch = self._loop_channels.get(name)
        if ch is None:
            return
        try:
            ch.stop()
        except Exception:
            return
