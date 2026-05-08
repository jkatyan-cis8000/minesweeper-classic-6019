"""Configuration for difficulty levels."""

from src.types import Difficulty, DifficultyConfig


def get_difficulty_config(difficulty: Difficulty) -> DifficultyConfig:
    """Return the configuration for a given difficulty level."""
    configs = {
        Difficulty.BEGINNER: DifficultyConfig(
            name="beginner",
            rows=9,
            cols=9,
            mine_count=10,
        ),
        Difficulty.INTERMEDIATE: DifficultyConfig(
            name="intermediate",
            rows=16,
            cols=16,
            mine_count=40,
        ),
        Difficulty.EXPERT: DifficultyConfig(
            name="expert",
            rows=16,
            cols=30,
            mine_count=99,
        ),
    }
    return configs[difficulty]
