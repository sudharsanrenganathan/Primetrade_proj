import sys
import argparse
import logging
from bot.logging_config import setup_logging
from bot.client import BinanceClient, BinanceClientError
from bot.orders import OrderManager
from bot.validators import ValidationError

logger = logging.getLogger(__name__)


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        description='Binance Futures Trading Bot',
        epilog="""
Examples:
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
        """
    )
    
    parser.add_argument('--symbol', type=str, required=True, help='Trading pair (e.g., BTCUSDT)')
    parser.add_argument('--side', type=str, required=True, choices=['BUY', 'SELL', 'buy', 'sell'], help='Order side')
    parser.add_argument('--type', type=str, required=True, choices=['MARKET', 'LIMIT', 'market', 'limit'], help='Order type')
    parser.add_argument('--quantity', type=str, required=True, help='Order quantity')
    parser.add_argument('--price', type=str, required=False, help='Order price (required for LIMIT)')
    
    return parser


def print_order_summary(symbol: str, side: str, order_type: str, 
                       quantity: str, price: str = None) -> None:
    """Print order request summary."""
    print("\n" + "="*50)
    print("ORDER REQUEST")
    print("="*50)
    print(f"Symbol:    {symbol}")
    print(f"Side:      {side}")
    print(f"Type:      {order_type}")
    print(f"Quantity:  {quantity}")
    if price:
        print(f"Price:     {price}")
    print("="*50 + "\n")


def main():
    """Main entry point."""
    setup_logging()
    logger.info("Trading bot started")
    
    parser = create_parser()
    args = parser.parse_args()
    
    try:
        print_order_summary(args.symbol, args.side.upper(), args.type.upper(), args.quantity, args.price)
        
        logger.info("Initializing client")
        client = BinanceClient()
        order_manager = OrderManager(client)
        
        logger.info("Placing order")
        response = order_manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price
        )
        
        print(order_manager.format_order_response(response))
        print("\n✓ Order placed successfully!\n")
        
        logger.info("Order completed")
        return 0
        
    except ValidationError as e:
        print(f"\n✗ Validation Error: {str(e)}\n")
        logger.error(f"Validation error: {str(e)}")
        return 1
    
    except BinanceClientError as e:
        print(f"\n✗ API Error: {str(e)}\n")
        logger.error(f"API error: {str(e)}")
        return 1
    
    except KeyboardInterrupt:
        print("\n\nCancelled by user\n")
        logger.info("Cancelled by user")
        return 1
    
    except Exception as e:
        print(f"\n✗ Error: {str(e)}\n")
        logger.exception("Unexpected error")
        return 1


if __name__ == '__main__':
    sys.exit(main())
