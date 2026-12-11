# 🚗 Learn2Drive

A racing simulator where a car learns to drive by itself using reinforcement learning.

You draw a track with the mouse, place the car, and watch a Deep Q-Network (DQN) written in PyTorch learn to drive around it through trial and error.

## ✨ Features
 
- Draw your own tracks with the mouse and erase parts of them.
- Place the car anywhere on the road and choose its starting direction.
- Five distance sensors around the car, drawn on screen. Sensors close to a wall are highlighted.
- DQN agent in PyTorch with experience replay, a target network and ε-greedy exploration.
- Live training metrics: episode, reward, average reward, success rate, best lap and ε.
- Reward chart that updates as the agent learns.
- Evaluation mode that runs the trained agent with no exploration (ε = 0), on the training track or on unseen tracks.

## 🧠 Why this is reinforcement learning
 
- The agent learns only from rewards it gets for its own driving (progress along the track, crashes, completed laps).
- There is no labelled data, nobody tells the agent the "correct" guiding for a situation.
- The agent's actions change what it sees next, and episodes end because of its own behavior (a crash or a completed lap).
- It explores by sometimes taking random actions (ε-greedy) and gradually relies more on what it has learned.

## 🛠️ Tech stack

| | Technology | Used for |
|:---:|---|---|
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/python/python-original.svg" width="32" height="32" alt="Python"> | **Python 3.10+** | Main language |
| <img src="https://raw.githubusercontent.com/pygame/pygame/main/docs/reST/_static/pygame_tiny.png" height="24" alt="pygame"> | **pygame** | Window, track drawing, car, sensors and UI |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/numpy/numpy-original.svg" width="32" height="32" alt="NumPy"> | **NumPy** | Observations, vector math and metrics |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/pytorch/pytorch-original.svg" width="32" height="32" alt="PyTorch"> | **PyTorch** | Deep Q-Network (DQN) agent |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/matplotlib/matplotlib-original.svg" width="32" height="32" alt="Matplotlib"> | **Matplotlib** | Reward curve plots |
| <img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/pytest/pytest-original.svg" width="32" height="32" alt="pytest"> | **pytest** | Tests |

## 🔍 How it works

> 🚧 **IN PROGRESS** — This project is currently under development.
