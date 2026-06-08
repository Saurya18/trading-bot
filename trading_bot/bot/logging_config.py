import os
import logging
from logging.handlers import RotatingFileHandler

def setup_logging(log_dir: str = "logs", log_file: str = "trading.log") -> None:
    """Configures the application logger.
    
    Sets up a clean console logger and a detailed, rotating file logger to capture 
    all requests, responses, and errors.
    """
    # Create logs directory if it doesn't exist relative to the bot execution root
    if not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
        
    log_path = os.path.join(log_dir, log_file)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Prevent duplicate handlers if setup_logging is invoked multiple times
    if root_logger.hasHandlers():
        root_logger.handlers.clear()
        
    # File formatter has timestamp, level, caller info, and log message
    file_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] [%(name)s] (%(filename)s:%(lineno)d) - %(message)s"
    )
    
    # Console formatter displays clean, concise information for CLI output
    console_formatter = logging.Formatter(
        "[%(levelname)s] %(message)s"
    )
    
    # File handler: rotates at 5MB, keeping 3 historic log files
    file_handler = RotatingFileHandler(log_path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)  # Detailed logs written to file
    file_handler.setFormatter(file_formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)  # User only sees info/warnings/errors in CLI
    console_handler.setFormatter(console_formatter)
    
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # Suppress verbose connection logs from underlying library dependencies
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)
    # python-binance uses standard requests or websockets, keep it clean
    logging.getLogger("binance").setLevel(logging.WARNING)
