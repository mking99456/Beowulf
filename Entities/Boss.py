"""Final boss encounter: Canada goose eye-lasers and redirected American geese.

The boss deliberately reuses the existing Canada-goose art and enemy mechanics:
American homing geese are projectiles *only after* a successful bark, while
one-way Canada walkers are the same animated patrol enemies without reversal.
"""

from __future__ import annotations

import logging
import math
from functools import lru_cache
from pathlib import Path

import pygame

from Entities.Enemy import GooseSpecies, HomingEnemy, PatrolEnemy
from Utilities.animation import load_horizontal_spritesheet

logger = logging.getLogger(__name__)

BOSS_MAX_HEALTH = 10
BOSS_SIZE = (440, 480)
LASER_SPEED = 720.0  # pixels / second
LASER_TELEGRAPH_TIME = 0.7
LASER_INTERVAL = 2.6
AMERICAN_INTERVAL = 3.2
CANADA_INTERVAL = 5.2

# Spawn American pursuers beyond the giant's right side (behind it,
# because Goosezilla faces left). The goose animation is 120 px wide,
# so the extra margin keeps its visible silhouette clear of the boss.
AMERICAN_SPAWN_BEHIND_BOSS = 80.0


@lru_cache(maxsize=1)
def _giant_goose_art():
    """Use first Canada-goose walking pose, facing LEFT toward Beowulf."""
    path = (Path(__file__).resolve().parents[1] / "Image" / "Sprite"
            / "Patrolling_canadian_goose.png")
    frame = load_horizontal_spritesheet(
        path, frame_width=216, frame_height=235, frame_count=3
    )[0]
    facing_left = pygame.transform.flip(frame, True, False)
    image = pygame.transform.scale(facing_left, BOSS_SIZE)
    return image, pygame.mask.from_surface(image)


class GiantCanadaGoose(pygame.sprite.Sprite):
    """Immobile dangerous boss. Boss damage is NOT applied by Beowulf's bark."""

    def __init__(self, left, ground_y, health=BOSS_MAX_HEALTH):
        super().__init__()
        self.name = "The Giant Canada Goose"
        self.image, self.mask = _giant_goose_art()
        self.rect = self.image.get_rect(bottomleft=(round(left), round(ground_y)))
        self.max_health = health
        self.health = health
        self.is_dangerous = True
        self.flash_remaining = 0.0

        # The original source image's red eye is around (150, 12) in the
        # 216x235 right-facing source; mirror x for the LEFT-facing boss.
        eye_x = round((216 - 150) * self.image.get_width() / 216)
        eye_y = round(12 * self.image.get_height() / 235)
        self.eye_local = pygame.Vector2(eye_x, eye_y)

        # Forgiving torso hurtbox for flying birds, rather than demanding
        # an exact pixel-mask overlap at the large sprite's transparent edges.
        self.hit_rect = pygame.Rect(
            self.rect.left + 96,
            self.rect.top + 190,
            self.rect.width - 130,
            self.rect.height - 215,
        )

    @property
    def defeated(self):
        return self.health <= 0

    @property
    def eye_world(self):
        return pygame.Vector2(self.rect.topleft) + self.eye_local

    def damage(self):
        if self.defeated:
            return False
        self.health -= 1
        self.flash_remaining = 0.25
        logger.info("Boss hit by frightened goose: %d/%d HP",
                    self.health, self.max_health)
        return True

    def update(self, dt, player=None):
        self.flash_remaining = max(0.0, self.flash_remaining - dt)

    def draw_overlay(self, screen, screen_rect):
        # An indicator at the eye also clarifies the laser's origin.
        eye = (round(screen_rect.left + self.eye_local.x),
               round(screen_rect.top + self.eye_local.y))
        pygame.draw.circle(screen, (255, 75, 25), eye, 6)
        if self.flash_remaining > 0:
            pygame.draw.rect(screen, (255, 220, 75), screen_rect, 5)


