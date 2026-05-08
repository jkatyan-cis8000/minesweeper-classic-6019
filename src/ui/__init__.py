"""UI layer for Minesweeper CLI interface.

This layer may import from: types, config, service, runtime, providers, ui.
"""

from src.types import CellState, GameStatus


def format_board(game_state, reveal_all=False):
    """Format the game board for display.

    Args:
        game_state: The current game state with board and status.
        reveal_all: If True, reveal all cells (used for game over).

    Returns:
        A string representation of the board.
    """
    board = game_state.board
    lines = []

    # Header row with column numbers
    cols = len(board[0])
    header = "   " + " ".join(f"{i:2d}" for i in range(cols))
    lines.append(header)
    lines.append("  " + "--" * cols)

    # Board rows
    for row_idx, row in enumerate(board):
        row_str = f"{row_idx:2d} |"
        for cell in row:
            if reveal_all:
                row_str += format_cell(cell, reveal=True)
            else:
                row_str += format_cell(cell, reveal=False)
            row_str += " "
        lines.append(row_str.rstrip())

    return "\n".join(lines)


def format_cell(cell, reveal=False):
    """Format a single cell for display.

    Args:
        cell: The cell to format.
        reveal: If True, show the actual content.

    Returns:
        A string representation of the cell.
    """
    if cell.state == CellState.HIDDEN and not reveal:
        return " ■"
    elif cell.state == CellState.REVEALED:
        if cell.is_mine:
            return " ✗"
        elif cell.neighbor_mine_count == 0:
            return "  "
        else:
            return f" {cell.neighbor_mine_count}"
    elif cell.state == CellState.FLAGGED:
        return " ▽"
    else:
        return " ?"


def display_board(game_state, reveal_all=False):
    """Display the game board to stdout.

    Args:
        game_state: The current game state.
        reveal_all: If True, reveal all cells.
    """
    board_str = format_board(game_state, reveal_all)
    print(board_str)


def display_game_status(game_state):
    """Display the current game status message.

    Args:
        game_state: The current game state.
    """
    status = game_state.status
    if status == GameStatus.WON:
        print("\n✓ Congratulations! You won!")
    elif status == GameStatus.LOST:
        print("\n✗ Game over! You hit a mine.")
    else:
        print(f"\nMines remaining: {game_state.flags_placed}")
        print("Commands: reveal <row> <col>, flag <row> <col>, quit")


def display_error(message):
    """Display an error message to stderr.

    Args:
        message: The error message to display.
    """
    print(f"Error: {message}", file=__import__('sys').stderr)


def get_user_input():
    """Get user input from stdin.

    Returns:
        A tuple of (command, row, col) or None if invalid.
    """
    try:
        line = input("Enter command (reveal/flag row col) or 'quit': ").strip()
        if line.lower() == "quit":
            return ("quit", None, None)

        parts = line.split()
        if len(parts) != 3:
            return None

        cmd = parts[0].lower()
        row = int(parts[1])
        col = int(parts[2])

        if cmd not in ("reveal", "flag"):
            return None

        return (cmd, row, col)
    except (ValueError, EOFError):
        return None


def handle_command(game_runner, cmd, row, col):
    """Handle a user command.

    Args:
        game_runner: The GameRunner instance.
        cmd: The command ("reveal", "flag", or "quit").
        row: The row coordinate.
        col: The column coordinate.

    Returns:
        True if game should continue, False if game ended or quit.
    """
    if cmd == "quit":
        print("Thanks for playing!")
        return False

    if cmd == "reveal":
        new_state, result = game_runner.reveal_cell(row, col)
        if new_state.status in (GameStatus.WON, GameStatus.LOST):
            display_board(new_state, reveal_all=True)
            display_game_status(new_state)
            return False
        return True
    elif cmd == "flag":
        game_runner.toggle_flag(row, col)
        return True
    else:
        display_error(f"Unknown command: {cmd}")
        return True


def run_game_loop(game_runner):
    """Run the main game loop.

    Args:
        game_runner: The GameRunner instance initialized with a difficulty.
    """
    # Initialize game
    game_runner.init_game()

    while True:
        # Get current game state
        game_state = game_runner.get_game_state()
        if game_state is None:
            display_error("Game not initialized")
            return

        # Display board and status
        display_board(game_state)
        display_game_status(game_state)

        # Get user input
        user_input = get_user_input()
        if user_input is None:
            display_error("Invalid input. Use: reveal/flag row col")
            continue

        cmd, row, col = user_input

        if cmd == "quit":
            break

        # Validate coordinates
        board = game_state.board
        if row < 0 or row >= len(board) or col < 0 or col >= len(board[0]):
            display_error(f"Invalid coordinates. Row: 0-{len(board)-1}, Col: 0-{len(board[0])-1}")
            continue

        # Handle command
        if not handle_command(game_runner, cmd, row, col):
            break
