# engine.py — Stockfish integration via python-chess + stockfish package

from __future__ import annotations

import chess
from stockfish import Stockfish

import config


class ChessEngine:
    def __init__(self):
        self.stockfish = Stockfish(
            path=config.STOCKFISH_PATH,
            depth=config.STOCKFISH_DEPTH,
            parameters={
                "Threads": config.STOCKFISH_THREADS,
                "Hash": config.STOCKFISH_HASH_MB,
                "Skill Level": config.STOCKFISH_SKILL_LEVEL,
            },
        )
        self.board = chess.Board()

    def set_position_fen(self, fen: str):
        """Set the engine position from a FEN string."""
        if self.stockfish.is_fen_valid(fen):
            self.stockfish.set_fen_position(fen)
            self.board.set_fen(fen)
        else:
            raise ValueError(f"Invalid FEN: {fen}")

    def get_best_move(self) -> chess.Move | None:
        """Return the best move, or None if the game is over."""
        uci = self.stockfish.get_best_move_time(config.STOCKFISH_MOVE_TIME_MS)
        if uci is None:
            return None
        return chess.Move.from_uci(uci)

    def push_move(self, move: chess.Move):
        """Update engine state after a move (ours or opponent's)."""
        self.stockfish.make_moves_from_current_position([move.uci()])
        self.board.push(move)

    def get_evaluation(self) -> dict:
        """Return position eval: {'type': 'cp'|'mate', 'value': int}."""
        return self.stockfish.get_evaluation()

    def is_game_over(self) -> bool:
        return self.board.is_game_over()

    def reset(self):
        """Reset to the starting position for a new game."""
        self.board = chess.Board()
        self.stockfish.set_fen_position(self.board.fen())

    def set_skill_level(self, level: int):
        self.stockfish.set_skill_level(level)

    def set_elo_rating(self, elo: int):
        self.stockfish.set_elo_rating(elo)
