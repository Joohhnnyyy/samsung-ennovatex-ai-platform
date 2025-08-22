import os
import time
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List, Union
from pathlib import Path

class LoggingManager:
    """
    Utility class for managing logging, monitoring, and telemetry.
    Provides structured logging, error tracking, and performance monitoring.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the logging manager with configuration.
        
        Args:
            config: Configuration dictionary for logging
        """
        # Default configuration
        self.config = {
            "log_dir": "logs",
            "log_level": "INFO",
            "log_format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "log_to_file": True,
            "log_to_console": True,
            "rotate_logs": True,
            "max_log_size_mb": 10,
            "max_log_backups": 5,
            "enable_request_logging": True,
            "enable_performance_logging": True,
            "enable_error_tracking": True,
            "anonymize_user_data": True
        }
        
        # Update with provided config
        if config:
            self.config.update(config)
        
        # Create log directory if it doesn't exist
        if self.config["log_to_file"]:
            os.makedirs(self.config["log_dir"], exist_ok=True)
        
        # Configure logging
        self._configure_logging()
        
        # Initialize counters and metrics
        self.request_count = 0
        self.error_count = 0
        self.start_time = time.time()
        self.modality_metrics = {
            "text": {"count": 0, "errors": 0, "total_latency": 0},
            "image": {"count": 0, "errors": 0, "total_latency": 0},
            "audio": {"count": 0, "errors": 0, "total_latency": 0},
            "video": {"count": 0, "errors": 0, "total_latency": 0},
            "multimodal": {"count": 0, "errors": 0, "total_latency": 0}
        }
        
        logging.info("LoggingManager initialized")
    
    def _configure_logging(self) -> None:
        """
        Configure the Python logging system based on the configuration.
        """
        log_level = getattr(logging, self.config["log_level"])
        log_format = self.config["log_format"]
        
        # Reset root logger
        for handler in logging.root.handlers[:]:  
            logging.root.removeHandler(handler)
        
        # Configure root logger
        logging.basicConfig(
            level=log_level,
            format=log_format,
            handlers=[]
        )
        
        # Add console handler if enabled
        if self.config["log_to_console"]:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(logging.Formatter(log_format))
            logging.root.addHandler(console_handler)
        
        # Add file handler if enabled
        if self.config["log_to_file"]:
            log_file = os.path.join(
                self.config["log_dir"],
                f"samsung_ai_{datetime.now().strftime('%Y%m%d')}.log"
            )
            
            if self.config["rotate_logs"]:
                from logging.handlers import RotatingFileHandler
                file_handler = RotatingFileHandler(
                    log_file,
                    maxBytes=self.config["max_log_size_mb"] * 1024 * 1024,
                    backupCount=self.config["max_log_backups"]
                )
            else:
                file_handler = logging.FileHandler(log_file)
                
            file_handler.setFormatter(logging.Formatter(log_format))
            logging.root.addHandler(file_handler)
    
    def log_request(self, 
                   endpoint: str, 
                   modality: str, 
                   request_data: Dict[str, Any], 
                   response_data: Dict[str, Any],
                   latency_ms: float,
                   status_code: int) -> None:
        """
        Log information about an API request.
        
        Args:
            endpoint: API endpoint that was called
            modality: Modality type (text, image, audio, video, multimodal)
            request_data: Request data (anonymized if configured)
            response_data: Response data
            latency_ms: Request latency in milliseconds
            status_code: HTTP status code
        """
        if not self.config["enable_request_logging"]:
            return
        
        # Increment request counter
        self.request_count += 1
        
        # Update modality metrics
        if modality in self.modality_metrics:
            self.modality_metrics[modality]["count"] += 1
            self.modality_metrics[modality]["total_latency"] += latency_ms
            if status_code >= 400:
                self.modality_metrics[modality]["errors"] += 1
                self.error_count += 1
        
        # Anonymize user data if configured
        if self.config["anonymize_user_data"]:
            request_data = self._anonymize_data(request_data)
        
        # Log request information
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "request_id": self.request_count,
            "endpoint": endpoint,
            "modality": modality,
            "status_code": status_code,
            "latency_ms": latency_ms,
            "request_data": request_data,
            "response_size": len(json.dumps(response_data)) if response_data else 0
        }
        
        # Log as structured data
        if status_code >= 400:
            logging.error(f"Request error: {json.dumps(log_data)}")
        else:
            logging.info(f"Request processed: {json.dumps(log_data)}")
    
    def log_error(self, 
                 error_type: str, 
                 error_message: str, 
                 context: Optional[Dict[str, Any]] = None,
                 stack_trace: Optional[str] = None) -> None:
        """
        Log an error with context information.
        
        Args:
            error_type: Type of error
            error_message: Error message
            context: Additional context information
            stack_trace: Stack trace if available
        """
        if not self.config["enable_error_tracking"]:
            return
        
        # Increment error counter
        self.error_count += 1
        
        # Anonymize context data if configured
        if context and self.config["anonymize_user_data"]:
            context = self._anonymize_data(context)
        
        # Log error information
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "error_id": self.error_count,
            "error_type": error_type,
            "error_message": error_message,
            "context": context,
            "stack_trace": stack_trace
        }
        
        # Log as structured data
        logging.error(f"Error occurred: {json.dumps(log_data)}")
    
    def log_performance(self, 
                       operation: str, 
                       latency_ms: float, 
                       memory_mb: Optional[float] = None,
                       additional_metrics: Optional[Dict[str, Any]] = None) -> None:
        """
        Log performance metrics for an operation.
        
        Args:
            operation: Name of the operation
            latency_ms: Operation latency in milliseconds
            memory_mb: Memory usage in MB
            additional_metrics: Additional performance metrics
        """
        if not self.config["enable_performance_logging"]:
            return
        
        # Log performance information
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "latency_ms": latency_ms
        }
        
        if memory_mb is not None:
            log_data["memory_mb"] = memory_mb
        
        if additional_metrics:
            log_data.update(additional_metrics)
        
        # Log as structured data
        logging.info(f"Performance metrics: {json.dumps(log_data)}")
    
    def get_metrics(self, timeframe: Optional[str] = None) -> Dict[str, Any]:
        """
        Get aggregated metrics for the specified timeframe.
        
        Args:
            timeframe: Timeframe for metrics (e.g., 'hour', 'day', 'week')
                      If None, returns all-time metrics
            
        Returns:
            Dictionary containing aggregated metrics
        """
        # Calculate uptime
        uptime_seconds = time.time() - self.start_time
        
        # Calculate overall metrics
        overall_metrics = {
            "total_requests": self.request_count,
            "total_errors": self.error_count,
            "error_rate": (self.error_count / self.request_count) if self.request_count > 0 else 0,
            "uptime_seconds": uptime_seconds,
            "requests_per_second": self.request_count / uptime_seconds if uptime_seconds > 0 else 0
        }
        
        # Calculate modality-specific metrics
        modality_metrics = {}
        for modality, metrics in self.modality_metrics.items():
            if metrics["count"] > 0:
                modality_metrics[modality] = {
                    "request_count": metrics["count"],
                    "error_count": metrics["errors"],
                    "error_rate": metrics["errors"] / metrics["count"],
                    "avg_latency_ms": metrics["total_latency"] / metrics["count"]
                }
            else:
                modality_metrics[modality] = {
                    "request_count": 0,
                    "error_count": 0,
                    "error_rate": 0,
                    "avg_latency_ms": 0
                }
        
        # Combine metrics
        return {
            "overall": overall_metrics,
            "by_modality": modality_metrics,
            "timeframe": timeframe or "all_time"
        }
    
    def _anonymize_data(self, data: Union[Dict[str, Any], List[Any]]) -> Union[Dict[str, Any], List[Any]]:
        """
        Anonymize sensitive data in the input.
        
        Args:
            data: Data to anonymize
            
        Returns:
            Anonymized data
        """
        # This is a simple implementation - in a real system, this would be more sophisticated
        if isinstance(data, dict):
            result = {}
            for key, value in data.items():
                # Check if key suggests sensitive data
                if any(sensitive in key.lower() for sensitive in ["user", "password", "token", "key", "secret", "auth", "credential"]):
                    result[key] = "[REDACTED]"
                elif isinstance(value, (dict, list)):
                    result[key] = self._anonymize_data(value)
                else:
                    result[key] = value
            return result
        elif isinstance(data, list):
            return [self._anonymize_data(item) if isinstance(item, (dict, list)) else item for item in data]
        else:
            return data
    
    def update_config(self, config_updates: Dict[str, Any]) -> None:
        """
        Update the logging manager configuration.
        
        Args:
            config_updates: Dictionary containing configuration updates
        """
        self.config.update(config_updates)
        
        # Reconfigure logging if relevant settings changed
        if any(key in config_updates for key in ["log_level", "log_format", "log_to_file", "log_to_console", "rotate_logs", "max_log_size_mb", "max_log_backups"]):
            self._configure_logging()
            logging.info("Logging configuration updated")
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get the current logging manager configuration.
        
        Returns:
            Dictionary containing the current configuration
        """
        return self.config
    
    def get_log_files(self) -> List[str]:
        """
        Get a list of available log files.
        
        Returns:
            List of log file paths
        """
        if not self.config["log_to_file"]:
            return []
        
        log_dir = Path(self.config["log_dir"])
        if not log_dir.exists():
            return []
        
        return [str(f) for f in log_dir.glob("*.log")]
