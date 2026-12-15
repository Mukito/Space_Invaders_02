from pathlib import Path
import pygame

ROOT = Path(__file__).resolve().parent

class Nave(pygame.sprite.Sprite):
    def __init__(self, imagem_path, largura, altura):
        super().__init__()
        try:
            image = pygame.image.load(str(ROOT / imagem_path)).convert_alpha()
        except (pygame.error, OSError):
            image = pygame.Surface((70, 46), pygame.SRCALPHA)
            pygame.draw.polygon(image, (90, 220, 255), [(35, 0), (68, 44), (35, 34), (2, 44)])
        self.image = pygame.transform.smoothscale(image, (70, 46))
        self.rect = self.image.get_rect(midbottom=(largura // 2, altura - 18))
        self.x = float(self.rect.x)
        self.speed = 390.0
        self.vida = 3

    def mover(self, keys, dt, width):
        direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        self.x += direction * self.speed * dt
        self.x = max(0, min(width - self.rect.width, self.x))
        self.rect.x = round(self.x)

    def desenhar(self, tela):
        tela.blit(self.image, self.rect)
