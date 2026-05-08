"""Utility functions for Minesweeper.

This layer may only import from: utils (itself).
"""

import random


def generate_random_integers(count, min_val, max_val):
    """Generate a list of random integers in the given range."""
    return random.sample(range(min_val, max_val + 1), count)


def shuffle_list(items):
    """Return a shuffled copy of the given list."""
    shuffled = items.copy()
    random.shuffle(shuffled)
    return shuffled
