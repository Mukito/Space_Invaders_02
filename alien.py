from pathlib import Path
import random
import pygame

ROOT = Path(__file__).resolve().parent

class Aliens(pygame.sprite.Sprite):
    def __init__(self, x, y, kind="scout", wave=1):
        super().__init__()
        self.kind = kind
        self.hp = 2 if kind == "armored" else 1
        self.points = {"scout": 10, "flanker": 20, "armored": 35}[kind]
        if kind == "armored":
            path = ROOT / "imagens/aliens/nivel_2" / f"alien{random.randint(1, 5)}.png"
        else:
            path = ROOT / "imagens/aliens/nivel_1" / f"harlien{random.randint(1, 4)}.png"
        try:
            image = pygame.image.load(str(path)).convert_alpha()
        except (pygame.error, OSError):
            image = pygame.Surface((36, 30), pygame.SRCALPHA)
            pygame.draw.ellipse(image, (90, 255, 110), image.get_rect())
        self.image = pygame.transform.smoothscale(image, (40, 32))
        if kind == "flanker":
            self.image = self.image.copy()
            self.image.fill((100, 180, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
        if self.hp > 1:
            self.image = self.image.copy()
            pygame.draw.rect(self.image, (255, 190, 70), self.image.get_rect(), 2)
        self.rect = self.image.get_rect(center=(x, y))
        self.phase = random.random() * 6.28
        self.base_y = float(y)

    def update_flank(self, dt, elapsed):
        if self.kind == "flanker":
            self.rect.y = round(self.base_y + math_sin(elapsed * 3 + self.phase) * 14)

    def damage(self):
        self.hp -= 1
        if self.hp == 1:
            self.image = self.image.copy()
            self.image.fill((255, 120, 70, 255), special_flags=pygame.BLEND_RGBA_MULT)
        return self.hp <= 0

def math_sin(value):
    import math
    return math.sin(value)
