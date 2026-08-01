# input.py
import pygame
from dataclasses import dataclass

@dataclass
class PlayerIntent:
    move_dir: pygame.Vector2   # normalized (x,y) direction
    jump_pressed: bool         # True only on KEYDOWN this frame
    quit: bool

def gather_input() -> PlayerIntent:
    jump_pressed = False
    quit_game = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quit_game = True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                quit_game = True
            elif event.key == pygame.K_SPACE:
                jump_pressed = True

    keys = pygame.key.get_pressed()
    move = pygame.Vector2(
        (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0),
        (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0),
    )

    if move.length_squared() > 0:
        move = move.normalize()

    return PlayerIntent(move_dir=move, jump_pressed=jump_pressed, quit=quit_game)