class LaserBolt(pygame.sprite.Sprite):
    """Eye-fired, aimed straight-line laser; treated as a normal hazard."""

    def __init__(self, origin, target):
        super().__init__()
        self.name = "Goose eye laser"
        self.center = pygame.Vector2(origin)
        direction = pygame.Vector2(target) - self.center
        if direction.length_squared() <= 1e-8:
            direction = pygame.Vector2(-1, 0)
        self.velocity = direction.normalize() * LASER_SPEED
        angle = -math.degrees(math.atan2(self.velocity.y, self.velocity.x))

        source = pygame.Surface((42, 12), pygame.SRCALPHA)
        pygame.draw.rect(source, (205, 30, 30), (0, 0, 42, 12))
        pygame.draw.rect(source, (255, 230, 85), (2, 4, 38, 4))
        self.image = pygame.transform.rotate(source, angle)
        self.rect = self.image.get_rect(center=(round(self.center.x),
                                                round(self.center.y)))
        self.mask = pygame.mask.from_surface(self.image)
        self.lifetime = 4.0

    def update(self, dt):
        self.center += self.velocity * dt
        self.rect.center = (round(self.center.x), round(self.center.y))
        self.lifetime -= dt
        if self.lifetime <= 0.0:
            self.kill()


class MarchingCanadaGoose(PatrolEnemy):
    """Walks RIGHT -> LEFT across the arena once, never reverses direction."""

    def __init__(self, position, speed=210.0):
        x = float(position[0])
        super().__init__(
            name="Incoming Canada Goose",
            position=position,
            patrol_min_x=-1000.0,
            patrol_max_x=x + 1.0,
            direction=-1,
            speed=speed,
            species="canada",
        )

    def update(self, dt, player=None):
        self.set_position((self.position.x - self.speed * dt,
                           self.position.y))
        self.animator.update(dt)
        self._set_animation_frame()
        if self.rect.right < -80:
            self.kill()


