"""
Model Manager for Samsung EnnovateX AI Platform

This module provides utilities for loading, caching, and managing
foundation models across different modalities.
"""

import os
import json
import shutil
import hashlib
from typing import Dict, Any, List, Optional, Union, Callable
import time
import threading
from datetime import datetime
import logging

class ModelManager:
    """
    Manages foundation models for the AI platform.
    
    This class provides methods to load, cache, and manage models
    across different modalities. It supports model versioning,
    caching, and memory management.
    
    Attributes:
        config (Dict[str, Any]): Configuration parameters
        logger: Logger instance
        models (Dict[str, Any]): Dictionary of loaded models
        lock (threading.Lock): Thread lock for concurrent access
    """
    
    def __init__(self, config: Dict[str, Any], logger=None):
        """
        Initialize the model manager.
        
        Args:
            config: Configuration dictionary with settings
            logger: Logger instance for tracking operations
        """
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self.models = {}
        self.lock = threading.Lock()
        
        # Create cache directory if it doesn't exist
        self.cache_dir = config.get("model_cache_directory", "model_cache")
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # Load model registry if it exists
        self.registry_path = os.path.join(self.cache_dir, "model_registry.json")
        self.registry = self._load_registry()
        
        # Initialize memory tracking
        self.max_memory = config.get("max_memory_usage", 0)  # 0 means no limit
        self.current_memory_usage = 0
        
        self.logger.info("ModelManager initialized")
    
    def _load_registry(self) -> Dict[str, Any]:
        """
        Load the model registry from disk.
        
        Returns:
            Dictionary containing model registry information
        """
        if os.path.exists(self.registry_path):
            try:
                with open(self.registry_path, 'r') as f:
                    registry = json.load(f)
                self.logger.info(f"Loaded model registry with {len(registry)} entries")
                return registry
            except Exception as e:
                self.logger.error(f"Error loading model registry: {str(e)}")
                return {}
        else:
            self.logger.info("Model registry not found, creating new one")
            return {}
    
    def _save_registry(self) -> None:
        """
        Save the model registry to disk.
        """
        try:
            with open(self.registry_path, 'w') as f:
                json.dump(self.registry, f, indent=2)
            self.logger.info("Model registry saved")
        except Exception as e:
            self.logger.error(f"Error saving model registry: {str(e)}")
    
    def get_model(self, model_name: str, modality: str, task: Optional[str] = None,
                 version: Optional[str] = None, **kwargs) -> Any:
        """
        Get a model by name, loading it if necessary.
        
        Args:
            model_name: Name of the model to get
            modality: Modality of the model (text, image, audio, video)
            task: Optional specific task the model will be used for
            version: Optional specific version of the model
            **kwargs: Additional parameters for model loading
            
        Returns:
            The loaded model
            
        Raises:
            ValueError: If the model cannot be loaded
        """
        # Generate a unique key for this model configuration
        model_key = self._generate_model_key(model_name, modality, task, version)
        
        with self.lock:
            # Check if model is already loaded
            if model_key in self.models:
                self.logger.info(f"Using cached model: {model_key}")
                # Update last access time
                self.models[model_key]["last_accessed"] = time.time()
                return self.models[model_key]["model"]
            
            # Check if we need to free memory before loading a new model
            if self.max_memory > 0:
                self._manage_memory()
            
            # Load the model
            try:
                model_info = self._load_model(model_name, modality, task, version, **kwargs)
                model = model_info["model"]
                memory_usage = model_info.get("memory_usage", 0)
                
                # Store the model in cache
                self.models[model_key] = {
                    "model": model,
                    "name": model_name,
                    "modality": modality,
                    "task": task,
                    "version": version,
                    "memory_usage": memory_usage,
                    "loaded_at": time.time(),
                    "last_accessed": time.time(),
                    "usage_count": 0
                }
                
                # Update memory usage tracking
                self.current_memory_usage += memory_usage
                
                # Update registry
                if model_name not in self.registry:
                    self.registry[model_name] = {
                        "modality": modality,
                        "versions": []
                    }
                
                # Add version info if not already present
                version_info = {
                    "version": version or "default",
                    "last_used": datetime.now().isoformat(),
                    "tasks": [task] if task else []
                }
                
                # Check if this version already exists in registry
                version_exists = False
                for v in self.registry[model_name]["versions"]:
                    if v["version"] == (version or "default"):
                        v["last_used"] = datetime.now().isoformat()
                        if task and task not in v["tasks"]:
                            v["tasks"].append(task)
                        version_exists = True
                        break
                
                if not version_exists:
                    self.registry[model_name]["versions"].append(version_info)
                
                self._save_registry()
                
                return model
                
            except Exception as e:
                self.logger.error(f"Error loading model {model_name}: {str(e)}")
                raise ValueError(f"Failed to load model {model_name}: {str(e)}")
    
    def _load_model(self, model_name: str, modality: str, task: Optional[str] = None,
                   version: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        Load a model from disk or download it.
        
        This is a placeholder method that should be implemented by specific
        adapter classes for each modality.
        
        Args:
            model_name: Name of the model to load
            modality: Modality of the model
            task: Optional specific task
            version: Optional specific version
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with model and metadata
            
        Raises:
            NotImplementedError: This base method should be overridden
        """
        # This is a placeholder. In a real implementation, this would be overridden
        # by specific adapter classes for each modality.
        raise NotImplementedError("Model loading must be implemented by adapter classes")
    
    def _generate_model_key(self, model_name: str, modality: str, task: Optional[str] = None,
                          version: Optional[str] = None) -> str:
        """
        Generate a unique key for a model configuration.
        
        Args:
            model_name: Name of the model
            modality: Modality of the model
            task: Optional specific task
            version: Optional specific version
            
        Returns:
            A unique string key
        """
        key_parts = [model_name, modality]
        if task:
            key_parts.append(task)
        if version:
            key_parts.append(version)
        
        return "_".join(key_parts)
    
    def _manage_memory(self) -> None:
        """
        Manage memory usage by unloading least recently used models if needed.
        """
        if self.max_memory <= 0 or self.current_memory_usage <= self.max_memory:
            return
        
        # Sort models by last accessed time
        sorted_models = sorted(
            [(k, v) for k, v in self.models.items()],
            key=lambda x: x[1]["last_accessed"]
        )
        
        # Unload models until we're under the memory limit
        for model_key, model_info in sorted_models:
            if self.current_memory_usage <= self.max_memory:
                break
            
            self.logger.info(f"Unloading model to free memory: {model_key}")
            self.current_memory_usage -= model_info.get("memory_usage", 0)
            del self.models[model_key]
    
    def unload_model(self, model_name: str, modality: str = None, task: Optional[str] = None,
                    version: Optional[str] = None) -> bool:
        """
        Unload a specific model from memory.
        
        Args:
            model_name: Name of the model to unload
            modality: Optional modality of the model
            task: Optional specific task
            version: Optional specific version
            
        Returns:
            True if the model was unloaded, False otherwise
        """
        with self.lock:
            # If modality is provided, we can use the exact key
            if modality:
                model_key = self._generate_model_key(model_name, modality, task, version)
                if model_key in self.models:
                    self.current_memory_usage -= self.models[model_key].get("memory_usage", 0)
                    del self.models[model_key]
                    self.logger.info(f"Unloaded model: {model_key}")
                    return True
            else:
                # If modality is not provided, unload all versions of the model
                keys_to_unload = []
                for key, info in self.models.items():
                    if info["name"] == model_name:
                        keys_to_unload.append(key)
                
                if keys_to_unload:
                    for key in keys_to_unload:
                        self.current_memory_usage -= self.models[key].get("memory_usage", 0)
                        del self.models[key]
                    
                    self.logger.info(f"Unloaded {len(keys_to_unload)} instances of model: {model_name}")
                    return True
        
        self.logger.warning(f"Model not found for unloading: {model_name}")
        return False
    
    def unload_all_models(self) -> None:
        """
        Unload all models from memory.
        """
        with self.lock:
            model_count = len(self.models)
            self.models = {}
            self.current_memory_usage = 0
            self.logger.info(f"Unloaded all models ({model_count} total)")
    
    def get_loaded_models(self) -> List[Dict[str, Any]]:
        """
        Get information about all currently loaded models.
        
        Returns:
            List of dictionaries with model information
        """
        with self.lock:
            result = []
            for key, info in self.models.items():
                result.append({
                    "name": info["name"],
                    "modality": info["modality"],
                    "task": info["task"],
                    "version": info["version"],
                    "memory_usage": info["memory_usage"],
                    "loaded_at": datetime.fromtimestamp(info["loaded_at"]).isoformat(),
                    "last_accessed": datetime.fromtimestamp(info["last_accessed"]).isoformat(),
                    "usage_count": info["usage_count"]
                })
            return result
    
    def get_available_models(self, modality: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get information about all available models in the registry.
        
        Args:
            modality: Optional filter by modality
            
        Returns:
            List of dictionaries with model information
        """
        result = []
        for name, info in self.registry.items():
            if modality and info["modality"] != modality:
                continue
            
            model_info = {
                "name": name,
                "modality": info["modality"],
                "versions": info["versions"]
            }
            result.append(model_info)
        
        return result
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific model.
        
        Args:
            model_name: Name of the model
            
        Returns:
            Dictionary with model information or None if not found
        """
        if model_name in self.registry:
            return {
                "name": model_name,
                **self.registry[model_name]
            }
        return None
    
    def update_config(self, new_config: Dict[str, Any]) -> None:
        """
        Update the manager configuration.
        
        Args:
            new_config: New configuration parameters
        """
        old_max_memory = self.max_memory
        
        self.config.update(new_config)
        self.max_memory = self.config.get("max_memory_usage", 0)
        
        # If max memory was reduced, we might need to unload some models
        if 0 < self.max_memory < old_max_memory and self.current_memory_usage > self.max_memory:
            self._manage_memory()
        
        self.logger.info(f"Updated ModelManager config: {new_config}")
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get the current manager configuration.
        
        Returns:
            Current configuration dictionary
        """
        return self.config
    
    def clear_cache(self, model_name: Optional[str] = None) -> None:
        """
        Clear the model cache from disk.
        
        Args:
            model_name: Optional specific model to clear from cache
        """
        if model_name:
            # Clear specific model cache
            model_cache_dir = os.path.join(self.cache_dir, model_name)
            if os.path.exists(model_cache_dir) and os.path.isdir(model_cache_dir):
                shutil.rmtree(model_cache_dir)
                self.logger.info(f"Cleared cache for model: {model_name}")
                
                # Also unload from memory if loaded
                self.unload_model(model_name)
                
                # Update registry
                if model_name in self.registry:
                    del self.registry[model_name]
                    self._save_registry()
        else:
            # Clear all cache except registry
            registry_backup = None
            if os.path.exists(self.registry_path):
                with open(self.registry_path, 'r') as f:
                    registry_backup = f.read()
            
            # Remove all files in cache directory
            for item in os.listdir(self.cache_dir):
                item_path = os.path.join(self.cache_dir, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                elif item != "model_registry.json":
                    os.remove(item_path)
            
            # Restore registry if it was backed up
            if registry_backup:
                with open(self.registry_path, 'w') as f:
                    f.write(registry_backup)
            
            # Unload all models from memory
            self.unload_all_models()
            
            self.logger.info("Cleared all model cache")
    
    def register_model(self, model_name: str, modality: str, version: str = "default",
                      tasks: Optional[List[str]] = None, metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Register a new model in the registry.
        
        Args:
            model_name: Name of the model
            modality: Modality of the model
            version: Version of the model
            tasks: List of tasks the model can perform
            metadata: Additional metadata about the model
        """
        with self.lock:
            if model_name not in self.registry:
                self.registry[model_name] = {
                    "modality": modality,
                    "versions": []
                }
            
            # Check if this version already exists
            version_exists = False
            for v in self.registry[model_name]["versions"]:
                if v["version"] == version:
                    # Update existing version
                    v["last_used"] = datetime.now().isoformat()
                    if tasks:
                        for task in tasks:
                            if task not in v["tasks"]:
                                v["tasks"].append(task)
                    if metadata:
                        v["metadata"] = metadata
                    version_exists = True
                    break
            
            # Add new version if it doesn't exist
            if not version_exists:
                version_info = {
                    "version": version,
                    "added_at": datetime.now().isoformat(),
                    "last_used": datetime.now().isoformat(),
                    "tasks": tasks or [],
                    "metadata": metadata or {}
                }
                self.registry[model_name]["versions"].append(version_info)
            
            self._save_registry()
            self.logger.info(f"Registered model: {model_name} (version: {version})")
