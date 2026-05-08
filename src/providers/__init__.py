"""Providers layer - cross-cutting infrastructure services.

This layer may import from: types, config, utils, providers.
"""

import src.utils as utils


def generate_random_integers(count, min_val, max_val):
    """Generate a list of random integers in the given range."""
    return utils.generate_random_integers(count, min_val, max_val)


def shuffle_list(items):
    """Return a shuffled copy of the given list."""
    return utils.shuffle_list(items)
