import pygame

class Laser(pygame.sprite.Sprite):
    def __init__(self, pos, speed=-620, screen_height=800, color=(255, 245, 90), size=(5, 19)):
        super().__init__()
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(self.image, color, (1, 0, size[0]-2, size[1]), border_radius=2)
        self.rect = self.image.get_rect(center=pos)
        self.y = float(self.rect.y)
        self.speed = float(speed)
        self.screen_height = screen_height

    def update(self, dt):
        self.y += self.speed * dt
        self.rect.y = round(self.y)
        if self.rect.bottom < 0 or self.rect.top > self.screen_height:
            self.kill()
