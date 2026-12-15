import pygame

class Alien_Bullets(pygame.sprite.Sprite):
    def __init__(self, x, y, speed=250):
        super().__init__()
        self.image = pygame.Surface((5, 17), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (255, 90, 105), (1, 0, 3, 17), border_radius=2)
        self.rect = self.image.get_rect(midtop=(x, y))
        self.y = float(self.rect.y)
        self.speed = float(speed)

    def update(self, dt, height=800):
        self.y += self.speed * dt
        self.rect.y = round(self.y)
        if self.rect.top > height:
            self.kill()
