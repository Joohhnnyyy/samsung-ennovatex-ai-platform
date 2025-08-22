"""
Performance Tracker for Samsung EnnovateX AI Platform

This module provides utilities for tracking and analyzing performance metrics
such as latency, throughput, memory usage, and success rates across different
modalities and models.
"""

import time
import uuid
import logging
import threading
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
import json
import os
import numpy as np

class PerformanceTracker:
    """
    Tracks performance metrics for the AI platform.
    
    This class provides methods to record and analyze performance metrics
    for different modalities, models, and tasks. It supports tracking latency,
    memory usage, throughput, and success rates.
    
    Attributes:
        config (Dict[str, Any]): Configuration parameters
        logger: Logger instance
        metrics (Dict[str, Any]): In-memory storage of metrics
        lock (threading.Lock): Thread lock for concurrent access
    """
    
    def __init__(self, config: Dict[str, Any], logger=None):
        """
        Initialize the performance tracker.
        
        Args:
            config: Configuration dictionary with settings
            logger: Logger instance for tracking operations
        """
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self.metrics = {
            "requests": [],
            "models": {},
            "modalities": {
                "text": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0},
                "image": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0},
                "audio": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0},
                "video": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0},
                "multimodal": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0}
            },
            "tasks": {},
            "overall": {
                "total_requests": 0,
                "successful_requests": 0,
                "total_latency": 0,
                "total_memory": 0,
                "start_time": time.time()
            }
        }
        self.lock = threading.Lock()
        
        # Create metrics directory if it doesn't exist
        self.metrics_dir = config.get("metrics_directory", "logs/metrics")
        os.makedirs(self.metrics_dir, exist_ok=True)
        
        # Set up periodic metrics saving if enabled
        save_interval = config.get("metrics_save_interval", 300)  # Default: 5 minutes
        if save_interval > 0:
            self._start_periodic_save(save_interval)
        
        self.logger.info("PerformanceTracker initialized")
    
    def start_request(self, modality: str, task: str, model_name: Optional[str] = None) -> str:
        """
        Start tracking a new request.
        
        Args:
            modality: The modality being used (text, image, audio, video, multimodal)
            task: The specific task being performed
            model_name: Optional name of the model being used
            
        Returns:
            A unique request ID for tracking this request
        """
        request_id = str(uuid.uuid4())
        
        with self.lock:
            # Create a new request entry
            request_entry = {
                "id": request_id,
                "modality": modality,
                "task": task,
                "model": model_name,
                "start_time": time.time(),
                "end_time": None,
                "latency": None,
                "memory_usage": None,
                "success": None,
                "error": None
            }
            
            # Add to requests list, keeping only recent requests in memory
            max_requests = self.config.get("max_in_memory_requests", 1000)
            self.metrics["requests"].append(request_entry)
            if len(self.metrics["requests"]) > max_requests:
                self.metrics["requests"] = self.metrics["requests"][-max_requests:]
            
            # Update overall metrics
            self.metrics["overall"]["total_requests"] += 1
            
            # Update modality metrics
            if modality in self.metrics["modalities"]:
                self.metrics["modalities"][modality]["total_requests"] += 1
            else:
                self.metrics["modalities"][modality] = {
                    "total_requests": 1,
                    "successful_requests": 0,
                    "total_latency": 0,
                    "total_memory": 0
                }
            
            # Update task metrics
            if task in self.metrics["tasks"]:
                self.metrics["tasks"][task]["total_requests"] += 1
            else:
                self.metrics["tasks"][task] = {
                    "total_requests": 1,
                    "successful_requests": 0,
                    "total_latency": 0,
                    "total_memory": 0
                }
            
            # Update model metrics if provided
            if model_name:
                if model_name in self.metrics["models"]:
                    self.metrics["models"][model_name]["total_requests"] += 1
                else:
                    self.metrics["models"][model_name] = {
                        "total_requests": 1,
                        "successful_requests": 0,
                        "total_latency": 0,
                        "total_memory": 0
                    }
        
        return request_id
    
    def end_request(self, request_id: str, success: bool, latency: Optional[float] = None, 
                   memory_usage: Optional[float] = None, error: Optional[str] = None) -> None:
        """
        End tracking for a request and record its metrics.
        
        Args:
            request_id: The unique ID returned by start_request
            success: Whether the request was successful
            latency: The processing time in seconds (calculated if not provided)
            memory_usage: The memory used in MB
            error: Error message if the request failed
        """
        with self.lock:
            # Find the request entry
            request_entry = None
            for req in self.metrics["requests"]:
                if req["id"] == request_id:
                    request_entry = req
                    break
            
            if not request_entry:
                self.logger.warning(f"Request ID {request_id} not found in metrics")
                return
            
            # Update request entry
            end_time = time.time()
            request_entry["end_time"] = end_time
            request_entry["success"] = success
            
            if latency is None:
                latency = end_time - request_entry["start_time"]
            request_entry["latency"] = latency
            
            request_entry["memory_usage"] = memory_usage
            request_entry["error"] = error
            
            # Get request details
            modality = request_entry["modality"]
            task = request_entry["task"]
            model_name = request_entry["model"]
            
            # Update overall metrics
            if success:
                self.metrics["overall"]["successful_requests"] += 1
            self.metrics["overall"]["total_latency"] += latency
            if memory_usage is not None:
                self.metrics["overall"]["total_memory"] += memory_usage
            
            # Update modality metrics
            if modality in self.metrics["modalities"]:
                if success:
                    self.metrics["modalities"][modality]["successful_requests"] += 1
                self.metrics["modalities"][modality]["total_latency"] += latency
                if memory_usage is not None:
                    self.metrics["modalities"][modality]["total_memory"] += memory_usage
            
            # Update task metrics
            if task in self.metrics["tasks"]:
                if success:
                    self.metrics["tasks"][task]["successful_requests"] += 1
                self.metrics["tasks"][task]["total_latency"] += latency
                if memory_usage is not None:
                    self.metrics["tasks"][task]["total_memory"] += memory_usage
            
            # Update model metrics if provided
            if model_name and model_name in self.metrics["models"]:
                if success:
                    self.metrics["models"][model_name]["successful_requests"] += 1
                self.metrics["models"][model_name]["total_latency"] += latency
                if memory_usage is not None:
                    self.metrics["models"][model_name]["total_memory"] += memory_usage
    
    def get_metrics(self, timeframe: Optional[str] = None, modality: Optional[str] = None, 
                   task: Optional[str] = None, model_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get performance metrics, optionally filtered by parameters.
        
        Args:
            timeframe: Time period to include (e.g., '1h', '24h', '7d', 'all')
            modality: Filter by specific modality
            task: Filter by specific task
            model_name: Filter by specific model
            
        Returns:
            Dictionary of aggregated metrics
        """
        with self.lock:
            # Filter requests by timeframe if specified
            filtered_requests = self.metrics["requests"]
            if timeframe and timeframe != 'all':
                cutoff_time = self._get_cutoff_time(timeframe)
                filtered_requests = [req for req in filtered_requests if req["start_time"] >= cutoff_time]
            
            # Further filter by modality, task, and model if specified
            if modality:
                filtered_requests = [req for req in filtered_requests if req["modality"] == modality]
            if task:
                filtered_requests = [req for req in filtered_requests if req["task"] == task]
            if model_name:
                filtered_requests = [req for req in filtered_requests if req["model"] == model_name]
            
            # Calculate aggregated metrics
            total_requests = len(filtered_requests)
            successful_requests = sum(1 for req in filtered_requests if req["success"])
            
            # Calculate latency statistics
            latencies = [req["latency"] for req in filtered_requests if req["latency"] is not None]
            avg_latency = np.mean(latencies) if latencies else 0
            p50_latency = np.percentile(latencies, 50) if latencies else 0
            p95_latency = np.percentile(latencies, 95) if latencies else 0
            p99_latency = np.percentile(latencies, 99) if latencies else 0
            
            # Calculate memory usage statistics
            memory_usages = [req["memory_usage"] for req in filtered_requests if req["memory_usage"] is not None]
            avg_memory = np.mean(memory_usages) if memory_usages else 0
            peak_memory = np.max(memory_usages) if memory_usages else 0
            
            # Calculate throughput
            if filtered_requests:
                start_time = min(req["start_time"] for req in filtered_requests)
                end_time = max(req["end_time"] for req in filtered_requests if req["end_time"] is not None)
                duration = end_time - start_time if end_time > start_time else 1  # Avoid division by zero
                throughput = total_requests / duration
            else:
                throughput = 0
            
            # Prepare the result
            result = {
                "total_requests": total_requests,
                "successful_requests": successful_requests,
                "success_rate": successful_requests / total_requests if total_requests > 0 else 0,
                "latency": {
                    "average": avg_latency,
                    "p50": p50_latency,
                    "p95": p95_latency,
                    "p99": p99_latency
                },
                "memory": {
                    "average": avg_memory,
                    "peak": peak_memory
                },
                "throughput": throughput
            }
            
            # Add breakdown by modality if not filtered by modality
            if not modality:
                modality_breakdown = {}
                for mod in self.metrics["modalities"]:
                    mod_requests = [req for req in filtered_requests if req["modality"] == mod]
                    if mod_requests:
                        mod_total = len(mod_requests)
                        mod_successful = sum(1 for req in mod_requests if req["success"])
                        mod_latencies = [req["latency"] for req in mod_requests if req["latency"] is not None]
                        mod_avg_latency = np.mean(mod_latencies) if mod_latencies else 0
                        
                        modality_breakdown[mod] = {
                            "total_requests": mod_total,
                            "successful_requests": mod_successful,
                            "success_rate": mod_successful / mod_total if mod_total > 0 else 0,
                            "average_latency": mod_avg_latency
                        }
                result["modality_breakdown"] = modality_breakdown
            
            return result
    
    def _get_cutoff_time(self, timeframe: str) -> float:
        """
        Calculate the cutoff time based on the specified timeframe.
        
        Args:
            timeframe: Time period (e.g., '1h', '24h', '7d')
            
        Returns:
            Timestamp representing the cutoff time
        """
        now = time.time()
        
        if timeframe.endswith('m'):
            minutes = int(timeframe[:-1])
            return now - (minutes * 60)
        elif timeframe.endswith('h'):
            hours = int(timeframe[:-1])
            return now - (hours * 3600)
        elif timeframe.endswith('d'):
            days = int(timeframe[:-1])
            return now - (days * 86400)
        else:
            # Default to 24 hours if format is not recognized
            self.logger.warning(f"Unrecognized timeframe format: {timeframe}, defaulting to 24h")
            return now - 86400
    
    def save_metrics(self) -> str:
        """
        Save current metrics to a JSON file.
        
        Returns:
            Path to the saved metrics file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"metrics_{timestamp}.json"
        filepath = os.path.join(self.metrics_dir, filename)
        
        with self.lock:
            # Create a copy of metrics for saving
            metrics_copy = {
                "timestamp": timestamp,
                "overall": self.metrics["overall"].copy(),
                "modalities": {k: v.copy() for k, v in self.metrics["modalities"].items()},
                "tasks": {k: v.copy() for k, v in self.metrics["tasks"].items()},
                "models": {k: v.copy() for k, v in self.metrics["models"].items()}
            }
            
            # Don't save the full request list to avoid huge files
            # Instead, save summary statistics about recent requests
            recent_requests = self.metrics["requests"][-100:]  # Last 100 requests
            metrics_copy["recent_requests_summary"] = {
                "count": len(recent_requests),
                "success_rate": sum(1 for req in recent_requests if req["success"]) / len(recent_requests) if recent_requests else 0,
                "avg_latency": np.mean([req["latency"] for req in recent_requests if req["latency"] is not None]) if recent_requests else 0
            }
        
        # Save to file
        with open(filepath, 'w') as f:
            json.dump(metrics_copy, f, indent=2)
        
        self.logger.info(f"Metrics saved to {filepath}")
        return filepath
    
    def _start_periodic_save(self, interval: int) -> None:
        """
        Start a background thread to periodically save metrics.
        
        Args:
            interval: Time between saves in seconds
        """
        def save_periodically():
            while True:
                time.sleep(interval)
                try:
                    self.save_metrics()
                except Exception as e:
                    self.logger.error(f"Error saving metrics: {str(e)}")
        
        save_thread = threading.Thread(target=save_periodically, daemon=True)
        save_thread.start()
        self.logger.info(f"Started periodic metrics saving every {interval} seconds")
    
    def reset_metrics(self) -> None:
        """
        Reset all metrics to initial state.
        """
        with self.lock:
            # Save current metrics before resetting
            self.save_metrics()
            
            # Reset metrics
            self.metrics = {
                "requests": [],
                "models": {},
                "modalities": {
                    "text": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0},
                    "image": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0},
                    "audio": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0},
                    "video": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0},
                    "multimodal": {"total_requests": 0, "successful_requests": 0, "total_latency": 0, "total_memory": 0}
                },
                "tasks": {},
                "overall": {
                    "total_requests": 0,
                    "successful_requests": 0,
                    "total_latency": 0,
                    "total_memory": 0,
                    "start_time": time.time()
                }
            }
        
        self.logger.info("Metrics reset")
    
    def update_config(self, new_config: Dict[str, Any]) -> None:
        """
        Update the tracker configuration.
        
        Args:
            new_config: New configuration parameters
        """
        self.config.update(new_config)
        self.logger.info(f"Updated PerformanceTracker config: {new_config}")
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get the current tracker configuration.
        
        Returns:
            Current configuration dictionary
        """
        return self.config
