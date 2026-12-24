"""Settings for Learn2Drive.

Every number the project uses lives here, so you can change behaviour
without searching through the code.
"""

# ---------------------------------------------------------------------------
# Window
# ---------------------------------------------------------------------------
WIDTH = 1280
HEIGHT = 800
FPS = 60
TITLE = "Learn2Drive"

# ---------------------------------------------------------------------------
# Colors (R, G, B)
# ---------------------------------------------------------------------------
GRASS = (169, 216, 158)      # light green background
ROAD = (155, 155, 155)       # gray road
BORDER = (43, 43, 43)        # dark track edge
WHITE = (255, 255, 255)
BLACK = (26, 26, 26)
LIGHT_GRAY = (226, 226, 226)  # panel dividers
MID_GRAY = (85, 85, 85)       # small labels

# ---------------------------------------------------------------------------
# Track
# ---------------------------------------------------------------------------
ROAD_WIDTH = 70          # width of the road brush, in pixels
BORDER_WIDTH = 6         # extra dark edge on each side of the road
CHECKPOINT_SPACING = 40  # distance between checkpoints along the track

# ---------------------------------------------------------------------------
# Car
# ---------------------------------------------------------------------------
CAR_LENGTH = 30
CAR_WIDTH = 16
START_SPEED = 3.0   # pixels per step
MIN_SPEED = 1.0
MAX_SPEED = 6.0
ACCEL = 0.2         # speed change per step when accelerating/braking
TURN_SPEED = 4.0    # degrees per step when steering

# ---------------------------------------------------------------------------
# Sensors
# ---------------------------------------------------------------------------
SENSOR_ANGLES = [-60, -30, 0, 30, 60]  # degrees, relative to the car
SENSOR_RANGE = 200                     # max distance a sensor can see
SENSOR_STEP = 3                        # pixels per ray-casting step
NEAR_WALL = 50                         # below this, a sensor is highlighted

# ---------------------------------------------------------------------------
# Environment and reward
# ---------------------------------------------------------------------------
ACTIONS = [-1, 0, 1]     # steer left, straight, steer right
MAX_STEPS = 2000         # step limit per episode

REWARD_CHECKPOINT = 10.0
REWARD_LAP = 100.0
REWARD_CRASH = -100.0
REWARD_BACKWARDS = -100.0
REWARD_STEP = -0.01      # small penalty per step (set to 0 to turn off)

# ---------------------------------------------------------------------------
# DQN hyperparameters
# ---------------------------------------------------------------------------
GAMMA = 0.99
LR = 5e-4
BATCH_SIZE = 64
BUFFER_SIZE = 50_000
WARMUP = 1_000           # steps collected before training starts
TARGET_UPDATE = 1_000    # steps between target network updates
HIDDEN_SIZE = 128

EPS_START = 1.0
EPS_END = 0.05
EPS_DECAY = 0.995        # multiply epsilon by this after each episode

EPISODES = 1_000

# ---------------------------------------------------------------------------
# Metrics and saving
# ---------------------------------------------------------------------------
AVG_WINDOW = 50          # episodes used for "Avg 50" and "Success"
LOG_EVERY = 10           # print progress every N episodes
SAVE_EVERY = 50          # save the model every N episodes

TRACKS_DIR = "tracks"
MODELS_DIR = "models"
METRICS_DIR = "metrics"