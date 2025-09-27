# Command-line interface for the trading bot
import argparse
import os
import logging
from dotenv import load_dotenv
from bot import BasicBot
from utils import setup_logging

def parse_args():
    p = argparse.ArgumentParser(prog='trading-bot', description='Simplified Binance Futures Trading Bot (Testnet)')
    sub = p.add_subparsers(dest='cmd', required=True)

    # place
    sp = sub.add_parser('place', help='Place an order (market or limit)')
    sp.add_argument('--symbol', required=True, help='Trading pair e.g., BTCUSDT')
    sp.add_argument('--side', required=True, choices=['BUY', 'SELL'], help='BUY or SELL')
    sp.add_argument('--type', required=True, choices=['MARKET', 'LIMIT'], help='Order type')
    sp.add_argument('--quantity', required=True, type=float, help='Quantity to trade')
    sp.add_argument('--price', type=float, help='Price (required for LIMIT)')
    sp.add_argument('--timeInForce', default='GTC', help='Time in force for LIMIT')
    sp.add_argument('--simulate', action='store_true', help='Simulate only (do not send)')

    # status
    s2 = sub.add_parser('status', help='Query order status')
    s2.add_argument('--symbol', required=True)
    s2.add_argument('--orderId', type=int)
    s2.add_argument('--origClientOrderId', type=str)

    # cancel
    s3 = sub.add_parser('cancel', help='Cancel an order')
    s3.add_argument('--symbol', required=True)
    s3.add_argument('--orderId', type=int)
    s3.add_argument('--origClientOrderId', type=str)

    # twap
    s4 = sub.add_parser('twap', help='TWAP order (sliced market orders)')
    s4.add_argument('--symbol', required=True)
    s4.add_argument('--side', required=True, choices=['BUY', 'SELL'])
    s4.add_argument('--quantity', required=True, type=float)
    s4.add_argument('--slices', type=int, default=5)
    s4.add_argument('--interval', type=int, default=10, help='Seconds between slices')
    s4.add_argument('--simulate', action='store_true', help='Simulate TWAP without sending real orders')

    return p.parse_args()

def load_config():
    load_dotenv()
    key = os.environ.get('BINANCE_API_KEY')
    secret = os.environ.get('BINANCE_API_SECRET')
    base = os.environ.get('BASE_URL') or 'https://testnet.binancefuture.com'
    if not key or not secret:
        raise SystemExit('Please set BINANCE_API_KEY and BINANCE_API_SECRET in your environment or .env file')
    return key, secret, base

def main():
    args = parse_args()
    setup_logging()
    logger = logging.getLogger('trading-bot')
    key, secret, base = load_config()
    bot = BasicBot(api_key=key, api_secret=secret, base_url=base)

    if args.cmd == 'place':
        if args.type == 'LIMIT' and args.price is None:
            raise SystemExit('LIMIT order requires --price')
        if args.simulate:
            logger.info('Simulating order: %s %s %s %s', args.side, args.type, args.quantity, args.price)
        else:
            if args.type == 'MARKET':
                resp = bot.place_market_order(symbol=args.symbol, side=args.side, quantity=args.quantity)
            else:
                resp = bot.place_limit_order(symbol=args.symbol, side=args.side, quantity=args.quantity, price=args.price, timeInForce=args.timeInForce)
            print('Order response:')
            print(resp)

    elif args.cmd == 'status':
        resp = bot.get_order(symbol=args.symbol, orderId=args.orderId, origClientOrderId=args.origClientOrderId)
        print('Order status:')
        print(resp)

    elif args.cmd == 'cancel':
        resp = bot.cancel_order(symbol=args.symbol, orderId=args.orderId, origClientOrderId=args.origClientOrderId)
        print('Cancel response:')
        print(resp)

    elif args.cmd == 'twap':
        resp = bot.twap(symbol=args.symbol, side=args.side, total_quantity=args.quantity, slices=args.slices, interval_seconds=args.interval, simulate=args.simulate)
        print('TWAP result:')
        print(resp)

if __name__ == '__main__':
    main()
