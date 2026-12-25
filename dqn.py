"""Q-network, replay buffer and DQN agent."""

import random
from collections import deque

import numpy as np
import torch
from torch import nn

from config import HIDDEN_SIZE, BUFFER_SIZE, LR


class QNetwork(nn.Module):
    """Takes what the agent sees and returns one Q-value per action."""

    def __init__(self, obs_size, n_actions):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(obs_size, HIDDEN_SIZE),
            nn.ReLU(),
            nn.Linear(HIDDEN_SIZE, HIDDEN_SIZE),
            nn.ReLU(),
            nn.Linear(HIDDEN_SIZE, n_actions),
        )

    def forward(self, x):
        return self.layers(x)
    
class ReplayBuffer:
    """Remembers past steps so the agent can learn from a random mix of them."""

    def __init__(self, capacity=BUFFER_SIZE):
        self.memory = deque(maxlen=capacity)

    def push(self, obs, action, reward, next_obs, done):
        """Store one step."""
        self.memory.append((obs, action, reward, next_obs, done))

    def sample(self, batch_size, device="cpu"):
        """Pick batch_size random steps and return them as PyTorch tensors."""
        batch = random.sample(self.memory, batch_size)
        obs, actions, rewards, next_obs, dones = zip(*batch)

        return (
            torch.tensor(np.array(obs), dtype=torch.float32, device=device),
            torch.tensor(actions, dtype=torch.int64, device=device),
            torch.tensor(rewards, dtype=torch.float32, device=device),
            torch.tensor(np.array(next_obs), dtype=torch.float32, device=device),
            torch.tensor(dones, dtype=torch.float32, device=device),
        )

    def __len__(self):
        return len(self.memory)
    
class DQNAgent:
    """The learning agent: a Q-network, a target network and a replay buffer."""

    def __init__(self, obs_size, n_actions):
        self.n_actions = n_actions
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.q_net = QNetwork(obs_size, n_actions).to(self.device)
        self.target_net = QNetwork(obs_size, n_actions).to(self.device)
        self.target_net.load_state_dict(self.q_net.state_dict())
        self.target_net.eval()

        self.optimizer = torch.optim.Adam(self.q_net.parameters(), lr=LR)
        self.buffer = ReplayBuffer()
        self.train_steps = 0