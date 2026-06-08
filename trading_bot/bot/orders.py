import logging
from typing import Optional, Dict, Any
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.client import BinanceFuturesClient, TradingBotError, NetworkError
from bot.validators import validate_order_params

logger = logging.getLogger(__name__)

class OrderManager:
    """Manages order creation operations on Binance Futures Testnet."""

    def __init__(self, client_wrapper: BinanceFuturesClient) -> None:
        """Initializes OrderManager with a connected BinanceFuturesClient instance."""
        self.client_wrapper = client_wrapper

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None
    ) -> Dict[str, Any]:
        """Validates inputs and calls the Binance Futures API to create a new order.
        
        Args:
            symbol: Trading pair symbol (e.g. BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (LIMIT or MARKET)
            quantity: Quantity of the contract to trade
            price: Limit price (mandatory for LIMIT orders, must be None for MARKET)
            
        Returns:
            Dict containing the API response dictionary from Binance.
            
        Raises:
            ValidationError: If parameter validation fails.
            AuthenticationError: If API Keys are invalid.
            NetworkError: If a connection error occurs.
            TradingBotError: If the Binance API returns an error or placement fails.
        """
        # Validate and normalize parameters before sending API request
        validated = validate_order_params(
            symbol=symbol,
            quantity=quantity,
            side=side,
            order_type=order_type,
            price=price
        )
        
        target_symbol = validated["symbol"]
        target_quantity = validated["quantity"]
        target_side = validated["side"]
        target_type = validated["type"]
        target_price = validated["price"]

        # Ensure we have access to the underlying client
        client = self.client_wrapper.client

        # Log outbound API Request details
        logger.info(
            f"API REQUEST -> Place Futures Order: Symbol: {target_symbol} | "
            f"Side: {target_side} | Type: {target_type} | Quantity: {target_quantity}"
            f"{f' | Price: {target_price}' if target_price is not None else ''}"
        )

        # Build payload parameters
        payload: Dict[str, Any] = {
            "symbol": target_symbol,
            "side": target_side,
            "type": target_type,
            "quantity": target_quantity,
        }

        if target_type == "LIMIT":
            payload["price"] = str(target_price)
            payload["timeInForce"] = "GTC"  # Default Good 'Til Cancelled
            
        logger.debug(f"API Payload: {payload}")

        try:
            # Execute trade request
            response: Dict[str, Any] = client.futures_create_order(**payload)
            
            # Log successful API Response details
            logger.info(
                f"API RESPONSE -> Order Placed Successfully. OrderID: {response.get('orderId')} | "
                f"Status: {response.get('status')} | ClientOrderID: {response.get('clientOrderId')}"
            )
            logger.debug(f"Raw API Response: {response}")
            
            return response

        except BinanceAPIException as e:
            logger.error(
                f"API RESPONSE -> Binance API Exception: Code: {e.code} | Message: {e.message}"
            )
            # Re-raise as trading bot domain exception
            raise TradingBotError(f"Binance API rejected order: {e.message} (Code: {e.code})") from e

        except BinanceRequestException as e:
            logger.error(f"API RESPONSE -> Network Request Exception: {e}")
            raise NetworkError(f"Network error while placing order: {e}") from e

        except Exception as e:
            logger.error(f"API RESPONSE -> Unexpected Exception: {e}")
            raise TradingBotError(f"Unexpected error while placing order: {e}") from e
