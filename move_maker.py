# move_maker.py — Execute moves on chess.com by clicking squares

import random
import time

import chess
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

import config


class MoveMaker:
    def __init__(self, driver: WebDriver):
        self.driver = driver

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def make_move(self, move: chess.Move):
        """Click source square, then destination square. Handle promotion."""
        from_sq = chess.square_name(move.from_square)
        to_sq = chess.square_name(move.to_square)

        # Random delay to look human-ish
        delay = random.uniform(config.MOVE_DELAY_MIN_S, config.MOVE_DELAY_MAX_S)
        time.sleep(delay)

        self._click_square(from_sq)
        time.sleep(0.1)
        self._click_square(to_sq)

        if move.promotion:
            time.sleep(0.3)
            self._handle_promotion(move.promotion)

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _click_square(self, square_name: str):
        """
        Click a square on the board.

        First try clicking a piece element at that square.
        If none exists (empty square), use JS to click at computed coordinates.
        """
        file_num = config.FILE_TO_NUM[square_name[0]]
        rank_num = int(square_name[1])
        square_class = f"{config.SQUARE_CLASS_PREFIX}{file_num}{rank_num}"

        # Try clicking an existing piece on that square
        try:
            piece = self.driver.find_element(
                By.CSS_SELECTOR,
                f"div.{config.PIECE_CSS_CLASS}.{square_class}",
            )
            piece.click()
            return
        except Exception:
            pass

        # Fall back to coordinate-based click via JavaScript
        board = self.driver.find_element(By.TAG_NAME, config.BOARD_SELECTOR)
        rect = board.rect  # {x, y, width, height}
        sq_size = rect["width"] / 8

        flipped = config.FLIPPED_CSS_CLASS in (
            board.get_attribute("class") or ""
        )

        if not flipped:
            x_pct = ((file_num - 1) + 0.5) / 8
            y_pct = ((8 - rank_num) + 0.5) / 8
        else:
            x_pct = ((8 - file_num) + 0.5) / 8
            y_pct = ((rank_num - 1) + 0.5) / 8

        # Use JS to dispatch a click at the right position within the board
        self.driver.execute_script("""
            var board = arguments[0];
            var r = board.getBoundingClientRect();
            var x = r.left + r.width * arguments[1];
            var y = r.top + r.height * arguments[2];
            var el = document.elementFromPoint(x, y);
            if (el) {
                el.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, clientX: x, clientY: y}));
                el.dispatchEvent(new PointerEvent('pointerup',   {bubbles: true, clientX: x, clientY: y}));
                el.dispatchEvent(new MouseEvent('click',          {bubbles: true, clientX: x, clientY: y}));
            }
        """, board, x_pct, y_pct)

    def _handle_promotion(self, promotion_piece: int):
        """Click the desired piece in the promotion dialog."""
        board = self.driver.find_element(By.TAG_NAME, config.BOARD_SELECTOR)
        flipped = config.FLIPPED_CSS_CLASS in (
            board.get_attribute("class") or ""
        )
        color_prefix = "b" if flipped else "w"

        type_map = {
            chess.QUEEN: "q",
            chess.ROOK: "r",
            chess.BISHOP: "b",
            chess.KNIGHT: "n",
        }
        target_class = f"{color_prefix}{type_map[promotion_piece]}"

        try:
            promo = self.driver.find_element(
                By.CSS_SELECTOR, f"div.{config.PROMOTION_WINDOW_CSS}"
            )
            promo.find_element(
                By.CSS_SELECTOR, f"div.{target_class}"
            ).click()
        except Exception:
            # Fallback: click the first option (queen)
            try:
                options = self.driver.find_elements(
                    By.CSS_SELECTOR,
                    f"div.{config.PROMOTION_WINDOW_CSS} div.{config.PIECE_CSS_CLASS}",
                )
                if options:
                    options[0].click()
            except Exception:
                pass
