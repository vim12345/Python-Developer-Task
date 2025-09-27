# Simplified Binance Futures Trading Bot (Testnet)

This project implements a reusable Python trading bot (BasicBot) that can place Market and Limit orders
on Binance Futures Testnet (USDT-M). It uses Binance REST API with HMAC-SHA256 signing and includes:

- A reusable `BasicBot` class for signed REST calls.
- CLI wrapper (`cli.py`) to accept validated command-line input.
- TWAP helper (simple implementation) to place time-weighted slices (optional simulate mode).
- Robust logging (console + rotating file).
- Example `.env` file and `requirements.txt`.

**This project was created according to the "Python Developer Task" you uploaded.** fileciteturn0file0

---
## What is included
- `bot.py` : Core `BasicBot` class (signing, requests, order methods).
- `cli.py` : Command-line interface to place orders / query / cancel / TWAP.
- `utils.py`: Logging setup helper.
- `requirements.txt`: Python dependencies (requests, python-dotenv).
- `.env.example`: Example environment variables (API keys, base url).
- `.gitignore`
- `run_examples.sh`: Example CLI commands.
- `logs/` : log directory (created at runtime).
- `README.md` : this file.

---
## Quick setup (step-by-step)

1. Clone or unzip this project to your machine.
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # on Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and fill in your **Testnet** API credentials:
   ```
   cp .env.example .env
   # then edit .env with your API key/secret; do NOT commit .env
   ```
   Use the Testnet base URL `https://testnet.binancefuture.com` (already provided in `.env.example`).
5. Run commands with the CLI (examples below).

---
## Usage examples

Place a MARKET order (buy):
```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Place a LIMIT order (sell):
```bash
python cli.py place --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 60000
```

Query order status:
```bash
python cli.py status --symbol BTCUSDT --orderId 12345678
```

Cancel order:
```bash
python cli.py cancel --symbol BTCUSDT --orderId 12345678
```

Run TWAP (simulate):
```bash
python cli.py twap --symbol BTCUSDT --side BUY --quantity 0.01 --slices 5 --interval 10 --simulate
```

---
## Notes & safety
- **Only use Testnet keys** while testing. This code signs requests using HMAC-SHA256 (standard Binance approach).
- The library **does not** store keys in code; use `.env` or environment variables.
- Logs (requests/responses/errors) are written to `logs/trading_bot.log`.
- This implementation is educational and simplified; review Binance API docs before using on mainnet.

---
## Questions / Next steps
If you'd like, I can:
- Add OCO / Stop-Limit order support.
- Provide a small web UI (Streamlit) or a richer CLI (prompt-based).
- Add unit tests and CI config.
