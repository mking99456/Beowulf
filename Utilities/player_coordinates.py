import pygame
from Config.config import PLAYER, SCREEN

def display_player_coordinates(screen,player):
    """Display the player's coordinates on the screen."""
    font = pygame.font.SysFont("Arial", SCREEN.fontsize)
    x, y = player.position
    coord_text = f"Player Coordinates: ({x:.2f}, {y:.2f})"
    text_surface = font.render(coord_text, True, (0, 0, 0))
    screen.blit(text_surface, (10, SCREEN.height-10-SCREEN.fontsize))