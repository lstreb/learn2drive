"""RacingEnv: reset(), step(), reward and episode end."""

from car import Car
from config import ACTIONS, SENSOR_ANGLES
from progress import make_checkpoints, LapTracker
from sensors import read_sensors, distances_to_unit

class RacingEnv:
    """The driving task, seen from the agent: observations in, actions out, rewards back."""

    def __init__(self, track, start_pos, start_angle):
        self.track = track
        self.start_pos = start_pos
        self.start_angle = start_angle

        self.car = Car()
        self.tracker = LapTracker(make_checkpoints(track.path))
        self.steps = 0

        self.obs_size = len(SENSOR_ANGLES)    # what the agent sees: one value per sensor
        self.n_actions = len(ACTIONS)         # what it can do: left, straight, right

    def get_obs(self):
        """What the agent sees: the 5 sensor distances, scaled to 0–1."""
        distances, _ = read_sensors(self.car, self.track)
        return distances_to_unit(distances)