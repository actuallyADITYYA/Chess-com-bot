# board_reader.py — Read the chess.com board state from the DOM

from __future__ import annotations

import chess
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

import config


class BoardReader:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.board_element = None

    def find_board(self):
        """Locate the board element in the DOM."""
        try:
            self.board_element = self.driver.find_element(
                By.TAG_NAME, config.BOARD_SELECTOR
            )
        except Exception:
            self.board_element = self.driver.find_element(
                By.CSS_SELECTOR, "chess-board"
            )
        return self.board_element

    def is_board_flipped(self) -> bool:
        """True when the board is flipped (we are playing black)."""
        if self.board_element is None:
            self.find_board()
        classes = self.board_element.get_attribute("class") or ""
        return config.FLIPPED_CSS_CLASS in classes.split()

    def get_player_color(self) -> chess.Color:
        return chess.BLACK if self.is_board_flipped() else chess.WHITE

    def read_board_fen(self, turn: chess.Color = chess.WHITE) -> str:
        """
        Scan all piece elements and build a FEN string.

        Chess.com encodes each piece as:
            <div class="piece wp square-54"> (white pawn on e4)
        where the square-XY class means file X (1=a … 8=h), rank Y (1–8).
        """
        board_grid = [[None] * 8 for _ in range(8)]

        pieces = self.driver.find_elements(
            By.CSS_SELECTOR, f"div.{config.PIECE_CSS_CLASS}"
        )

        for elem in pieces:
            classes = elem.get_attribute("class").split()

            piece_code = None
            square_code = None

            for cls in classes:
                if cls in config.PIECE_MAP:
                    piece_code = config.PIECE_MAP[cls]
                elif cls.startswith(config.SQUARE_CLASS_PREFIX):
                    square_code = cls[len(config.SQUARE_CLASS_PREFIX) :]

            if piece_code and square_code and len(square_code) == 2:
                file_idx = int(square_code[0]) - 1  # 0-indexed
                rank_idx = int(square_code[1]) - 1
                board_grid[7 - rank_idx][file_idx] = piece_code

        # Convert grid → FEN piece-placement string
        fen_rows = []
        for rank in board_grid:
            row = ""
            empty = 0
            for sq in rank:
                if sq is None:
                    empty += 1
                else:
                    if empty:
                        row += str(empty)
                        empty = 0
                    row += sq
            if empty:
                row += str(empty)
            fen_rows.append(row)

        piece_placement = "/".join(fen_rows)
        turn_char = "w" if turn == chess.WHITE else "b"
        return f"{piece_placement} {turn_char} KQkq - 0 1"

    def get_last_move_squares(self) -> list[str]:
        """
        Return the algebraic names of the highlighted (last-move) squares,
        e.g. ["e2", "e4"].
        """
        highlights = self.driver.find_elements(
            By.CSS_SELECTOR, f"div.{config.HIGHLIGHT_CSS_CLASS}"
        )

        squares: list[str] = []
        for elem in highlights:
            classes = elem.get_attribute("class").split()
            for cls in classes:
                if cls.startswith(config.SQUARE_CLASS_PREFIX):
                    code = cls[len(config.SQUARE_CLASS_PREFIX) :]
                    if len(code) == 2:
                        file_letter = config.NUM_TO_FILE.get(int(code[0]))
                        rank_number = code[1]
                        if file_letter:
                            squares.append(f"{file_letter}{rank_number}")
        return squares

    def detect_game_over(self) -> bool:
        """Check for a game-over modal on the page."""
        try:
            results = self.driver.find_elements(
                By.CSS_SELECTOR,
                "div.game-over-modal, div.board-modal-container",
            )
            return len(results) > 0
        except Exception:
            return False
