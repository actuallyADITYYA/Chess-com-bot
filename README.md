# chess-bot

A Python bot that plays chess on [chess.com](https://www.chess.com) using browser automation and the Stockfish engine.

It reads the board state directly from the DOM, computes the best move via Stockfish, and clicks to play it — all in a real Chrome browser session.

## How it works

1. Opens Chrome and navigates to chess.com
2. You log in and start a game manually
3. The bot detects the board, your color, and the current position
4. Each turn it suggests a move and waits for you to confirm (press Enter)
5. It clicks the move on the board, then waits for the opponent

## Prerequisites

- **Python 3.9+**
- **Google Chrome** installed
- **Stockfish** chess engine

Install Stockfish:

```bash
# macOS
brew install stockfish

# Ubuntu/Debian
sudo apt install stockfish

# Windows — download from https://stockfishchess.org/download/
```

## Setup

```bash
git clone https://github.com/ActuallyAdityya/chess-bot.git
cd chess-bot
pip install -r requirements.txt
```

Verify the Stockfish path in `config.py` matches your system:

```python
STOCKFISH_PATH = "/opt/homebrew/bin/stockfish"  # macOS ARM
# STOCKFISH_PATH = "/usr/bin/stockfish"         # Linux
# STOCKFISH_PATH = "C:/stockfish/stockfish.exe" # Windows
```

## Usage

```bash
python main.py
```

1. A Chrome window opens to chess.com
2. Log in to your account and start a game
3. Switch to the terminal and press **Enter**
4. The bot prints each suggested move — press **Enter** to confirm and play it
5. After the game, the browser stays open. Press **Ctrl-C** to close it.

## Configuration

All settings are in [`config.py`](config.py):

| Setting | Default | Description |
|---|---|---|
| `STOCKFISH_PATH` | `/opt/homebrew/bin/stockfish` | Path to Stockfish binary |
| `STOCKFISH_SKILL_LEVEL` | `20` | Engine strength (0–20) |
| `STOCKFISH_MOVE_TIME_MS` | `500` | Time per move in ms (lower for bullet) |
| `MOVE_DELAY_MIN_S` | `0.2` | Min random delay before clicking |
| `MOVE_DELAY_MAX_S` | `1.5` | Max random delay before clicking |
| `CHROME_PROFILE_PATH` | `None` | Reuse a logged-in Chrome profile |

## Project structure

```
├── main.py            # Entry point and game loop
├── board_reader.py    # Reads board state from chess.com DOM
├── move_maker.py      # Clicks squares to execute moves
├── engine.py          # Stockfish wrapper
├── config.py          # All settings
└── requirements.txt   # Python dependencies
```

## License

[MIT](LICENSE)
