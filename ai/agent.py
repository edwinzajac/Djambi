"""Agent interfaces and simple baselines for Djambi."""
from typing import Tuple, List
import random

from gameplay.game import Game
from board.board import Board
from config.const import ROWS, COLS

class BaseAgent:
    """Base class for agents. Implement `select_action(obs)`."""
    def __init__(self, player_index=0):
        self.player_index = player_index

    def select_action(self, env):
        raise NotImplementedError


class RandomAgent(BaseAgent):
    """Selects a random legal move for the current player."""
    def __init__(self, player_index=0):
        super().__init__(player_index)

    def select_action(self, env):
        game = env.game
        legal_actions = []
        for fr in range(ROWS):
            for fc in range(COLS):
                sq = game.board.squares[fr][fc]
                if not sq.has_piece():
                    continue
                piece = sq.piece
                if not game.can_play_color(getattr(piece, 'color', None)):
                    continue
                # compute possible moves
                game.board.get_possible_moves(piece, fr, fc)
                for tr in range(ROWS):
                    for tc in range(COLS):
                        if game.board.squares[tr][tc].is_possible_move:
                            a = (fr * COLS + fc) * (ROWS * COLS) + (tr * COLS + tc)
                            legal_actions.append(a)
        if not legal_actions:
            # fallback: choose random action in full space
            return random.randint(0, ROWS*COLS*ROWS*COLS - 1)
        return random.choice(legal_actions)


class RLAgent(BaseAgent):
    """Skeleton wrapper to plug-in a trained policy (stable-baselines3 or custom).

    Expected usage:
      policy = load_your_policy()
      agent = RLAgent(policy)
      action = agent.select_action(env)
    """
    def __init__(self, policy=None, player_index=0):
        super().__init__(player_index)
        self.policy = policy

    def select_action(self, env):
        if self.policy is None:
            raise RuntimeError("No policy provided")
        obs = env._encode_observation()
        # If using stable-baselines3 policy, it expects flattened arrays or tensors
        # The wrapper here is intentionally generic — adapt to your policy's API.
        action, _ = self.policy.predict(obs, deterministic=True)
        return int(action)
