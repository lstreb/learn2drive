"""Ray casting for the 5 distance sensors."""

import math, pygame
import numpy as np

from config import BLACK, NEAR_WALL, SENSOR_RANGE, SENSOR_STEP, SENSOR_ANGLES, CAR_LENGTH, WHITE

def measure_distance(track, x, y, angle):
    """Walk from (x, y) in the direction angle until leaving the road.
    Returns the distance walked and the point where it stopped."""

    radians = math.radians(angle)
    dx = math.cos(radians)
    dy = math.sin(radians)

    distance = 0
    while distance < SENSOR_RANGE:
        distance += SENSOR_STEP
        point_x = x + distance * dx
        point_y = y + distance * dy
        if not track.is_road(point_x, point_y):
            break

    distance = min(distance, SENSOR_RANGE)
    end = (x + distance * dx, y + distance * dy)
    return distance, end

def car_front(car):
    """The point at the front of the car, where the sensors start."""

    radians = math.radians(car.angle)
    front_x = car.x + (CAR_LENGTH / 2) * math.cos(radians)
    front_y = car.y + (CAR_LENGTH / 2) * math.sin(radians)
    return front_x, front_y


def read_sensors(car, track):
    """Measure the distance to the wall in each sensor direction.
    Returns a list of 5 distances and a list of 5 end points."""
    
    front_x, front_y = car_front(car)

    distances = []
    ends = []
    for sensor_angle in SENSOR_ANGLES:
        distance, end = measure_distance(track, front_x, front_y, car.angle + sensor_angle)
        distances.append(distance)
        ends.append(end)

    return distances, ends

def distances_to_unit(distances):
    """Turn distances in pixels into numbers between 0 and 1 for the agent."""
    return np.array(distances, dtype=np.float32) / SENSOR_RANGE

def draw_sensors(screen, car, distances, ends):
    """Draw each sensor ray from the front of the car to where it stopped."""
    front = car_front(car)

    for distance, end in zip(distances, ends):
        if distance >= SENSOR_RANGE:
            pygame.draw.line(screen, WHITE, front, end, 1)
        elif distance < NEAR_WALL:
            pygame.draw.line(screen, BLACK, front, end, 3)
            pygame.draw.circle(screen, BLACK, end, 5)
        else:
            pygame.draw.line(screen, WHITE, front, end, 1)
            pygame.draw.circle(screen, WHITE, end, 4)
            pygame.draw.circle(screen, BLACK, end, 4, 1)