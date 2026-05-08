"""Runtime layer for Minesweeper game orchestration.

This layer may import from: src, types, config, repo, service, providers, runtime.
"""

import src.service as service
from src.types import Difficulty


class GameRunner:
    """Orchestrates game flow and manages player actions."""

    def __init__(self, difficulty: Difficulty):
        """Initialize the game runner with a difficulty level."""
        self.difficulty = difficulty
        self.game_state = None

    def init_game(self) -> None:
        """Initialize a new game using the service layer."""
        self.game_state = service.initialize_new_game(self.difficulty)

    def reveal_cell(self, row: int, col: int):
        """Reveal a cell and update the game state.

        Returns:
            The new game state and optional result if game ended.
        """
        if self.game_state is None:
            return self.game_state, None
        self.game_state, result = service.reveal_cell(
            self.game_state.board, row, col
        )
        return self.game_state, result

    def toggle_flag(self, row: int, col: int) -> None:
        """Toggle a flag on a cell and update the game state."""
        if self.game_state is None:
            return
        self.game_state = service.toggle_flag(self.game_state.board, row, col)

    def get_game_state(self):
        """Return the current game state."""
        return self.game_state
