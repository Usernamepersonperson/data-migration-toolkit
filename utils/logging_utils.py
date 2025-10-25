#!/usr/bin/env python3
"""
Logging Utilities

Logging and reporting utilities for the migration toolkit.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import json

class LoggingUtils:
    """Utility class for logging and reporting."""
    
    @staticmethod
    def setup_logging(log_level: str = "INFO", 
                      log_file: str = None,
                      log_format: str = None) -> logging.Logger:
        """Setup logging configuration."""
        
        if log_format is None:
            log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        
        # Configure logging level
        level = getattr(logging, log_level.upper(), logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(log_format)
        
        # Setup handlers
        handlers = []
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        handlers.append(console_handler)
        
        # File handler
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            handlers.append(file_handler)
        
        # Configure root logger
        logging.basicConfig(
            level=level,
            handlers=handlers,
            force=True
        )
        
        return logging.getLogger()
    
    @staticmethod
    def create_logger(name: str, log_file: str = None) -> logging.Logger:
        """Create a logger with specific name."""
        logger = logging.getLogger(name)
        
        if log_file:
            handler = logging.FileHandler(log_file)
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    @staticmethod
    def log_execution_summary(logger: logging.Logger, 
                            operation: str,
                            results: Dict[str, Any],
                            start_time: datetime,
                            end_time: datetime = None) -> None:
        """Log execution summary."""
        if end_time is None:
            end_time = datetime.now()
        
        duration = (end_time - start_time).total_seconds()
        
        logger.info(f"=== {operation} Execution Summary ===")
        logger.info(f"Operation: {operation}")
        logger.info(f"Start Time: {start_time.isoformat()}")
        logger.info(f"End Time: {end_time.isoformat()}")
        logger.info(f"Duration: {duration:.2f} seconds")
        
        # Log results
        for key, value in results.items():
            if isinstance(value, (int, float, str, bool)):
                logger.info(f"{key}: {value}")
            elif isinstance(value, dict):
                logger.info(f"{key}: {json.dumps(value, indent=2)}")
        
        logger.info("=" * 50)
    
    @staticmethod
    def create_progress_logger(logger: logging.Logger, 
                              total_items: int,
                              operation_name: str = "Processing") -> 'ProgressLogger':
        """Create a progress logger."""
        return ProgressLogger(logger, total_items, operation_name)

class ProgressLogger:
    """Progress logging utility."""
    
    def __init__(self, logger: logging.Logger, total_items: int, operation_name: str):
        self.logger = logger
        self.total_items = total_items
        self.operation_name = operation_name
        self.processed_items = 0
        self.start_time = datetime.now()
        self.last_log_time = self.start_time
    
    def update(self, increment: int = 1, message: str = None) -> None:
        """Update progress."""
        self.processed_items += increment
        
        # Log progress every 10% or every 30 seconds
        current_time = datetime.now()
        progress_percent = (self.processed_items / self.total_items) * 100
        
        should_log = (
            progress_percent % 10 == 0 or  # Every 10%
            (current_time - self.last_log_time).total_seconds() >= 30  # Every 30 seconds
        )
        
        if should_log:
            elapsed = (current_time - self.start_time).total_seconds()
            rate = self.processed_items / elapsed if elapsed > 0 else 0
            remaining = (self.total_items - self.processed_items) / rate if rate > 0 else 0
            
            log_message = f"{self.operation_name}: {self.processed_items}/{self.total_items} "
            log_message += f"({progress_percent:.1f}%) - Rate: {rate:.1f}/sec"
            log_message += f" - ETA: {remaining:.0f}s"
            
            if message:
                log_message += f" - {message}"
            
            self.logger.info(log_message)
            self.last_log_time = current_time
    
    def finish(self, message: str = None) -> None:
        """Finish progress logging."""
        total_time = (datetime.now() - self.start_time).total_seconds()
        rate = self.processed_items / total_time if total_time > 0 else 0
        
        finish_message = f"{self.operation_name} completed: {self.processed_items}/{self.total_items} "
        finish_message += f"in {total_time:.2f}s (Rate: {rate:.1f}/sec)"
        
        if message:
            finish_message += f" - {message}"
        
        self.logger.info(finish_message)
