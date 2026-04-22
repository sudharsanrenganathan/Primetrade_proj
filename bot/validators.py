import logging

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_symbol(symbol: str) -> None:
    """Validate trading symbol format."""
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol cannot be empty")
    
    if not symbol.strip():
        raise ValidationError("Symbol cannot be empty")
    
    if not symbol.isalnum():
        raise ValidationError("Symbol must contain only alphanumeric characters")
    
    logger.debug(f"Symbol validation passed: {symbol}")


def validate_side(side: str) -> None:
    """Validate order side (BUY or SELL)."""
    valid_sides = ['BUY', 'SELL']
    
    if not side or not isinstance(side, str):
        raise ValidationError("Side must be a non-empty string")
    
    if side.upper() not in valid_sides:
        raise ValidationError(f"Side must be BUY or SELL, got: {side}")
    
    logger.debug(f"Side validation passed: {side.upper()}")


def validate_order_type(order_type: str) -> None:
    """Validate order type (MARKET or LIMIT)."""
    valid_types = ['MARKET', 'LIMIT']
    
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Order type must be a non-empty string")
    
    if order_type.upper() not in valid_types:
        raise ValidationError(f"Order type must be MARKET or LIMIT, got: {order_type}")
    
    logger.debug(f"Order type validation passed: {order_type.upper()}")


def validate_quantity(quantity: str) -> float:
    """Validate and convert quantity to float."""
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity must be a valid number, got: {quantity}")
    
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than zero, got: {qty}")
    
    logger.debug(f"Quantity validation passed: {qty}")
    return qty


def validate_price(price: str) -> float:
    """Validate and convert price to float."""
    try:
        prc = float(price)
    except (ValueError, TypeError):
        raise ValidationError(f"Price must be a valid number, got: {price}")
    
    if prc <= 0:
        raise ValidationError(f"Price must be greater than zero, got: {prc}")
    
    logger.debug(f"Price validation passed: {prc}")
    return prc


def validate_order_params(symbol: str, side: str, order_type: str, 
                         quantity: str, price: str = None) -> dict:
    """Validate all order parameters and return validated dict."""
    validate_symbol(symbol)
    validate_side(side)
    validate_order_type(order_type)
    
    validated_qty = validate_quantity(quantity)
    
    params = {
        'symbol': symbol.upper(),
        'side': side.upper(),
        'type': order_type.upper(),
        'quantity': validated_qty
    }
    
    if order_type.upper() == 'LIMIT':
        if price is None:
            raise ValidationError("Price is required for LIMIT orders")
        validated_price = validate_price(price)
        params['price'] = validated_price
    
    logger.info(f"All parameters validated: {params}")
    return params
