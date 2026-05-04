# main.py — Entry point and game loop for the chess.com bot

from __future__ import annotations

import time
import traceback

import chess
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

import config
from board_reader import BoardReader
from engine import ChessEngine
from move_maker import MoveMaker


# ------------------------------------------------------------------
# Browser setup
# ------------------------------------------------------------------

def setup_driver() -> webdriver.Chrome:
    opts = Options()

    if config.HEADLESS:
        opts.add_argument("--headless")

    # Basic anti-detection flags
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)

    if config.CHROME_PROFILE_PATH:
        opts.add_argument(f"--user-data-dir={config.CHROME_PROFILE_PATH}")

    driver = webdriver.Chrome(options=opts)

    # Hide navigator.webdriver
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"},
    )
    return driver


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def wait_for_board(reader: BoardReader, timeout: int = 120):
    """Block until the chess board appears on the page."""
    start = time.time()
    while time.time() - start < timeout:
        try:
            reader.find_board()
            return
        except Exception:
            time.sleep(1)
    raise TimeoutError("Chess board not found within timeout")


def wait_for_opponent_move(
    reader: BoardReader,
    last_highlights: list[str],
    timeout: float | None = None,
) -> list[str]:
    """Poll until the highlighted squares change (opponent moved)."""
    if timeout is None:
        timeout = config.OPPONENT_MOVE_TIMEOUT_S

    start = time.time()
    while time.time() - start < timeout:
        current = reader.get_last_move_squares()
        if current != last_highlights and len(current) >= 2:
            return current
        if reader.detect_game_over():
            return last_highlights
        time.sleep(config.POLL_INTERVAL_S)

    raise TimeoutError("Opponent did not move within timeout")


def infer_opponent_move(
    board: chess.Board,
    new_pieces_fen: str,
    highlights: list[str],
) -> chess.Move | None:
    """
    Figure out which legal move the opponent just made.

    Primary strategy: brute-force all legal moves and compare the resulting
    piece-placement FEN against what the DOM shows.
    Fallback: try highlight squares as from/to.
    """
    print(f"    [dbg] highlights={highlights}  expected_turn={'w' if board.turn else 'b'}")
    print(f"    [dbg] current pieces: {board.fen().split()[0]}")
    print(f"    [dbg] new DOM pieces: {new_pieces_fen}")

    # Attempt 1: compare resulting FEN pieces for every legal move
    for move in board.legal_moves:
        test = board.copy()
        test.push(move)
        if test.fen().split()[0] == new_pieces_fen:
            return move

    # Attempt 2: match highlighted squares to a legal move
    if len(highlights) >= 2:
        for from_sq in highlights:
            for to_sq in highlights:
                if from_sq == to_sq:
                    continue
                try:
                    move = chess.Move(
                        chess.parse_square(from_sq),
                        chess.parse_square(to_sq),
                    )
                    if move in board.legal_moves:
                        return move
                    for promo in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT):
                        pm = chess.Move(
                            chess.parse_square(from_sq),
                            chess.parse_square(to_sq),
                            promotion=promo,
                        )
                        if pm in board.legal_moves:
                            return pm
                except Exception:
                    continue

    return None


# ------------------------------------------------------------------
# Game loop
# ------------------------------------------------------------------

def game_loop(
    reader: BoardReader,
    maker: MoveMaker,
    engine: ChessEngine,
):
    print("[*] Waiting for board...")
    wait_for_board(reader)

    our_color = reader.get_player_color()
    print(f"[*] Playing as {'White' if our_color == chess.WHITE else 'Black'}")

    engine.reset()
    move_count = 0
    last_highlights: list[str] = []

    # --- If we are White, make the first move ---
    if our_color == chess.WHITE:
        print("[*] Our turn (White). Computing...")
        best = engine.get_best_move()
        if best:
            print(f"[>] Suggested: {best.uci()}  — press Enter to play")
            input()
            maker.make_move(best)
            engine.push_move(best)
            move_count += 1
            time.sleep(0.5)
            last_highlights = reader.get_last_move_squares()

    # --- Main loop ---
    while True:
        if reader.detect_game_over() or engine.is_game_over():
            print("[*] Game over!")
            break

        # Wait for opponent
        print("[*] Waiting for opponent...")
        try:
            new_highlights = wait_for_opponent_move(reader, last_highlights)
        except TimeoutError:
            print("[!] Opponent timed out or game ended")
            break

        if reader.detect_game_over():
            print("[*] Game over!")
            break

        # Read DOM and infer the opponent's move
        new_fen = reader.read_board_fen(turn=our_color)
        new_pieces = new_fen.split()[0]

        opp_move = infer_opponent_move(engine.board, new_pieces, new_highlights)

        if opp_move:
            print(f"[<] Opponent played: {opp_move.uci()}")
            engine.push_move(opp_move)
            move_count += 1
        else:
            print("[!] Could not infer opponent move — syncing from DOM FEN")
            full_fen = reader.read_board_fen(turn=our_color)
            try:
                engine.set_position_fen(full_fen)
            except ValueError:
                print(f"[!] Invalid FEN from DOM: {full_fen}")
                break
            move_count += 1

        last_highlights = new_highlights

        if reader.detect_game_over() or engine.is_game_over():
            print("[*] Game over!")
            break

        # Our turn
        print("[*] Our turn. Computing...")
        best = engine.get_best_move()
        if best is None:
            print("[*] No moves available — game over.")
            break

        print(f"[>] Suggested: {best.uci()}  — press Enter to play")
        input()
        maker.make_move(best)
        engine.push_move(best)
        move_count += 1

        time.sleep(0.5)
        last_highlights = reader.get_last_move_squares()


# ------------------------------------------------------------------
# Entry point
# ------------------------------------------------------------------

def main():
    driver = setup_driver()
    try:
        print(f"[*] Opening {config.CHESS_COM_URL}")
        driver.get(config.CHESS_COM_URL)

        print("[*] Log in and start a game in the browser.")
        print("[*] Press Enter here once the board is visible...")
        input()

        reader = BoardReader(driver)
        maker = MoveMaker(driver)
        engine = ChessEngine()

        game_loop(reader, maker, engine)

    except KeyboardInterrupt:
        print("\n[*] Interrupted.")
    except Exception as exc:
        print(f"[!] Error: {exc}")
        traceback.print_exc()

    print("[*] Bot stopped. Browser left open — close it manually or Ctrl-C.")
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n[*] Closing browser...")
        driver.quit()


if __name__ == "__main__":
    main()
