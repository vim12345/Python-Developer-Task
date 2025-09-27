#!/bin/bash
# Examples (make this executable: chmod +x run_examples.sh)
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
python cli.py place --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 60000
python cli.py twap --symbol BTCUSDT --side BUY --quantity 0.01 --slices 5 --interval 10 --simulate
