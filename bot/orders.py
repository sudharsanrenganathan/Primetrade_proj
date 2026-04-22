import logging
from typing import Dict, Any
from bot.client import BinanceClient, BinanceClientError
from bot.validators import validate_order_params, ValidationError

logger = logging.getLogger(__name__)


class OrderManager:
    """Manages order placement workflow."""
    
    def __init__(self, client: BinanceClient):
        """Initialize with Binance client."""
        self.client = client
        logger.info("OrderManager initialized")
    
    def place_order(self, symbol: str, side: str, order_type: str,
                   quantity: str, price: str = None) -> Dict[str, Any]:
        """Place an order with validation."""
        logger.info(f"Processing order: {order_type} {side} {quantity} {symbol}")
        
        # Validate parameters
        validated_params = validate_order_params(symbol, side, order_type, quantity, price)
        
        # Place order via API
        try:
            response = self.client.place_order(
                symbol=validated_params['symbol'],
                side=validated_params['side'],
                order_type=validated_params['type'],
                quantity=validated_params['quantity'],
                price=validated_params.get('price')
            )
            
            logger.info(f"Order placed: {response.get('orderId')}")
            return response
            
        except BinanceClientError as e:
            logger.error(f"Order failed: {str(e)}")
            raise
    
    def format_order_response(self, response: Dict[str, Any]) -> str:
        """Format order response for display."""
        order_id = response.get('orderId', 'N/A')
        status = response.get('status', 'N/A')
        executed_qty = response.get('executedQty', '0')
        avg_price = response.get('avgPrice', response.get('price', 'N/A'))
        
        output = [
            "\n" + "="*50,
            "ORDER CONFIRMATION",
            "="*50,
            f"Order ID:       {order_id}",
            f"Status:         {status}",
            f"Executed Qty:   {executed_qty}",
            f"Avg Price:      {avg_price}",
            "="*50
        ]
        
        return "\n".join(output)
