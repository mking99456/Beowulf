# Utilities/camera.py

import pygame


class Camera:
    def __init__(self, screen_size):
        self.viewport_size = pygame.Vector2(
            screen_size
        )
        self.offset = pygame.Vector2(0, 0)

    def follow(self, target, world_size):
        """
        Center the camera horizontally on target and clamp it
        to the level's world bounds.
        """
        world_size = pygame.Vector2(world_size)

        desired_x = (
            target.rect.centerx
            - self.viewport_size.x / 2
        )

        max_x = max(
            0.0,
            world_size.x - self.viewport_size.x,
        )

        self.offset.x = max(
            0.0,
            min(desired_x, max_x),
        )

        # Horizontal-only camera for now.
        self.offset.y = 0.0

    def snap_to(self, target, world_size):
        self.follow(target, world_size)

    def apply_rect(self, rect):
        return rect.move(
            -round(self.offset.x),
            -round(self.offset.y),
        )

    def world_to_screen(self, position):
        return (
            pygame.Vector2(position)
            - self.offset
        )