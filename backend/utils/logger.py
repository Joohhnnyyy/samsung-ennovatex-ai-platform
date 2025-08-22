"""
Logger for Samsung EnnovateX AI Platform

This module provides a centralized logging system for the platform,
with support for different log levels, file and console output,
and structured logging for better analysis.
"""

import logging
import os
import sys
import json
from datetime import datetime
from typing import Dict, Any, Optional, Union
import traceback

class Logger:
    """
    Centralized logging system for the Samsung EnnovateX AI Platform.
    
    This class provides methods for logging messages at different levels,
    with support for both file and console output. It also includes
    structured logging capabilities for better analysis and filtering.
    
    Attributes:
        config (Dict[str, Any]): Configuration parameters
        logger: Logger instance
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the logger with the provided configuration.
        
        Args:
            config: Configuration dictionary with settings for the logger
        """
        self.config = config
        self.logger = logging.getLogger("samsung_ennovatex")
        
        # Set the log level
        log_level_str = config.get("log_level", "INFO").upper()
        log_level = getattr(logging, log_level_str, logging.INFO)
        self.logger.setLevel(log_level)
        
        # Clear any existing handlers
        if self.logger.handlers:
            self.logger.handlers.clear()
        
        # Create log directory if it doesn't exist
        log_dir = config.get("log_directory", "logs")
        os.makedirs(log_dir, exist_ok=True)
        
        # Configure console handler if enabled
        if config.get("log_to_console", True):
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(log_level)
            console_format = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(console_format)
            self.logger.addHandler(console_handler)
        
        # Configure file handler if enabled
        if config.get("log_to_file", True):
            log_filename = config.get("log_filename", f"samsung_ennovatex_{datetime.now().strftime('%Y%m%d')}.log")
            log_filepath = os.path.join(log_dir, log_filename)
            
            file_handler = logging.FileHandler(log_filepath)
            file_handler.setLevel(log_level)
            file_format = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(file_format)
            self.logger.addHandler(file_handler)
        
        # Log initialization
        self.info(f"Logger initialized with level {log_level_str}")
    
    def debug(self, message: str, **kwargs) -> None:
        """
        Log a debug message.
        
        Args:
            message: The message to log
            **kwargs: Additional context to include in structured logging
        """
        self._log(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs) -> None:
        """
        Log an info message.
        
        Args:
            message: The message to log
            **kwargs: Additional context to include in structured logging
        """
        self._log(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs) -> None:
        """
        Log a warning message.
        
        Args:
            message: The message to log
            **kwargs: Additional context to include in structured logging
        """
        self._log(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, exc_info: Optional[bool] = False, **kwargs) -> None:
        """
        Log an error message.
        
        Args:
            message: The message to log
            exc_info: Whether to include exception information
            **kwargs: Additional context to include in structured logging
        """
        self._log(logging.ERROR, message, exc_info=exc_info, **kwargs)
    
    def critical(self, message: str, exc_info: Optional[bool] = True, **kwargs) -> None:
        """
        Log a critical message.
        
        Args:
            message: The message to log
            exc_info: Whether to include exception information
            **kwargs: Additional context to include in structured logging
        """
        self._log(logging.CRITICAL, message, exc_info=exc_info, **kwargs)
    
    def _log(self, level: int, message: str, exc_info: Optional[bool] = False, **kwargs) -> None:
        """
        Internal method to handle logging with structured context.
        
        Args:
            level: The log level
            message: The message to log
            exc_info: Whether to include exception information
            **kwargs: Additional context to include in structured logging
        """
        # If structured logging is enabled, format the message with context
        if self.config.get("structured_logging", False) and kwargs:
            try:
                context_str = json.dumps(kwargs)
                message = f"{message} | Context: {context_str}"
            except Exception:
                # If JSON serialization fails, fall back to simple string representation
                context_str = str(kwargs)
                message = f"{message} | Context: {context_str}"
        
        # Log the message
        self.logger.log(level, message, exc_info=exc_info)
    
    def exception(self, message: str, **kwargs) -> None:
        """
        Log an exception message with traceback.
        
        Args:
            message: The message to log
            **kwargs: Additional context to include in structured logging
        """
        self._log(logging.ERROR, message, exc_info=True, **kwargs)
    
    def log_request(self, request_method: str, request_path: str, status_code: int, 
                   latency: float, user_id: Optional[str] = None) -> None:
        """
        Log an API request with relevant details.
        
        Args:
            request_method: HTTP method (GET, POST, etc.)
            request_path: Request path
            status_code: HTTP status code
            latency: Request processing time in seconds
            user_id: Optional user identifier
        """
        context = {
            "method": request_method,
            "path": request_path,
            "status_code": status_code,
            "latency": latency
        }
        
        if user_id:
            context["user_id"] = user_id
        
        # Determine log level based on status code
        if status_code >= 500:
            self.error(f"Request failed: {request_method} {request_path}", **context)
        elif status_code >= 400:
            self.warning(f"Request error: {request_method} {request_path}", **context)
        else:
            self.info(f"Request: {request_method} {request_path}", **context)
    
    def log_model_usage(self, model_name: str, task: str, success: bool, 
                       latency: float, error: Optional[str] = None) -> None:
        """
        Log model usage details.
        
        Args:
            model_name: Name of the model used
            task: Task performed by the model
            success: Whether the model execution was successful
            latency: Processing time in seconds
            error: Error message if the execution failed
        """
        context = {
            "model": model_name,
            "task": task,
            "success": success,
            "latency": latency
        }
        
        if error:
            context["error"] = error
            self.error(f"Model execution failed: {model_name} ({task})", **context)
        else:
            self.info(f"Model executed: {model_name} ({task})", **context)
    
    def update_config(self, new_config: Dict[str, Any]) -> None:
        """
        Update the logger configuration.
        
        Args:
            new_config: New configuration parameters
        """
        # Store old values for comparison
        old_level = self.config.get("log_level", "INFO").upper()
        old_console = self.config.get("log_to_console", True)
        old_file = self.config.get("log_to_file", True)
        
        # Update config
        self.config.update(new_config)
        
        # Check if we need to reinitialize the logger
        new_level = self.config.get("log_level", "INFO").upper()
        new_console = self.config.get("log_to_console", True)
        new_file = self.config.get("log_to_file", True)
        
        if (new_level != old_level or new_console != old_console or new_file != old_file):
            # Reinitialize with new config
            self.__init__(self.config)
        else:
            self.info("Logger configuration updated")
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get the current logger configuration.
        
        Returns:
            Current configuration dictionary
        """
        return self.config


def get_logger(config: Dict[str, Any]) -> Logger:
    """
    Factory function to create or retrieve a logger instance.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Logger instance
    """
    return Logger(config)


def log_exception(logger: Logger, exc: Exception, context: Optional[Dict[str, Any]] = None) -> None:
    """
    Helper function to log an exception with full traceback and context.
    
    Args:
        logger: Logger instance
        exc: The exception to log
        context: Additional context information
    """
    exc_type, exc_value, exc_traceback = sys.exc_info()
    tb_str = ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    
    log_context = {"traceback": tb_str}
    if context:
        log_context.update(context)
    
    logger.error(f"Exception: {str(exc)}", **log_context)
