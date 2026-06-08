import logging
from typing import Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger(__name__)

class TradingBotError(Exception):
    """Base exception for all trading bot runtime errors."""
    pass

class AuthenticationError(TradingBotError):
    """Raised when authentication with the Binance API fails (e.g. invalid API keys)."""
    pass

class NetworkError(TradingBotError):
    """Raised when network or connectivity issues occur."""
    pass

class BinanceFuturesClient:
    """Wrapper around the python-binance client, configured for USDT-M Futures Testnet."""
    
    def __init__(self, api_key: str, api_secret: str) -> None:
        """Initializes the wrapper. Connection is established via connect()."""
        if not api_key or not api_secret:
            raise AuthenticationError(
                "Binance API Key and Secret are required. "
                "Ensure they are defined in your environment or .env file."
            )
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip()
        self._client: Optional[Client] = None

    def connect(self) -> None:
        """Initializes client and validates credentials.
        
        Raises:
            AuthenticationError: If credentials or signature verification fails.
            NetworkError: If the server cannot be reached.
            TradingBotError: For other Binance API exceptions.
        """
        logger.info("Initializing Binance Futures Client (USDT-M Testnet)...")
        try:
            # Initialize standard Client with testnet flag
            self._client = Client(
                api_key=self.api_key,
                api_secret=self.api_secret,
                testnet=True
            )
            
            logger.info("Verifying connectivity and credentials against Futures Testnet endpoint...")
            # Ping the Futures endpoint to ensure network path is clear
            self._client.futures_ping()
            
            # Fetch basic account info to verify API Key permissions and validity
            account_info = self._client.futures_account()
            
            logger.info("Successfully connected to Binance Futures Testnet.")
            
            # Log some account telemetry at DEBUG level
            assets = account_info.get("assets", [])
            usdt_asset = next((asset for asset in assets if asset["asset"] == "USDT"), None)
            if usdt_asset:
                logger.debug(
                    f"Testnet USDT Balance - Total Wallet: {usdt_asset.get('walletBalance')}, "
                    f"Unrealized PnL: {usdt_asset.get('unrealizedProfit')}"
                )
            
        except BinanceAPIException as e:
            logger.error(f"Binance API Exception during connection: {e.message} (Code: {e.code})")
            # Handle common authentication codes:
            # -1002 (UNAUTHORIZED), -2008 (REST_API_KEY_INVALID), -2014 (BAD_API_KEY_FMT), -2015 (REJECTED_MBX_KEY)
            if e.code in (-1002, -2008, -2014, -2015, -1022):
                raise AuthenticationError(
                    f"Authentication failed. Please verify API keys. (Binance Error: {e.message})"
                ) from e
            raise TradingBotError(f"Binance API Error during initialization: {e.message}") from e
            
        except BinanceRequestException as e:
            logger.error(f"Network request failed: {e}")
            raise NetworkError(f"Failed to communicate with Binance Testnet: {e}") from e
            
        except Exception as e:
            logger.error(f"Unexpected error establishing client connection: {e}")
            raise TradingBotError(f"Unexpected connectivity failure: {e}") from e

    @property
    def client(self) -> Client:
        """Returns the underlying binance Client instance.
        
        Raises:
            TradingBotError: If connect() was not successfully called beforehand.
        """
        if self._client is None:
            raise TradingBotError("Client is not initialized. Please call connect() first.")
        return self._client
