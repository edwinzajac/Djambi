Djambi RL scaffold
===================

This folder contains a lightweight reinforcement learning scaffold to experiment with automated play for Djambi.

Contents
- `env.py` - A Gym-style environment wrapper around the existing `Game` class. It encodes the board as a simple integer array and maps integer actions to 4-tuple moves. This is intentionally minimal so you can extend it.
- `agent.py` - BaseAgent, a RandomAgent baseline and an RLAgent wrapper (to plug a trained policy object).
- `trainer.py` - Example script showing how to train with `stable-baselines3` (PPO) if you install the dependencies.

Quick start
1. Install optional dependencies (recommended in a virtualenv):

```bash
pip install gym stable-baselines3[extra] torch
```

2. Run the trainer (will fail if dependencies are missing):

```bash
python -m ai.trainer
```

Notes and next steps
- The environment currently uses a dense Discrete action space with 9*9*9*9 actions. For efficient learning you should filter actions to only legal moves, or implement an action masking wrapper.
- Observations are small integer tensors; you may want richer features (turn phase, last move, remaining players).
- Consider adding vectorized environments and self-play to accelerate training.
- This scaffold should not change the game's runtime behavior — it instantiates `Game` and manipulates it using existing public methods.
