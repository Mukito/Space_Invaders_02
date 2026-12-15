"""Procedural, optional audio for the game. No external audio files required."""
from __future__ import annotations

import io
import math
import struct
import wave
from pathlib import Path


class AudioManager:
    def __init__(self):
        self.available = False
        self.muted = False
        self.volume = 0.35
        self.sounds = {}
        self.music = None
        try:
            import pygame
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.pygame = pygame
            self.available = True
            specs = {
                "shot": (880, 150, "square"), "alien": (180, 110, "noise"),
                "player": (90, 420, "noise"), "ufo": (520, 350, "sweep"),
                "wave": (440, 500, "sweep"), "power": (660, 240, "square"),
                "march": (110, 90, "square"), "hit": (260, 75, "noise"),
            }
            files = {"shot": "Audio_Laser.wav", "alien": "Audio_Explosion.wav", "player": "img_explosion.wav"}
            for name, spec in specs.items():
                path = Path(__file__).resolve().parent / "Audio" / files.get(name, "")
                try:
                    self.sounds[name] = pygame.mixer.Sound(str(path)) if name in files and path.is_file() else pygame.mixer.Sound(buffer=self._wav(*spec))
                except Exception:
                    self.sounds[name] = pygame.mixer.Sound(buffer=self._wav(*spec))
            self.sounds["music"] = pygame.mixer.Sound(buffer=self._wav(70, 1200, "pulse"))
            self.music = self.sounds["music"].play(loops=-1)
            if self.music:
                self.music.set_volume(self.volume * 0.28)
        except Exception:
            # Headless systems and machines without an audio device remain playable.
            self.available = False

    @staticmethod
    def _wav(frequency, duration_ms, shape):
        rate = 22050
        count = int(rate * duration_ms / 1000)
        samples = bytearray()
        phase = 0.0
        for i in range(count):
            t = i / rate
            if shape == "sweep":
                freq = frequency * (0.65 + 1.2 * i / max(1, count))
                phase += 2 * math.pi * freq / rate
                value = math.sin(phase)
            elif shape == "noise":
                value = math.sin(2 * math.pi * frequency * t) * (1 - i / count) * 0.75
                value += (0.12 if (i * 17) % 31 < 15 else -0.12) * (1 - i / count)
            elif shape == "pulse":
                value = math.sin(2 * math.pi * frequency * t) * (0.2 + 0.8 * (math.sin(2 * math.pi * 2 * t) > 0))
            else:
                value = 0.7 if math.sin(2 * math.pi * frequency * t) >= 0 else -0.7
                value *= max(0, 1 - i / count)
            envelope = min(1, i / max(1, int(rate * 0.008))) * min(1, (count - i) / max(1, int(rate * 0.04)))
            samples.extend(struct.pack("<h", int(max(-1, min(1, value * envelope)) * 10000)))
        stream = io.BytesIO()
        with wave.open(stream, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(rate)
            wav.writeframes(samples)
        return stream.getvalue()

    def play(self, name):
        if not self.available or self.muted:
            return
        try:
            sound = self.sounds.get(name)
            if sound:
                sound.set_volume(self.volume * (0.25 if name == "music" else 1))
                sound.play()
        except Exception:
            pass

    def toggle_mute(self):
        self.muted = not self.muted
        if self.available:
            try:
                self.pygame.mixer.pause() if self.muted else self.pygame.mixer.unpause()
            except Exception:
                pass
        return self.muted

    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, volume))
        if self.available:
            for sound in self.sounds.values():
                sound.set_volume(self.volume)
