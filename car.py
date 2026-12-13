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
    
    def find_corners(self):
        """Return the 4 corners of the car, rotated to its angle."""
        angle = math.radians(self.angle)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        half_length = CAR_LENGTH / 2
        half_width = CAR_WIDTH / 2

        result = []
        for front in (1, -1):
            for side in (1, -1):  
                cx = self.x + front * half_length * cos_a - side * half_width * sin_a
                cy = self.y + front * half_length * sin_a + side * half_width * cos_a
                result.append((cx, cy))
        return result
    
    def is_crashed(self, track):
        """True if any corner of the car is off the road."""
        for x, y in self.find_corners():
            if not track.is_road(x, y):
                return True
        return False