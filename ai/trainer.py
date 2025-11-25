"""Simple trainer example showing how to use stable-baselines3 with the Gym wrapper.
This is a demonstration script and will only run once the necessary dependencies are installed.

Usage (after installing requirements):
    python -m ai.trainer

The script trains a small PPO agent for a short number of timesteps and saves the model.
"""

import os

try:
    import gym
    from stable_baselines3 import PPO
except Exception:
    gym = None
    PPO = None

from ai.env import GymDjambiEnv

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
os.makedirs(MODEL_DIR, exist_ok=True)


def train_short(player_data=None, timesteps=10000):
    if gym is None or PPO is None:
        raise RuntimeError("Please install gym and stable-baselines3 to run training. See ai/README.md for details.")

    env = GymDjambiEnv(player_data=player_data)
    model = PPO('MlpPolicy', env, verbose=1)
    model.learn(total_timesteps=timesteps)
    model.save(os.path.join(MODEL_DIR, 'ppo_djambi_short'))


if __name__ == '__main__':
    print("Trainer scaffold. This will attempt a quick training run if stable-baselines3 is installed.")
    try:
        train_short(timesteps=20000)
    except Exception as e:
        print("Training failed or dependencies missing:", e)
