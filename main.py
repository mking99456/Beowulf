# main.py
import pygame
from Config.config import SCREEN
import Entities.Avatar as Avatar
from game import Game
import os

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN.width, SCREEN.height))
    clock = pygame.time.Clock()

    player_initial_pos = pygame.Vector2(screen.get_width() / 2, screen.get_height() / 2)
    #player_sprite = pygame.image.load(os.path.join('Image/Sprite', 'Hummingbird_small.png'))
    #player = Avatar.Avatar("Matt", player_initial_pos, velocity=pygame.Vector2(0, 0), geometry=Avatar.Geometry(width = 120, height = 92, image=player_sprite))

    #player_sprite = pygame.image.load(os.path.join('Image/Sprite', 'Hummingbird_small.png'))
    player = Avatar.Avatar("Matt", player_initial_pos, velocity=pygame.Vector2(0, 0))

    #Also make background image path dynamic
    #Maybe add sprite and backgrounds to config

    game = Game(
        screen=screen,
        clock=clock,
        player=player,
        starting_level_id = "Level1",
    )

    game.run()
    pygame.quit()

if __name__ == "__main__":
    main()