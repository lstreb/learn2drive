"""RacingEnv: reset(), step(), reward and episode end."""

from car import Car
from config import ACTIONS, SENSOR_ANGLES, MAX_STEPS, REWARD_CHECKPOINT, REWARD_LAP, REWARD_CRASH, REWARD_BACKWARDS, REWARD_STEP
from progress import make_checkpoints, LapTracker, draw_checkpoints
from sensors import read_sensors, distances_to_unit, draw_sensors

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
    
    def reset(self):
        """Start a new episode: car at the start line, counters at zero."""

        self.car.reset(self.start_pos[0], self.start_pos[1], self.start_angle)
        self.tracker.reset(self.start_pos, self.start_angle)
        self.steps = 0
        return self.get_obs()

    def step(self, action):
        """Apply one action (0, 1 or 2) for one frame. Returns (obs, reward, done, info)."""

        direction = ACTIONS[action]
        self.car.change_direction(direction)
        self.car.update()
        self.steps += 1

        reward = REWARD_STEP
        done = False
        end = None

        if self.car.is_crashed(self.track):
            reward += REWARD_CRASH
            done = True
            end = "crash"
        else:
            event = self.tracker.update(self.car)
            if event == "checkpoint":
                reward += REWARD_CHECKPOINT
            elif event == "lap":
                reward += REWARD_LAP
                done = True
                end = "lap"
            elif event == "backwards":
                reward += REWARD_BACKWARDS
                done = True
                end = "backwards"

        if not done and self.steps >= MAX_STEPS:
            done = True
            end = "timeout"

        info = {
            "end": end,
            "laps": self.tracker.laps,
            "lap_time": self.tracker.last_lap if end == "lap" else None,
            "checkpoints": self.tracker.passed,
            "steps": self.steps,
        }

        return self.get_obs(), reward, done, info
    
    def render(self, screen, show_checkpoints=False):
        """Draw the current state of the episode: track, sensors and car."""
        
        self.track.draw(screen)
        if show_checkpoints:
            draw_checkpoints(screen, self.tracker.checkpoints, self.tracker.next_index)
        distances, ends = read_sensors(self.car, self.track)
        draw_sensors(screen, self.car, distances, ends)
        self.car.draw(screen)