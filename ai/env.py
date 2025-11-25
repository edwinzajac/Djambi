"""
Gym-style environment wrapper for Djambi game.
This is a minimal, dependency-light scaffold that exposes the Game/Board
as an environment suitable for RL experimentation.

Observation space:
- A (9,9,2) integer array:
  - channel 0: piece id (0 = empty, 1..7 real pieces, 8 = corpse)
  - channel 1: owner/color id (0..6 for each color, -1 for empty)

Action space (Discrete): index -> (from_row, from_col, to_row, to_col)
We map actions to 9*9*9*9 possible moves (some invalid); invalid actions are no-ops with negative reward.

Note: This file is a scaffold. For performance-sensitive training, you will want
- a compact observation encoding (e.g. bitboards)
- a filtered action space (only legal moves)
- vectorized envs and batching

"""
from typing import Tuple
import numpy as np

try:
    import gym
    from gym import spaces
except Exception:
    gym = None
    spaces = None

from gameplay.game import Game
from board.board import Board
from config.const import ROWS, COLS

# Small mapping of colors to ids (consistency with config/colors.json could be added)
COLOR_TO_ID = {
    'Black': 0,
    'Red': 1,
    'Orange': 2,
    'Yellow': 3,
    'Green': 4,
    'Blue': 5,
    'Purple': 6,
}

class DjambiEnv:
    """A minimal Gym-like wrapper. If gym is installed, uses gym.Env; otherwise
    provides the same interface (reset, step, render).
    """

    def __init__(self, player_data=None, render_mode=False):
        # If gym is available, subclassing would be preferable. We keep a thin wrapper
        # to reduce hard dependency on gym in this scaffold.
        self.game = Game(player_data)
        self.render_mode = render_mode

        # Observation: (ROWS, COLS, 2) integers
        self.observation_shape = (ROWS, COLS, 2)

        # Discrete action space size
        self.n_actions = ROWS * COLS * ROWS * COLS

        # Last reward / done
        self.last_reward = 0.0
        self.done = False

    # --- Observation helpers ---
    def _encode_observation(self):
        """Returns a numpy array representing the current board state."""
        obs = np.full(self.observation_shape, -1, dtype=np.int8)
        for r in range(ROWS):
            for c in range(COLS):
                sq = self.game.board.squares[r][c]
                if sq.has_piece():
                    piece = sq.piece
                    # piece ids (simple mapping by class name)
                    pid = self._piece_to_id(piece)
                    color_id = COLOR_TO_ID.get(getattr(piece, 'color', 'Black'), -1)
                    obs[r, c, 0] = pid
                    obs[r, c, 1] = color_id
                else:
                    obs[r, c, 0] = 0
                    obs[r, c, 1] = -1
        return obs

    def _piece_to_id(self, piece):
        name = piece.__class__.__name__
        mapping = {
            'Chief': 1,
            'Assassin': 2,
            'Diplomat': 3,
            'Necromobile': 4,
            'Reporter': 5,
            'Militant': 6,
            'Crown': 7,
            'Corpse': 8,
        }
        return mapping.get(name, 0)

    # --- Action mapping ---
    def action_to_coords(self, action: int) -> Tuple[int,int,int,int]:
        """Map an integer action to (from_r, from_c, to_r, to_c)."""
        a = int(action)
        fc = a // (ROWS * COLS)
        tc = a % (ROWS * COLS)
        from_r = fc // COLS
        from_c = fc % COLS
        to_r = tc // COLS
        to_c = tc % COLS
        return from_r, from_c, to_r, to_c

    def coords_to_action(self, fr, fc, tr, tc) -> int:
        return (fr * COLS + fc) * (ROWS * COLS) + (tr * COLS + tc)

    # --- Core methods ---
    def reset(self):
        # Recreate game instance
        self.game = Game(self.game.board.player_list)
        self.done = False
        self.last_reward = 0.0
        return self._encode_observation()

    def step(self, action: int):
        """Execute action and return (obs, reward, done, info) like gym.Env.step."""
        if self.done:
            return self._encode_observation(), 0.0, True, {}

        fr, fc, tr, tc = self.action_to_coords(action)

        info = {'action_valid': False}
        reward = -0.01  # small step penalty

        # Validate indices
        if not (0 <= fr < ROWS and 0 <= fc < COLS and 0 <= tr < ROWS and 0 <= tc < COLS):
            return self._encode_observation(), -1.0, False, info

        square = self.game.board.squares[fr][fc]
        if not square.has_piece():
            # invalid action
            return self._encode_observation(), -0.5, False, info

        piece = square.piece
        # Only allow moves for the current player's color
        if not self.game.can_play_color(getattr(piece, 'color', None)):
            return self._encode_observation(), -0.5, False, info

        # Compute possible moves and check if target is allowed
        self.game.board.get_possible_moves(piece, fr, fc)
        if not self.game.board.squares[tr][tc].is_possible_move:
            return self._encode_observation(), -0.5, False, info

        # Save snapshot for undo/history if needed
        self.game.save_snapshot()

        # Perform move
        self.game.board.move_piece(piece, tr, tc)

        # If we have completed a two-phase turn, advance player
        if self.game.board.first_phase:
            self.game.next_player()

        # Simple reward: +1 for capturing a real piece (not corpse), +5 for capturing a Chief
        captured = self.game.board.target_square_piece
        if captured is not None:
            if captured.__class__.__name__ == 'Chief':
                reward += 5.0
                self.done = True
            elif captured.__class__.__name__ == 'Corpse':
                reward += 0.1
            else:
                reward += 1.0

        info['action_valid'] = True
        self.last_reward = reward
        obs = self._encode_observation()
        return obs, reward, self.done, info

    def render(self, mode='human'):
        # Basic render: rely on the existing pygame display by calling main loop drawing routines
        # This scaffold does not implement full rendering; prefer running the game normally.
        if self.render_mode:
            # The `game.show_*` methods depend on an initialized pygame surface; skip here.
            pass

    def seed(self, s=None):
        np.random.seed(s)


# If gym is available, register a convenience wrapper
try:
    if gym is not None:
        # A minimal wrapper class to present the Gym API using our DjambiEnv
        class GymDjambiEnv(gym.Env):
            metadata = {'render.modes': ['human']}

            def __init__(self, player_data=None, render_mode=False):
                super().__init__()
                self._env = DjambiEnv(player_data, render_mode)
                self.observation_space = spaces.Box(low=-1, high=127, shape=self._env.observation_shape, dtype=np.int8)
                self.action_space = spaces.Discrete(self._env.n_actions)

            def reset(self):
                return self._env.reset()

            def step(self, action):
                return self._env.step(action)

            def render(self, mode='human'):
                return self._env.render(mode)

            def seed(self, s=None):
                return self._env.seed(s)
except Exception:
    # gym not installed; ignore
    pass
