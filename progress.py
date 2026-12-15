"""Checkpoints, laps and lap time: is the car making progress?"""

import math, pygame

from config import CHECKPOINT_SPACING, BLACK, WHITE

def make_checkpoints(path):
    """Pick points along the drawn path, about CHECKPOINT_SPACING pixels apart."""
    if not path:
        return []

    checkpoints = [path[0]]
    for point in path[1:]:
        if math.dist(point, checkpoints[-1]) >= CHECKPOINT_SPACING:
            checkpoints.append(point)

    # If the last checkpoint ended up right next to the first one, drop it,
    # so the car doesn't pass two checkpoints almost at the same place.
    if len(checkpoints) > 2 and math.dist(checkpoints[-1], checkpoints[0]) < CHECKPOINT_SPACING / 2:
        checkpoints.pop()

    return checkpoints

def draw_checkpoints(screen, checkpoints, next_index=None):
    """Draw every checkpoint as a small dot, and the next one bigger."""
    for i, point in enumerate(checkpoints):
        if i == next_index:
            pygame.draw.circle(screen, WHITE, point, 7)
            pygame.draw.circle(screen, BLACK, point, 7, 2)
        else:
            pygame.draw.circle(screen, BLACK, point, 3)
