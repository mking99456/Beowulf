# Utilities/player_factory.py

import pygame

from Entities.Avatar import Avatar, Geometry
import Config.config


def create_player() -> Avatar:
    dog_geometry = Geometry(
        shape_type="circle",
        width=Config.config.PLAYER.width,
        height=Config.config.PLAYER.height,
        color="red",
    )

    return Avatar(
        name="Dog",
        position=pygame.Vector2(100, 500),
        velocity=pygame.Vector2(0, 0),
        geometry=dog_geometry,
        kind="player",
    )