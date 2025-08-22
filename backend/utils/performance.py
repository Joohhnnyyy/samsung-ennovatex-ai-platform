import time
import psutil
import torch
import logging
import numpy as np
from typing import Dict, Any, List, Optional, Union, Callable
from functools import wraps

logger = logging.getLogger(__name__)

class PerformanceTracker:
    """Utility for tracking and analyzing model performance metrics."""
    
    def __init__(self):
        """
        Initialize the performance tracker.
        """
        self.metrics = {
            "latency": [],
            "memory_usage": [],
            "throughput": [],
            "requests": 0,
            "errors": 0,
            "modality_metrics": {
                "text": {"count": 0, "latency": []},
                "image": {"count": 0, "latency": []},
                "audio": {"count": 0, "latency": []},
                "video": {"count": 0, "latency": []},
                "multimodal": {"count": 0, "latency": []}
            }
        }
        
        # Track start time for uptime calculation
        self.start_time = time.time()
        
        logger.info("Initialized PerformanceTracker")
    
    def track_request(self, modality: str, latency_ms: Optional[float] = None, success: bool = True) -> None:
        """
        Track a request and its performance metrics.
        
        Args:
            modality: Type of request (text, image, audio, video, multimodal)
            latency_ms: Request latency in milliseconds
            success: Whether the request was successful
        """
        # Increment request counter
        self.metrics["requests"] += 1
        
        # Track errors
        if not success:
            self.metrics["errors"] += 1
            return
        
        # Track latency if provided
        if latency_ms is not None:
            self.metrics["latency"].append(latency_ms)
            
            # Track modality-specific metrics
            if modality in self.metrics["modality_metrics"]:
                self.metrics["modality_metrics"][modality]["count"] += 1
                self.metrics["modality_metrics"][modality]["latency"].append(latency_ms)
        
        # Track memory usage
        if torch.cuda.is_available():
            memory_used = torch.cuda.memory_allocated() / (1024 ** 2)  # MB
        else:
            memory_used = psutil.Process().memory_info().rss / (1024 ** 2)  # MB
        
        self.metrics["memory_usage"].append(memory_used)
        
        # Calculate throughput (requests per second)
        uptime = time.time() - self.start_time
        if uptime > 0:
            throughput = self.metrics["requests"] / uptime
            self.metrics["throughput"] = [throughput]
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get the current performance metrics.
        
        Returns:
            Dictionary with performance metrics
        """
        metrics = {}
        
        # Calculate latency statistics
        if self.metrics["latency"]:
            metrics["latency"] = {
                "mean_ms": np.mean(self.metrics["latency"]),
                "median_ms": np.median(self.metrics["latency"]),
                "p95_ms": np.percentile(self.metrics["latency"], 95) if len(self.metrics["latency"]) >= 20 else None,
                "p99_ms": np.percentile(self.metrics["latency"], 99) if len(self.metrics["latency"]) >= 100 else None,
                "min_ms": min(self.metrics["latency"]),
                "max_ms": max(self.metrics["latency"])
            }
        
        # Calculate memory usage statistics
        if self.metrics["memory_usage"]:
            metrics["memory_usage"] = {
                "mean_mb": np.mean(self.metrics["memory_usage"]),
                "max_mb": max(self.metrics["memory_usage"])
            }
        
        # Add throughput
        if self.metrics["throughput"]:
            metrics["throughput"] = {
                "requests_per_second": self.metrics["throughput"][-1]
            }
        
        # Add request counts
        metrics["requests"] = {
            "total": self.metrics["requests"],
            "errors": self.metrics["errors"],
            "success_rate": (self.metrics["requests"] - self.metrics["errors"]) / self.metrics["requests"] * 100 if self.metrics["requests"] > 0 else 0
        }
        
        # Add modality-specific metrics
        metrics["modality_metrics"] = {}
        for modality, data in self.metrics["modality_metrics"].items():
            if data["count"] > 0:
                metrics["modality_metrics"][modality] = {
                    "count": data["count"],
                    "mean_latency_ms": np.mean(data["latency"]) if data["latency"] else None
                }
        
        # Add uptime
        metrics["uptime_seconds"] = time.time() - self.start_time
        
        return metrics
    
    def reset_metrics(self) -> None:
        """
        Reset all metrics except for uptime.
        """
        self.metrics = {
            "latency": [],
            "memory_usage": [],
            "throughput": [],
            "requests": 0,
            "errors": 0,
            "modality_metrics": {
                "text": {"count": 0, "latency": []},
                "image": {"count": 0, "latency": []},
                "audio": {"count": 0, "latency": []},
                "video": {"count": 0, "latency": []},
                "multimodal": {"count": 0, "latency": []}
            }
        }
        
        logger.info("Reset performance metrics")


def track_performance(modality: str):
    """
    Decorator for tracking performance of endpoint functions.
    
    Args:
        modality: Type of request (text, image, audio, video, multimodal)
    
    Returns:
        Decorated function
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get performance tracker from app state
            from fastapi import Request
            request = next((arg for arg in args if isinstance(arg, Request)), None)
            
            if request is None:
                # If no request object is found, just call the function
                return await func(*args, **kwargs)
            
            tracker = request.app.state.performance_tracker
            
            # Start timing
            start_time = time.time()
            success = True
            
            try:
                # Call the original function
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                # Calculate latency
                latency_ms = (time.time() - start_time) * 1000
                
                # Track request
                tracker.track_request(modality, latency_ms, success)
        
        return wrapper
    
    return decorator
