"""Main entry point for Minesweeper game.

This module provides the CLI interface and initializes the game.
"""

import argparse
import sys

from src.types import Difficulty
from src.runtime import GameRunner
from src.ui import run_game_loop


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Minesweeper Classic")
    parser.add_argument(
        "--difficulty",
        choices=["beginner", "intermediate", "expert"],
        default="beginner",
        help="Game difficulty level (default: beginner)",
    )
    return parser.parse_args()


def main():
    """Main entry point for the Minesweeper game."""
    args = parse_args()

    difficulty_map = {
        "beginner": Difficulty.BEGINNER,
        "intermediate": Difficulty.INTERMEDIATE,
        "expert": Difficulty.EXPERT,
    }

    difficulty = difficulty_map[args.difficulty]
    game_runner = GameRunner(difficulty)

    run_game_loop(game_runner)


if __name__ == "__main__":
    main()
