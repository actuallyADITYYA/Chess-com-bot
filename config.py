# config.py — Centralized settings for the chess.com bot

# --- Stockfish ---
STOCKFISH_PATH = "/opt/homebrew/bin/stockfish"  # macOS ARM; adjust if needed
STOCKFISH_DEPTH = 18
STOCKFISH_SKILL_LEVEL = 20       # 0–20, 20 is strongest
STOCKFISH_MOVE_TIME_MS = 500     # time limit per move in ms
STOCKFISH_THREADS = 2
STOCKFISH_HASH_MB = 128

# --- Browser ---
CHESS_COM_URL = "https://www.chess.com/play/online"
HEADLESS = False
CHROME_PROFILE_PATH = None  # set to reuse a logged-in Chrome profile

# --- Timing ---
POLL_INTERVAL_S = 0.3            # seconds between board-state polls
MOVE_DELAY_MIN_S = 0.2           # minimum delay before making a move
MOVE_DELAY_MAX_S = 1.5           # maximum delay (randomized)
OPPONENT_MOVE_TIMEOUT_S = 300    # max seconds to wait for opponent

# --- Chess.com DOM selectors ---
BOARD_SELECTOR = "wc-chess-board"         # custom element tag
PIECE_CSS_CLASS = "piece"                 # all pieces share this class
SQUARE_CLASS_PREFIX = "square-"           # position: "square-54" = e4
HIGHLIGHT_CSS_CLASS = "highlight"         # last-move highlight squares
FLIPPED_CSS_CLASS = "flipped"             # present when playing black
PROMOTION_WINDOW_CSS = "promotion-window"

# --- Piece class → FEN character ---
PIECE_MAP = {
    "wp": "P", "wn": "N", "wb": "B", "wr": "R", "wq": "Q", "wk": "K",
    "bp": "p", "bn": "n", "bb": "b", "br": "r", "bq": "q", "bk": "k",
}

# --- Square coordinate helpers ---
NUM_TO_FILE = {1: "a", 2: "b", 3: "c", 4: "d", 5: "e", 6: "f", 7: "g", 8: "h"}
FILE_TO_NUM = {v: k for k, v in NUM_TO_FILE.items()}
