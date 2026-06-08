import os
import sys
import argparse
from typing import List
from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient, TradingBotError, AuthenticationError
from bot.orders import OrderManager
from bot.validators import ValidationError

def parse_args(args: List[str]) -> argparse.Namespace:
    """Parses command-line arguments for trading bot order placements."""
    parser = argparse.ArgumentParser(
        description="Binance Futures USDT-M Testnet CLI Trading Bot",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "-s", "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g. BTCUSDT, ETHUSDT)"
    )
    parser.add_argument(
        "-d", "--side",
        type=str,
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side (BUY or SELL)"
    )
    parser.add_argument(
        "-t", "--type",
        type=str,
        required=True,
        choices=["LIMIT", "MARKET", "limit", "market"],
        help="Order type (LIMIT or MARKET)"
    )
    parser.add_argument(
        "-q", "--quantity",
        type=float,
        required=True,
        help="Order quantity in base asset units"
    )
    parser.add_argument(
        "-p", "--price",
        type=float,
        default=None,
        help="Limit order execution price (required only for LIMIT orders)"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Output debug logging to console and file"
    )
    return parser.parse_args(args)

def main() -> None:
    """Main execution path for CLI trading bot."""
    # Load settings from .env file
    load_dotenv()

    # Parse inputs
    args = parse_args(sys.argv[1:])

    # Setup the logging handlers (rotating file + stream)
    setup_logging()
    
    import logging
    logger = logging.getLogger("trading_bot")
    
    # Handle debug flag
    if args.debug:
        # Get root logger and update both root and local logger level
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        for handler in root_logger.handlers:
            handler.setLevel(logging.DEBUG)
        logger.setLevel(logging.DEBUG)
        logger.debug("Debug logging level enabled.")

    logger.info("Initializing trading command from CLI args...")

    # Load credentials
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        logger.error(
            "API Credentials missing. "
            "Please create a .env file containing BINANCE_API_KEY and BINANCE_API_SECRET."
        )
        print(
            "\n[Error] Missing API credentials.\n"
            "Please copy .env.example to .env and configure your Binance Futures Testnet keys.",
            file=sys.stderr
        )
        sys.exit(1)

    try:
        # Establish connection with testnet
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        client.connect()

        # Run ordering pipeline
        manager = OrderManager(client)
        response = manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price
        )

        # Output readable result to console stdout
        print("\n" + "=" * 50)
        print("               ORDER PLACEMENT SUCCESS")
        print("=" * 50)
        print(f"Symbol:          {response.get('symbol')}")
        print(f"Order ID:        {response.get('orderId')}")
        print(f"Client OrderID:  {response.get('clientOrderId')}")
        print(f"Side:            {response.get('side')}")
        print(f"Type:            {response.get('type')}")
        print(f"Status:          {response.get('status')}")
        print(f"Quantity (Orig): {response.get('origQty')}")
        # Only show price if it is a non-zero LIMIT price
        price_str = response.get('price')
        if price_str and float(price_str) > 0:
            print(f"Limit Price:     {price_str}")
        print(f"Time In Force:   {response.get('timeInForce')}")
        print("=" * 50)
        print("Please check logs/trading.log for the full API response.\n")
        sys.exit(0)

    except ValidationError as e:
        logger.error(f"CLI validation error: {e}")
        print(f"\n[Validation Error] {e}", file=sys.stderr)
        sys.exit(1)
        
    except AuthenticationError as e:
        logger.error(f"CLI authentication error: {e}")
        print(f"\n[Authentication Error] {e}", file=sys.stderr)
        sys.exit(1)
        
    except TradingBotError as e:
        logger.error(f"CLI trading error: {e}")
        print(f"\n[Trading Error] {e}", file=sys.stderr)
        sys.exit(1)
        
    except Exception as e:
        logger.exception("An unhandled exception occurred in the CLI layer.")
        print(f"\n[Unexpected Error] {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
