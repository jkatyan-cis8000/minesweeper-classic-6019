"""Business logic for Minesweeper game.

This layer may import from: config, providers, service, repo, types.
"""

import src.config as config
import src.providers as providers
from src.types import (
    Cell,
    CellState,
    Difficulty,
    GameResult,
    GameState,
    GameStatus,
)


def create_initial_game(difficulty):
    """Create a new game state with the given difficulty."""
    config_obj = config.get_difficulty_config(difficulty)
    board = [
        [
            Cell(
                row=r,
                col=c,
                state=CellState.HIDDEN,
                is_mine=False,
                neighbor_mine_count=0,
            )
            for c in range(config_obj.cols)
        ]
        for r in range(config_obj.rows)
    ]
    return GameState(
        difficulty=difficulty,
        board=board,
        status=GameStatus.RUNNING,
        flags_placed=0,
        cells_revealed=0,
    )


def place_mines(board, mine_count):
    """Place mines randomly on the board."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    total_cells = rows * cols

    # Generate random mine positions
    mine_positions = providers.generate_random_integers(mine_count, 0, total_cells - 1)
    cells = [cell for row in board for cell in row]

    for idx in mine_positions:
        cells[idx].is_mine = True


def calculate_neighbor_mine_counts(board):
    """Calculate the neighbor mine count for each cell."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0

    for r in range(rows):
        for c in range(cols):
            if board[r][c].is_mine:
                continue
            count = 0
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        if board[nr][nc].is_mine:
                            count += 1
            board[r][c].neighbor_mine_count = count


def reveal_cell(board, row, col):
    """Reveal a cell and update game state.

    Returns the new game state and optionally a result if game ended.
    """
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0

    if not (0 <= row < rows and 0 <= col < cols):
        cells_revealed = sum(
            1 for r in board for cell in r if cell.state == CellState.REVEALED
        )
        return (
            GameState(
                difficulty=Difficulty.BEGINNER,
                board=board,
                status=GameStatus.RUNNING,
                flags_placed=0,
                cells_revealed=cells_revealed,
            ),
            None,
        )

    cell = board[row][col]
    if cell.state != CellState.HIDDEN:
        # Already revealed or flagged
        cells_revealed = sum(
            1 for r in board for cell in r if cell.state == CellState.REVEALED
        )
        return (
            GameState(
                difficulty=Difficulty.BEGINNER,
                board=board,
                status=GameStatus.RUNNING,
                flags_placed=0,
                cells_revealed=cells_revealed,
            ),
            None,
        )

    if cell.is_mine:
        # Game over - hit a mine
        for r in board:
            for c in r:
                if c.is_mine:
                    c.state = CellState.REVEALED
        cells_revealed = sum(
            1 for r in board for cell in r if cell.state == CellState.REVEALED
        )
        return (
            GameState(
                difficulty=Difficulty.BEGINNER,
                board=board,
                status=GameStatus.LOST,
                flags_placed=0,
                cells_revealed=cells_revealed,
            ),
            GameResult(
                status=GameStatus.LOST,
                difficulty=Difficulty.BEGINNER,
                cells_revealed=cells_revealed,
                flags_placed=0,
            ),
        )

    # Reveal the cell
    cell.state = CellState.REVEALED

    # Flood fill for empty cells
    if cell.neighbor_mine_count == 0:
        _flood_fill(board, row, col)

    # Check win condition
    total_cells = rows * cols
    cells_revealed = sum(
        1 for r in board for cell in r if cell.state == CellState.REVEALED
    )
    mine_count = sum(1 for r in board for cell in r if cell.is_mine)

    if cells_revealed == total_cells - mine_count:
        return (
            GameState(
                difficulty=Difficulty.BEGINNER,
                board=board,
                status=GameStatus.WON,
                flags_placed=0,
                cells_revealed=cells_revealed,
            ),
            GameResult(
                status=GameStatus.WON,
                difficulty=Difficulty.BEGINNER,
                cells_revealed=cells_revealed,
                flags_placed=0,
            ),
        )

    return (
        GameState(
            difficulty=Difficulty.BEGINNER,
            board=board,
            status=GameStatus.RUNNING,
            flags_placed=0,
            cells_revealed=cells_revealed,
        ),
        None,
    )


def _flood_fill(board, row, col):
    """Recursively reveal adjacent empty cells."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0

    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                cell = board[nr][nc]
                if cell.state == CellState.HIDDEN and not cell.is_mine:
                    cell.state = CellState.REVEALED
                    if cell.neighbor_mine_count == 0:
                        _flood_fill(board, nr, nc)


def toggle_flag(board, row, col):
    """Toggle a flag on a cell."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0

    if not (0 <= row < rows and 0 <= col < cols):
        return GameState(
            difficulty=Difficulty.BEGINNER,
            board=board,
            status=GameStatus.RUNNING,
            flags_placed=0,
            cells_revealed=0,
        )

    cell = board[row][col]
    if cell.state == CellState.HIDDEN:
        cell.state = CellState.FLAGGED
    elif cell.state == CellState.FLAGGED:
        cell.state = CellState.HIDDEN

    flags_placed = sum(1 for r in board for cell in r if cell.state == CellState.FLAGGED)
    cells_revealed = sum(1 for r in board for cell in r if cell.state == CellState.REVEALED)

    return GameState(
        difficulty=Difficulty.BEGINNER,
        board=board,
        status=GameStatus.RUNNING,
        flags_placed=flags_placed,
        cells_revealed=cells_revealed,
    )


def initialize_new_game(difficulty):
    """Initialize a new game with mines placed and neighbor counts calculated."""
    game = create_initial_game(difficulty)
    config_obj = config.get_difficulty_config(difficulty)
    place_mines(game.board, config_obj.mine_count)
    calculate_neighbor_mine_counts(game.board)
    return game