class BossEncounter:
    """Wave spawning, aimed laser attacks, redirected-geese hit checks, HUD.

    This class owns boss-specific state but leaves all ordinary enemy motion,
    bark reactions and collision rules inside existing Game/Enemy classes.
    """

    def __init__(self, boss, floor_y, world_width):
        self.boss = boss
        self.floor_y = float(floor_y)
        self.world_width = float(world_width)
        self.elapsed = 0.0
        self.american_remaining = 1.0
        self.canada_remaining = 3.5
        self.laser_remaining = 2.4
        self.windup_remaining = 0.0
        self.aim_point = None
        self.lasers = pygame.sprite.Group()
        self.american_count = 0
        self.canada_count = 0
        self.hits = 0
        self._seen_scared = set()
        self._hud_font = pygame.font.Font(None, 29)
        self._hud_title = None
        self._hud_hp = None

    @property
    def defeated(self):
        return self.boss.defeated

    def _spawn_american(self, level):
        # To score, stand LEFT of a pursuing American and bark while it is
        # between you and the boss. Its existing flee vector then points RIGHT.
        positions_y = (self.floor_y - 190,
                       self.floor_y - 240,
                       self.floor_y - 145)
        y = positions_y[self.american_count % len(positions_y)]
        self.american_count += 1
        goose = HomingEnemy(
            name=f"American Homing Goose {self.american_count}",
            # Spawn behind the left-facing boss; geese will approach
            # Beowulf from the far right, instead of appearing on the
            # arena's aiming platforms. Their collision with the boss
            # matters only after a bark makes them flee back toward it.
            position=(self.boss.rect.right + AMERICAN_SPAWN_BEHIND_BOSS, y),
            species="american",
            speed=195.0,
            detection_radius=float("inf"),  # Chase regardless of distance.
            flee_speed=750.0,
            flee_duration=2.0,
        )
        level.enemies.add(goose)

    def _spawn_canada(self, level):
        self.canada_count += 1
        goose = MarchingCanadaGoose(
            position=(self.boss.rect.left - 95, self.floor_y - 42),
            speed=220.0 + 15.0 * (self.canada_count % 3),
        )
        level.enemies.add(goose)

    def _spawn_laser(self, level):
        bolt = LaserBolt(self.boss.eye_world, self.aim_point)
        self.lasers.add(bolt)
        level.hazards.add(bolt)  # Reuses the existing faint-on-hazard logic.

    def update(self, dt, player, level):
        if self.defeated:
            return
        dt = max(0.0, min(float(dt), 0.10))
        self.elapsed += dt

        self.american_remaining -= dt
        if self.american_remaining <= 0.0:
            # Cap how many pursuers can be chasing simultaneously.
            living = [e for e in level.enemies
                      if type(e) is HomingEnemy and e.species is GooseSpecies.AMERICAN
                      and not e.scared]
            if len(living) < 3:
                self._spawn_american(level)
            self.american_remaining += AMERICAN_INTERVAL

        self.canada_remaining -= dt
        if self.canada_remaining <= 0.0:
            self._spawn_canada(level)
            self.canada_remaining += CANADA_INTERVAL

        if self.windup_remaining > 0.0:
            self.windup_remaining -= dt
            if self.windup_remaining <= 0.0:
                self._spawn_laser(level)
                self.aim_point = None
                self.laser_remaining = LASER_INTERVAL
        else:
            self.laser_remaining -= dt
            if self.laser_remaining <= 0.0:
                # Lock the target NOW. Beowulf has time to dodge the marked shot.
                self.aim_point = (
                    pygame.Vector2(player.position) + player.avatar_extent / 2
                )
                self.windup_remaining = LASER_TELEGRAPH_TIME

        self.lasers.update(dt)
        for laser in list(self.lasers):
            if (laser.center.x < -80 or laser.center.x > self.world_width + 80
                    or laser.center.y < -80 or laser.center.y > self.floor_y + 140):
                laser.kill()

        # Frightened American HOMING geese serve as projectiles. Only a goose
        # actually flying in the direction of the boss can reach its torso.
        for enemy in tuple(level.enemies):
            if not isinstance(enemy, HomingEnemy):
                continue
            if (enemy.species is not GooseSpecies.AMERICAN
                    or not enemy.scared or enemy in self._seen_scared):
                continue
            if enemy.flee_direction.x <= 0.0:
                continue
            if enemy.rect.colliderect(self.boss.hit_rect):
                self._seen_scared.add(enemy)
                enemy.kill()   # One goose can inflict exactly one point.
                if self.boss.damage():
                    self.hits += 1
                    logger.info("Boss hit %d of %d", self.hits,
                                self.boss.max_health)
                if self.defeated:
                    # No lingering projectile can faint Beowulf after winning.
                    for laser in tuple(self.lasers):
                        laser.kill()
                    return

    def draw_warning(self, screen, camera):
        if self.aim_point is None or self.defeated:
            return
        origin = camera.world_to_screen(self.boss.eye_world)
        target = camera.world_to_screen(self.aim_point)
        pygame.draw.line(screen, (255, 205, 65), origin, target, 3)
        pygame.draw.circle(screen, (255, 75, 25),
                           (round(origin.x), round(origin.y)), 9, 3)

    def draw_hud(self, screen):
        """10 discrete health blocks with exact remaining hit count."""
        width = 340
        start_x = screen.get_width() // 2 - width // 2
        y = 13
        panel = pygame.Rect(start_x - 12, y - 4, width + 24, 64)
        pygame.draw.rect(screen, (26, 22, 24), panel)
        pygame.draw.rect(screen, (248, 238, 208), panel, 3)
        if self._hud_hp != self.boss.health:
            self._hud_title = self._hud_font.render(
                f"GIANT CANADA GOOSE   {self.boss.health}/{self.boss.max_health}",
                True, (248, 238, 208),
            )
            self._hud_hp = self.boss.health
        screen.blit(self._hud_title,
                    self._hud_title.get_rect(center=(screen.get_width()//2, y+14)))
        for index in range(self.boss.max_health):
            cell = pygame.Rect(start_x + index * (width // self.boss.max_health),
                               y + 36, 28, 15)
            pygame.draw.rect(screen,
                             (237, 81, 62) if index < self.boss.health else (65, 55, 58),
                             cell)
