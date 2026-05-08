"""Core types and data models for Minesweeper.

This module provides the foundational data structures used throughout the game.
"""

# Type definitions using simple classes (no dataclasses, no enum as required by layer rules)


class CellState:
    """Possible states for a cell."""
    HIDDEN = "hidden"
    REVEALED = "revealed"
    FLAGGED = "flagged"


class GameStatus:
    """Current status of the game."""
    RUNNING = "running"
    WON = "won"
    LOST = "lost"


class Difficulty:
    """Difficulty levels for the game."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    EXPERT = "expert"


class Cell:
    """Represents a single cell on the board.
    
    Note: This is not frozen to allow in-place updates during gameplay.
    """
    def __init__(self, row, col, state, is_mine, neighbor_mine_count=0):
        self.row = row
        self.col = col
        self.state = state
        self.is_mine = is_mine
        self.neighbor_mine_count = neighbor_mine_count


class DifficultyConfig:
    """Configuration for a difficulty level."""
    def __init__(self, name, rows, cols, mine_count):
        self.name = name
        self.rows = rows
        self.cols = cols
        self.mine_count = mine_count


def get_difficulty_config(difficulty):
    """Get configuration for a difficulty level.
    
    Args:
        difficulty: A Difficulty value (string).
        
    Returns:
        A DifficultyConfig instance for the given difficulty.
    """
    configs = {
        Difficulty.BEGINNER: DifficultyConfig("beginner", 9, 9, 10),
        Difficulty.INTERMEDIATE: DifficultyConfig("intermediate", 16, 16, 40),
        Difficulty.EXPERT: DifficultyConfig("expert", 16, 30, 99),
    }
    return configs[difficulty]


class GameState:
    """Current state of the game."""
    def __init__(self, difficulty, board, status, flags_placed=0, cells_revealed=0):
        self.difficulty = difficulty
        self.board = board
        self.status = status
        self.flags_placed = flags_placed
        self.cells_revealed = cells_revealed


class GameResult:
    """Result of a game."""
    def __init__(self, status, difficulty, cells_revealed, flags_placed):
        self.status = status
        self.difficulty = difficulty
        self.cells_revealed = cells_revealed
        self.flags_placed = flags_placed
