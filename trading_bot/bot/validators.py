import re
from typing import Optional

class ValidationError(Exception):
    """Raised when input validation for trading orders fails."""
    pass

# Binance USDT-M Futures symbols typically match e.g. BTCUSDT, ETHUSDT, 1000SHIBUSDT
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{3,20}USDT$")

def validate_symbol(symbol: str) -> str:
    """Validates that the symbol is an uppercase USDT-M futures symbol.
    
    Returns the sanitized uppercase symbol string.
    """
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    
    sanitized = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(sanitized):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must be uppercase alphanumeric ending with USDT (e.g. BTCUSDT)."
        )
    return sanitized

def validate_quantity(quantity: float) -> float:
    """Validates that the order quantity is a positive float."""
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity '{quantity}' must be a numeric value.")
        
    if qty <= 0:
        raise ValidationError(f"Quantity must be strictly greater than 0. Got: {qty}")
        
    return qty

def validate_side(side: str) -> str:
    """Validates that the trade side is either BUY or SELL.
    
    Returns the normalized uppercase string ('BUY' or 'SELL').
    """
    if not side:
        raise ValidationError("Side cannot be empty.")
        
    sanitized = side.strip().upper()
    if sanitized not in ("BUY", "SELL"):
        raise ValidationError(f"Invalid side '{side}'. Must be either 'BUY' or 'SELL'.")
        
    return sanitized

def validate_order_type(order_type: str) -> str:
    """Validates that the order type is either LIMIT or MARKET.
    
    Returns the normalized uppercase string ('LIMIT' or 'MARKET').
    """
    if not order_type:
        raise ValidationError("Order type cannot be empty.")
        
    sanitized = order_type.strip().upper()
    if sanitized not in ("LIMIT", "MARKET"):
        raise ValidationError(f"Invalid order type '{order_type}'. Must be either 'LIMIT' or 'MARKET'.")
        
    return sanitized

def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """Validates the order price depending on the order type.
    
    - For LIMIT orders: Price is mandatory and must be a positive number.
    - For MARKET orders: Price must be None or omitted.
    """
    normalized_type = validate_order_type(order_type)
    
    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            val = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Price '{price}' must be a numeric value.")
            
        if val <= 0:
            raise ValidationError(f"Price must be greater than 0 for LIMIT orders. Got: {val}")
        return val
        
    elif normalized_type == "MARKET":
        if price is not None:
            raise ValidationError("Price should not be specified for MARKET orders.")
        return None
        
    return None

def validate_order_params(
    symbol: str,
    quantity: float,
    side: str,
    order_type: str,
    price: Optional[float] = None
) -> dict:
    """Validates all trading parameters together.
    
    Returns a dictionary of cleaned/validated values or raises ValidationError.
    """
    validated_symbol = validate_symbol(symbol)
    validated_qty = validate_quantity(quantity)
    validated_side = validate_side(side)
    validated_type = validate_order_type(order_type)
    validated_price = validate_price(price, validated_type)
    
    return {
        "symbol": validated_symbol,
        "quantity": validated_qty,
        "side": validated_side,
        "type": validated_type,
        "price": validated_price,
    }
