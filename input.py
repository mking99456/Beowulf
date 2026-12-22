# input.py
import pygame
from dataclasses import dataclass

@dataclass
class PlayerIntent:
    move_dir: pygame.Vector2   # normalized (x,y) direction
    jump_pressed: bool         # True only on KEYDOWN this frame
    pause_requested: bool
    bark_pressed: bool = False

def gather_input(events) -> PlayerIntent:
    jump_pressed = False
    pause_requested = False
    bark_pressed = False

    for event in events:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pause_requested = True
            elif event.key == pygame.K_RSHIFT or event.key == pygame.K_LSHIFT or event.key == pygame.K_SPACE:
                jump_pressed = True
            elif (event.key == pygame.K_b or event.key == pygame.K_e):
                bark_pressed = True

    keys = pygame.key.get_pressed()
    move = pygame.Vector2(
        (1 if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) else 0) - (1 if (keys[pygame.K_a] or keys[pygame.K_LEFT]) else 0),
        (1 if (keys[pygame.K_s] or keys[pygame.K_DOWN]) else 0) - (1 if (keys[pygame.K_w] or keys[pygame.K_UP]) else 0),
    )

    if move.length_squared() > 0:
        move = move.normalize()

    return PlayerIntent(move_dir=move, 
                        jump_pressed=jump_pressed, 
                        pause_requested=pause_requested, 
                        bark_pressed=bark_pressed)
