from pathlib import Path
import json
import random
import pygame

from alien import Aliens
from alien_bullets import Alien_Bullets
from audio import AudioManager
from laser import Laser
from nave import Nave
from story import INTRO, transmission

ROOT = Path(__file__).resolve().parent
HIGH_SCORE_FILE = ROOT / "high_score.json"

class Barrier(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.hp = 3
        self.image = pygame.Surface((10, 10), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self._paint()
    def _paint(self):
        shade = (50 + self.hp * 35, 190, 110, 230)
        self.image.fill(shade)
    def damage(self):
        self.hp -= 1
        if self.hp <= 0:
            self.kill()
        else:
            self._paint()

class Pickup(pygame.sprite.Sprite):
    COLORS = {"rapid": (255, 220, 70), "twin": (80, 220, 255), "aegis": (100, 140, 255), "emp": (255, 100, 220), "overdrive": (100, 255, 120)}
    def __init__(self, x, y, kind):
        super().__init__()
        self.kind = kind
        self.image = pygame.Surface((22, 22), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.COLORS[kind], (11, 11), 10)
        pygame.draw.circle(self.image, (255, 255, 255), (11, 11), 10, 2)
        self.rect = self.image.get_rect(center=(x, y))
        self.y = float(self.rect.y)
    def update(self, dt, height=800):
        self.y += 125 * dt
        self.rect.y = round(self.y)
        if self.rect.top > height:
            self.kill()

class Mothership(pygame.sprite.Sprite):
    def __init__(self, width):
        super().__init__()
        self.image = pygame.Surface((58, 25), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (255, 90, 180), (2, 3, 54, 19))
        pygame.draw.ellipse(self.image, (255, 220, 255), (20, 0, 18, 12))
        self.rect = self.image.get_rect(midleft=(-60, 75))
        self.x = float(self.rect.x)
        self.speed = 155.0
        self.width = width
    def update(self, dt):
        self.x += self.speed * dt
        self.rect.x = round(self.x)
        if self.rect.left > self.width:
            self.kill()

class TelaPrincipal:
    WIDTH, HEIGHT = 600, 800
    def __init__(self):
        pygame.init()
        self.tela = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Operação Sentinela: O Eco do Vazio")
        try:
            icon = pygame.image.load(str(ROOT / "imagens/icon/spaceship.png"))
            pygame.display.set_icon(icon)
        except (pygame.error, OSError):
            pass
        self.clock = pygame.time.Clock()
        self.audio = AudioManager()
        self.font = pygame.font.Font(None, 28)
        self.title_font = pygame.font.Font(None, 52)
        try:
            bg = pygame.image.load(str(ROOT / "imagens/cenario/bg.png")).convert()
            self.fundo = pygame.transform.scale(bg, (self.WIDTH, self.HEIGHT))
        except (pygame.error, OSError):
            self.fundo = pygame.Surface((self.WIDTH, self.HEIGHT))
            self.fundo.fill((5, 9, 28))
        try:
            self.life_image = pygame.transform.smoothscale(pygame.image.load(str(ROOT / "imagens/nave/nave2.png")).convert_alpha(), (30, 22))
        except (pygame.error, OSError):
            self.life_image = pygame.Surface((30, 22), pygame.SRCALPHA)
            pygame.draw.polygon(self.life_image, (90, 220, 255), [(15, 0), (29, 21), (15, 17), (1, 21)])
        self.high_score = self._read_high_score()
        self.state = "intro"
        self.wave = 1
        self.score = 0
        self.elapsed = 0
        self.muted = False
        self._reset_round()

    def _read_high_score(self):
        try:
            return int(json.loads(HIGH_SCORE_FILE.read_text(encoding="utf-8")).get("high_score", 0))
        except (OSError, ValueError, TypeError):
            return 0

    def _save_high_score(self):
        self.high_score = max(self.high_score, self.score)
        try:
            HIGH_SCORE_FILE.write_text(json.dumps({"high_score": self.high_score}), encoding="utf-8")
        except OSError:
            pass

    def _reset_round(self, reset_player=True):
        if reset_player or not hasattr(self, "nave"):
            self.nave = Nave("imagens/nave/nave2.png", self.WIDTH, self.HEIGHT)
        self.lasers = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.barriers = pygame.sprite.Group()
        self.pickups = pygame.sprite.Group()
        self.motherships = pygame.sprite.Group()
        self.particles = []
        self.last_shot = -1.0
        self.enemy_shot_timer = 0.7
        self.mothership_timer = 9.0
        self.march_timer = 0.0
        self.alien_direction = 1
        self.alien_speed = 32 + min(115, self.wave * 8)
        self.active_power = None
        self.power_timer = 0.0
        self.invulnerable = 0.0
        self.round_elapsed = 0.0
        self._create_aliens()
        self._create_barriers()

    def _create_aliens(self):
        for row in range(5):
            for col in range(7):
                kind = "armored" if row == 0 and self.wave >= 2 else ("flanker" if row == 1 and self.wave >= 2 else "scout")
                self.aliens.add(Aliens(92 + col * 69, 95 + row * 51, kind, self.wave))

    def _create_barriers(self):
        for center in (105, 235, 365, 495):
            for row in range(5):
                for col in range(9):
                    if row >= 2 and 2 <= col <= 6:
                        continue
                    self.barriers.add(Barrier(center - 45 + col * 10, 604 + row * 10))

    def _fire(self):
        interval = 0.34 if self.active_power == "rapid" else 0.48
        if self.round_elapsed - self.last_shot < interval:
            return
        if len(self.lasers) >= 7:
            return
        if self.active_power == "twin":
            self.lasers.add(Laser((self.nave.rect.centerx - 13, self.nave.rect.top), screen_height=self.HEIGHT))
            self.lasers.add(Laser((self.nave.rect.centerx + 13, self.nave.rect.top), screen_height=self.HEIGHT))
        else:
            self.lasers.add(Laser((self.nave.rect.centerx, self.nave.rect.top), screen_height=self.HEIGHT))
        self.last_shot = self.round_elapsed
        self.audio.play("shot")

    def _update_aliens(self, dt):
        if not self.aliens:
            return
        self.alien_speed = (32 + min(145, self.wave * 8)) * (1 + (1 - len(self.aliens) / 35) * 2.2)
        dx = self.alien_direction * self.alien_speed * dt
        if any(a.rect.right + dx >= self.WIDTH - 8 for a in self.aliens) or any(a.rect.left + dx <= 8 for a in self.aliens):
            self.alien_direction *= -1
            for alien in self.aliens:
                alien.rect.y += 18
                alien.base_y += 18
        else:
            for alien in self.aliens:
                alien.rect.x += round(dx)
        for alien in self.aliens:
            alien.update_flank(dt, self.round_elapsed)
            if alien.rect.bottom >= self.nave.rect.top - 5:
                self._end_game(False)
                return

    def _collisions(self):
        for laser in list(self.lasers):
            hit = pygame.sprite.spritecollideany(laser, self.aliens)
            if hit:
                laser.kill()
                if hit.damage():
                    x, y, points = hit.rect.centerx, hit.rect.centery, hit.points
                    hit.kill()
                    self.score += points
                    self._burst(x, y, (255, 150, 90))
                    self.audio.play("alien")
                    if random.random() < (0.18 if hit.kind == "armored" else 0.07):
                        self.pickups.add(Pickup(x, y, random.choice(tuple(Pickup.COLORS))))
                else:
                    self.audio.play("hit")
            else:
                barrier = pygame.sprite.spritecollideany(laser, self.barriers)
                if barrier:
                    laser.kill()
                    barrier.damage()
        for bullet in list(self.enemy_bullets):
            barrier = pygame.sprite.spritecollideany(bullet, self.barriers)
            if barrier:
                bullet.kill()
                barrier.damage()
        hits = pygame.sprite.spritecollide(self.nave, self.enemy_bullets, True)
        if hits and self.active_power != "aegis" and self.invulnerable <= 0:
            self.nave.vida -= 1
            self.invulnerable = 1.25
            self.audio.play("player")
            self._burst(self.nave.rect.centerx, self.nave.rect.centery, (255, 90, 100))
            if self.nave.vida <= 0:
                self._end_game(False)
        for pickup in pygame.sprite.spritecollide(self.nave, self.pickups, True):
            self._activate_power(pickup.kind)
        for laser in list(self.lasers):
            ufo = pygame.sprite.spritecollideany(laser, self.motherships)
            if ufo:
                laser.kill()
                ufo.kill()
                self.score += 150
                self.audio.play("alien")
                self._burst(ufo.rect.centerx, ufo.rect.centery, (255, 100, 220))
                if random.random() < 0.65:
                    self.pickups.add(Pickup(ufo.rect.centerx, ufo.rect.centery, random.choice(tuple(Pickup.COLORS))))

    def _activate_power(self, kind):
        self.active_power = kind
        self.power_timer = 8.0
        self.audio.play("power")
        if kind == "emp":
            for bullet in self.enemy_bullets:
                if abs(bullet.rect.centerx - self.nave.rect.centerx) < 210:
                    bullet.kill()

    def _burst(self, x, y, color):
        for _ in range(10):
            self.particles.append([float(x), float(y), random.uniform(-95, 95), random.uniform(-95, 95), 0.45, color])

    def _end_game(self, victory):
        if self.state not in ("playing", "story"):
            return
        self.state = "victory" if victory else "gameover"
        self._save_high_score()

    def _update(self, dt, keys):
        if self.state != "playing":
            return
        self.elapsed += dt
        self.round_elapsed += dt
        self.invulnerable = max(0, self.invulnerable - dt)
        if self.power_timer > 0:
            self.power_timer -= dt
            if self.power_timer <= 0:
                self.active_power = None
        speed = 540 if self.active_power == "overdrive" else None
        if speed:
            original = self.nave.speed
            self.nave.speed = speed
            self.nave.mover(keys, dt, self.WIDTH)
            self.nave.speed = original
        else:
            self.nave.mover(keys, dt, self.WIDTH)
        if keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]:
            self._fire()
        self.lasers.update(dt)
        self.enemy_bullets.update(dt, self.HEIGHT)
        self.pickups.update(dt, self.HEIGHT)
        self.motherships.update(dt)
        self._update_aliens(dt)
        self.march_timer -= dt
        if self.aliens and self.march_timer <= 0:
            self.audio.play("march")
            self.march_timer = max(0.13, 0.52 - self.alien_speed / 650)
        self.enemy_shot_timer -= dt
        if self.aliens and self.enemy_shot_timer <= 0:
            shooter = random.choice(self.aliens.sprites())
            self.enemy_bullets.add(Alien_Bullets(shooter.rect.centerx, shooter.rect.bottom, 230 + self.wave * 12))
            self.enemy_shot_timer = max(0.34, 1.05 - self.wave * 0.055) * random.uniform(0.7, 1.25)
        self.mothership_timer -= dt
        if self.mothership_timer <= 0 and not self.motherships:
            self.motherships.add(Mothership(self.WIDTH))
            self.audio.play("ufo")
            self.mothership_timer = random.uniform(17, 25)
        self._collisions()
        for p in self.particles[:]:
            p[0] += p[2] * dt; p[1] += p[3] * dt; p[4] -= dt
            if p[4] <= 0:
                self.particles.remove(p)
        if self.state == "playing" and not self.aliens:
            self.score += 100 * self.wave
            if self.wave >= 5:
                self._end_game(True)
                return
            self.wave += 1
            self.state = "story"
            self.audio.play("wave")

    def _text(self, text, y, font=None, color=(235, 242, 255), center=True):
        surf = (font or self.font).render(text, True, color)
        rect = surf.get_rect(center=(self.WIDTH // 2, y)) if center else surf.get_rect(topleft=(18, y))
        self.tela.blit(surf, rect)

    def _draw(self):
        self.tela.blit(self.fundo, (0, 0))
        if self.state in ("playing", "paused", "story", "gameover", "victory"):
            if self.active_power == "aegis":
                pygame.draw.ellipse(self.tela, (85, 190, 255), self.nave.rect.inflate(24, 18), 2)
            self.nave.desenhar(self.tela)
            self.lasers.draw(self.tela); self.enemy_bullets.draw(self.tela); self.aliens.draw(self.tela)
            self.barriers.draw(self.tela); self.pickups.draw(self.tela); self.motherships.draw(self.tela)
            for x, y, _, _, life, color in self.particles:
                pygame.draw.circle(self.tela, color, (int(x), int(y)), max(1, int(4 * life / 0.45)))
            self._text(f"SCORE {self.score:06d}", 18, center=False)
            self._text(f"RECORDE {self.high_score:06d}", 46, center=False)
            # Put wave label on the right without crowding the score.
            label = self.font.render(f"ONDA {self.wave}", True, (235, 242, 255))
            self.tela.blit(label, (self.WIDTH - label.get_width() - 18, 18))
            for i in range(self.nave.vida):
                self.tela.blit(self.life_image, (self.WIDTH - 38 - i * 36, 51))
            if self.active_power:
                self._text(f"{self.active_power.upper()}  {max(0, self.power_timer):.1f}s", 80, color=(120, 235, 255))
                pygame.draw.rect(self.tela, (40, 60, 90), (210, 94, 180, 7))
                pygame.draw.rect(self.tela, (100, 225, 255), (210, 94, int(180 * self.power_timer / 8), 7))
        if self.state == "intro":
            self._text("OPERAÇÃO SENTINELA", 210, self.title_font, (100, 220, 255))
            self._text("O ECO DO VAZIO", 255, self.title_font)
            for i, line in enumerate(INTRO): self._text(line, 350 + i * 34, self.font)
            self._text("ENTER / ESPAÇO  •  INICIAR", 590, self.font, (255, 220, 100))
            self._text("A/D ou ←/→ mover   •   Espaço atirar   •   P pausar   •   M áudio", 660, pygame.font.Font(None, 22))
        elif self.state == "story":
            lines = transmission(self.wave)
            self._text("TRANSMISSÃO RECEBIDA", 300, self.title_font, (100, 220, 255))
            for i, line in enumerate(lines): self._text(line, 375 + i * 42, self.font)
            self._text("ENTER / ESPAÇO PARA INTERCEPTAR", 500, self.font, (255, 220, 100))
        elif self.state == "paused":
            self._overlay("PAUSADO", "P / ESC para continuar")
        elif self.state == "gameover":
            self._overlay("SINAL PERDIDO", f"Pontuação {self.score}  •  R para tentar novamente")
        elif self.state == "victory":
            self._overlay("SETOR PROTEGIDO", f"Pontuação {self.score}  •  R para jogar novamente")
        if self.muted:
            self._text("ÁUDIO MUDO", self.HEIGHT - 28, self.font, (200, 200, 210))

    def _overlay(self, title, subtitle):
        shade = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        shade.fill((3, 5, 18, 190)); self.tela.blit(shade, (0, 0))
        self._text(title, 350, self.title_font, (255, 115, 125))
        self._text(subtitle, 420, self.font)

    def _new_game(self):
        self.score = 0; self.wave = 1; self._reset_round(); self.state = "playing"

    def run(self):
        running = True
        while running:
            dt = min(self.clock.tick(60) / 1000.0, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m:
                        self.muted = self.audio.toggle_mute()
                    if self.state == "intro" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self._new_game()
                    elif self.state == "story" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self._reset_round(reset_player=False); self.state = "playing"
                    elif self.state == "playing" and event.key in (pygame.K_p, pygame.K_ESCAPE):
                        self.state = "paused"
                    elif self.state == "paused" and event.key in (pygame.K_p, pygame.K_ESCAPE):
                        self.state = "playing"
                    elif self.state in ("gameover", "victory") and event.key == pygame.K_r:
                        self._new_game()
            if self.state == "playing":
                self._update(dt, pygame.key.get_pressed())
            self._draw()
            pygame.display.flip()
        pygame.quit()
