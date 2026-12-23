"""Checkpoints, laps and lap time: is the car making progress?"""

import math, pygame

from config import CHECKPOINT_SPACING, BLACK, WHITE, ROAD_WIDTH, FPS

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

class LapTracker:
    """Keeps track of which checkpoint comes next, laps and lap time."""

    def __init__(self, checkpoints):
        self.original = list(checkpoints)
        self.checkpoints = list(checkpoints)
        self.next_index = 0
        self.passed = 0
        self.laps = 0
        self.frames = 0
        self.last_lap = None
        self.best_lap = None

    def reset(self, start_pos, start_angle):
        """Start counting from the checkpoint the car will reach first."""
        self.passed = 0
        self.laps = 0
        self.frames = 0

        if len(self.original) < 2:
            self.checkpoints = list(self.original)
            self.next_index = 0
            return

        radians = math.radians(start_angle)
        car_dx = math.cos(radians)
        car_dy = math.sin(radians)

        nearest = min(range(len(self.original)),
                      key=lambda i: math.dist(self.original[i], start_pos))

        here = self.original[nearest]
        ahead = self.original[(nearest + 1) % len(self.original)]
        track_dx = ahead[0] - here[0]
        track_dy = ahead[1] - here[1]

        same_direction = car_dx * track_dx + car_dy * track_dy >= 0
        if same_direction:
            self.checkpoints = list(self.original)
        else:
            self.checkpoints = list(reversed(self.original))
            nearest = len(self.original) - 1 - nearest

        cp = self.checkpoints[nearest]
        in_front = (cp[0] - start_pos[0]) * car_dx + (cp[1] - start_pos[1]) * car_dy > 0
        if in_front:
            self.next_index = nearest
        else:
            self.next_index = (nearest + 1) % len(self.checkpoints)

    def update(self, car):
        """Call once per frame. Returns "checkpoint", "lap", "backwards" or None."""
        if not self.checkpoints:
            return None

        self.frames += 1

        # Did the car go back to a checkpoint it already left behind?
        # We look 3 back: the car counts a checkpoint about 35 px before it,
        # so the one 2 back is still close behind the car at that moment.
        if len(self.checkpoints) >= 4:
            behind = self.checkpoints[(self.next_index - 3) % len(self.checkpoints)]
            if math.dist((car.x, car.y), behind) < ROAD_WIDTH / 2:
                return "backwards"

        target = self.checkpoints[self.next_index]
        if math.dist((car.x, car.y), target) >= ROAD_WIDTH / 2:
            return None

        # The car reached the next checkpoint.
        self.passed += 1
        self.next_index = (self.next_index + 1) % len(self.checkpoints)

        if self.passed < len(self.checkpoints):
            return "checkpoint"

        # It passed every checkpoint: a full lap.
        self.laps += 1
        self.last_lap = self.frames / FPS
        if self.best_lap is None or self.last_lap < self.best_lap:
            self.best_lap = self.last_lap
        self.passed = 0
        self.frames = 0
        return "lap"