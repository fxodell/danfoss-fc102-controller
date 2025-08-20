"""
Logging configuration for Danfoss FC102 Controller
"""

import logging
import logging.handlers
import os
from datetime import datetime

def setup_logging(log_level=logging.INFO, log_to_file=True, log_dir="logs"):
    """
    Setup logging configuration
    
    Args:
        log_level: Logging level (default: INFO)
        log_to_file: Whether to log to file (default: True)
        log_dir: Directory for log files (default: "logs")
    """
    
    # Create logs directory if it doesn't exist
    if log_to_file and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # File handler (if enabled)
    if log_to_file:
        # Create log filename with timestamp
        log_filename = f"fc102_controller_{datetime.now().strftime('%Y%m%d')}.log"
        log_filepath = os.path.join(log_dir, log_filename)
        
        # Rotating file handler (10MB max, keep 5 files)
        file_handler = logging.handlers.RotatingFileHandler(
            log_filepath,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # Set specific logger levels
    # Reduce pymodbus logging noise
    logging.getLogger('pymodbus').setLevel(logging.WARNING)
    logging.getLogger('pymodbus.client').setLevel(logging.WARNING)
    
    # Set our application loggers
    logging.getLogger('__main__').setLevel(log_level)
    logging.getLogger('gui').setLevel(log_level)
    logging.getLogger('modbus').setLevel(log_level)
    
    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info("Logging configuration completed")
    logger.info(f"Log level: {logging.getLevelName(log_level)}")
    if log_to_file:
        logger.info(f"Log file: {log_filepath}")

def get_logger(name):
    """
    Get a logger with the specified name
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)
