"""Q-network, replay buffer and DQN agent."""

import os
import random
from collections import deque

import numpy as np
import torch
from torch import nn

from config import HIDDEN_SIZE, BUFFER_SIZE, LR, GAMMA, BATCH_SIZE, WARMUP, TARGET_UPDATE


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

    def select_action(self, obs, epsilon):
        """Pick an action: random with probability epsilon, otherwise the best Q-value."""
        if random.random() < epsilon:
            return random.randrange(self.n_actions)

        with torch.no_grad():
            obs_tensor = torch.tensor(obs, dtype=torch.float32, device=self.device)
            q_values = self.q_net(obs_tensor)
            return q_values.argmax().item()

    def train_step(self):
        """Learn from one random batch of past steps. Returns the loss, or None if it didn't train."""
        if len(self.buffer) < WARMUP:
            return None

        obs, actions, rewards, next_obs, dones = self.buffer.sample(BATCH_SIZE, self.device)

        # What the Q-network currently says about the actions that were taken.
        q_values = self.q_net(obs)
        q_taken = q_values.gather(1, actions.unsqueeze(1)).squeeze(1)

        # What it should say: reward now + the best that can be done afterwards.
        with torch.no_grad():
            next_q = self.target_net(next_obs).max(1)[0]
            target = rewards + GAMMA * next_q * (1 - dones)

        loss = nn.functional.smooth_l1_loss(q_taken, target)

        self.optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(self.q_net.parameters(), 10)
        self.optimizer.step()

        self.train_steps += 1
        if self.train_steps % TARGET_UPDATE == 0:
            self.target_net.load_state_dict(self.q_net.state_dict())
        return loss.item()
    
    def save(self, path):
        """Save the Q-network's weights to a file."""

        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        torch.save(self.q_net.state_dict(), path)

    def load(self, path):
        """Load weights saved with save() into both networks."""
        
        weights = torch.load(path, map_location=self.device, weights_only=True)
        self.q_net.load_state_dict(weights)
        self.target_net.load_state_dict(weights)