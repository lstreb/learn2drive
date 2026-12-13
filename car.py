"""Car movement, steering and collision."""

import math
import pygame

from config import CAR_LENGTH, CAR_WIDTH, BLACK, WHITE, START_SPEED, TURN_SPEED

class Car:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.angle = 0
        self.speed = 0

        # The car picture, facing right (0°)
        self.image = pygame.Surface((CAR_LENGTH, CAR_WIDTH), pygame.SRCALPHA)
        pygame.draw.rect(self.image, BLACK, (0, 0, CAR_LENGTH, CAR_WIDTH), border_radius=3)
        pygame.draw.rect(self.image, WHITE, (CAR_LENGTH - 10, 2, 6, CAR_WIDTH - 4), border_radius=1)

    def reset(self, x, y, angle):
        """Put the car at (x, y), facing angle, at the starting speed."""
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = START_SPEED

    def draw(self, screen):
        """Draw the car rotated to its angle, centred on (x, y)."""
        rotated = pygame.transform.rotate(self.image, -self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))
        screen.blit(rotated, rect)
    
    def update(self):
        """Move the car one step forward in the direction it faces."""
        angle = math.radians(self.angle)
        self.x += self.speed * math.cos(angle)
        self.y += self.speed * math.sin(angle)

    def change_direction(self, direction):
        """Turn the car. direction: -1 = left, 0 = straight, +1 = right."""
        self.angle = (self.angle + direction * TURN_SPEED) % 360