import pygame
from Config.config import WORLD

def background_day(screen):
    screen.fill((135, 206, 235))  # Sky blue color
    pygame.draw.circle(screen, (255, 255, 0), (100, 100), 50)  # Sun

def background_night(screen):
    screen.fill((0,100,200)) # Dark blue color
    pygame.draw.circle(screen, (255,255,200), (20,20),100) # Moon

def background_image(screen, image_path):
    background_img = pygame.image.load(image_path)
    screen.blit(background_img, (0, 0))

def add_ground_layer(screen):
    ground_color = (50, 205, 50)  # A shade of green
    pygame.draw.rect(screen, ground_color, pygame.Rect(0, screen.get_height() - WORLD.ground_height, screen.get_width(), WORLD.ground_height))

def create_full_background(screen, is_day=True, image_path=None):
    if image_path:
        background_image(screen, image_path)
    
    if image_path == None and is_day:
        background_day(screen)

    if image_path == None and not is_day:
        background_night(screen)

    add_ground_layer(screen)