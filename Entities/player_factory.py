# Utilities/player_factory.py

import pygame

from Entities.Avatar import Geometry
from Entities.Dog import Dog
from Config.dog_animations import load_dog_animations

import Config.config


def create_player() -> Dog:
    dog_geometry = Geometry(
        shape_type="circle",
        width=Config.config.PLAYER.width,
        height=Config.config.PLAYER.height,
        color="red",
    )

    
    return Dog(
        name="Beowulf",
        position=pygame.Vector2(100, 500),
        velocity=pygame.Vector2(0, 0),
        geometry=dog_geometry,
        animations=load_dog_animations(),
        #kind = "player"
    )