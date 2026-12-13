"""Car movement, steering and collision."""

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
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = START_SPEED

    def draw(self, screen):
        """Draw the car rotated to its angle, centred on (x, y)."""
        rotated = pygame.transform.rotate(self.image, -self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))
        screen.blit(rotated, rect)