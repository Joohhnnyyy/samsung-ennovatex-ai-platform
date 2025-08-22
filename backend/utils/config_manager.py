"""
Configuration Manager for Samsung EnnovateX AI Platform

This module provides utilities for managing configuration settings across
the platform, including loading from files, environment variables, and
providing defaults.
"""

import os
import json
import yaml
import logging
from typing import Dict, Any, Optional, List, Union
from pathlib import Path

class ConfigManager:
    """
    Manages configuration settings for the Samsung EnnovateX AI Platform.
    
    This class handles loading configuration from various sources (files,
    environment variables), validating settings, and providing access to
    configuration values throughout the application.
    
    Attributes:
        config (Dict[str, Any]): The current configuration dictionary
        logger: Logger instance
    """
    
    # Default configuration values
    DEFAULT_CONFIG = {
        "api": {
            "host": "0.0.0.0",
            "port": 8000,
            "debug": False,
            "workers": 1,
            "log_level": "info",
            "allowed_origins": ["*"],
            "api_version": "v1"
        },
        "logging": {
            "level": "info",
            "file_path": "logs/app.log",
            "rotation": "10 MB",
            "retention": "30 days",
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        },
        "models": {
            "cache_dir": "model_cache",
            "max_memory_usage": "4GB",
            "default_text_model": "gpt-2",
            "default_image_model": "clip",
            "default_audio_model": "wav2vec",
            "default_video_model": "slowfast",
            "model_registry": "models/registry.json"
        },
        "adapters": {
            "text": {
                "enabled": True,
                "max_input_length": 1024,
                "max_output_length": 1024
            },
            "image": {
                "enabled": True,
                "max_size": [1024, 1024],
                "supported_formats": ["jpg", "jpeg", "png", "webp"]
            },
            "audio": {
                "enabled": True,
                "max_duration": 300,  # seconds
                "supported_formats": ["wav", "mp3", "ogg"]
            },
            "video": {
                "enabled": True,
                "max_duration": 300,  # seconds
                "max_resolution": [1920, 1080],
                "supported_formats": ["mp4", "avi", "mov"]
            }
        },
        "preprocessing": {
            "text": {
                "remove_special_chars": False,
                "lowercase": True
            },
            "image": {
                "normalize": True,
                "target_size": [224, 224]
            },
            "audio": {
                "sample_rate": 16000,
                "extract_mfcc": True
            },
            "video": {
                "target_fps": 30,
                "target_size": [224, 224],
                "max_frames": 300
            }
        },
        "performance": {
            "metrics_enabled": True,
            "metrics_interval": 60,  # seconds
            "metrics_file": "logs/metrics.json"
        },
        "security": {
            "api_key_required": False,
            "rate_limit": 100,  # requests per minute
            "cors_enabled": True
        }
    }
    
    def __init__(self, config_path: Optional[str] = None, env_prefix: str = "SAMSUNG_AI"):
        """
        Initialize the configuration manager.
        
        Args:
            config_path: Path to the configuration file (JSON or YAML)
            env_prefix: Prefix for environment variables to override config
        """
        # Set up logger
        self.logger = logging.getLogger(__name__)
        
        # Start with default configuration
        self.config = self.DEFAULT_CONFIG.copy()
        
        # Load configuration from file if provided
        if config_path:
            self._load_from_file(config_path)
        
        # Override with environment variables
        self._load_from_env(env_prefix)
        
        # Validate the configuration
        self._validate_config()
        
        self.logger.info("ConfigManager initialized")
    
    def _load_from_file(self, config_path: str) -> None:
        """
        Load configuration from a file (JSON or YAML).
        
        Args:
            config_path: Path to the configuration file
        """
        path = Path(config_path)
        if not path.exists():
            self.logger.warning(f"Configuration file not found: {config_path}")
            return
        
        try:
            with open(path, 'r') as f:
                if path.suffix.lower() in [".yaml", ".yml"]:
                    file_config = yaml.safe_load(f)
                elif path.suffix.lower() == ".json":
                    file_config = json.load(f)
                else:
                    self.logger.warning(f"Unsupported configuration file format: {path.suffix}")
                    return
            
            # Update configuration with file values
            self._update_nested_dict(self.config, file_config)
            self.logger.info(f"Loaded configuration from {config_path}")
            
        except Exception as e:
            self.logger.error(f"Error loading configuration from {config_path}: {str(e)}")
    
    def _load_from_env(self, prefix: str) -> None:
        """
        Override configuration with environment variables.
        
        Environment variables should be in the format:
        PREFIX_SECTION_KEY=value
        
        For example:
        SAMSUNG_AI_API_PORT=8080
        
        Args:
            prefix: Prefix for environment variables
        """
        prefix = prefix.upper() + "_"
        env_vars = {k: v for k, v in os.environ.items() if k.startswith(prefix)}
        
        for key, value in env_vars.items():
            # Remove prefix and split into parts
            key_parts = key[len(prefix):].lower().split('_')
            
            # Navigate to the correct nested dictionary
            current = self.config
            for part in key_parts[:-1]:
                if part not in current:
                    current[part] = {}
                current = current[part]
            
            # Set the value, converting to appropriate type
            final_key = key_parts[-1]
            if final_key in current:
                # Try to maintain the same type as the existing value
                original_type = type(current[final_key])
                try:
                    if original_type == bool:
                        current[final_key] = value.lower() in ["true", "1", "yes"]
                    elif original_type == int:
                        current[final_key] = int(value)
                    elif original_type == float:
                        current[final_key] = float(value)
                    elif original_type == list:
                        current[final_key] = value.split(',')
                    else:
                        current[final_key] = value
                except (ValueError, TypeError):
                    self.logger.warning(f"Could not convert environment variable {key} to type {original_type}")
                    current[final_key] = value
            else:
                # If key doesn't exist, add it as string
                current[final_key] = value
        
        if env_vars:
            self.logger.info(f"Loaded {len(env_vars)} configuration values from environment variables")
    
    def _update_nested_dict(self, d: Dict[str, Any], u: Dict[str, Any]) -> None:
        """
        Update a nested dictionary with values from another dictionary.
        
        Args:
            d: Dictionary to update
            u: Dictionary with new values
        """
        for k, v in u.items():
            if isinstance(v, dict) and k in d and isinstance(d[k], dict):
                self._update_nested_dict(d[k], v)
            else:
                d[k] = v
    
    def _validate_config(self) -> None:
        """
        Validate the configuration and set any missing values to defaults.
        """
        # Ensure required sections exist
        for section in self.DEFAULT_CONFIG:
            if section not in self.config:
                self.config[section] = self.DEFAULT_CONFIG[section].copy()
                self.logger.warning(f"Missing configuration section '{section}', using defaults")
        
        # Validate specific settings
        # API port must be between 1 and 65535
        if not 1 <= self.config["api"]["port"] <= 65535:
            self.logger.warning(f"Invalid API port {self.config['api']['port']}, using default 8000")
            self.config["api"]["port"] = 8000
        
        # Log level must be valid
        valid_log_levels = ["debug", "info", "warning", "error", "critical"]
        if self.config["logging"]["level"].lower() not in valid_log_levels:
            self.logger.warning(f"Invalid log level {self.config['logging']['level']}, using 'info'")
            self.config["logging"]["level"] = "info"
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value by key.
        
        The key can be a dot-separated path to a nested value.
        For example: "api.port" or "models.default_text_model"
        
        Args:
            key: The configuration key (dot-separated for nested values)
            default: Default value to return if key is not found
            
        Returns:
            The configuration value or default if not found
        """
        parts = key.split('.')
        current = self.config
        
        try:
            for part in parts:
                current = current[part]
            return current
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value by key.
        
        The key can be a dot-separated path to a nested value.
        For example: "api.port" or "models.default_text_model"
        
        Args:
            key: The configuration key (dot-separated for nested values)
            value: The value to set
        """
        parts = key.split('.')
        current = self.config
        
        # Navigate to the correct nested dictionary
        for part in parts[:-1]:
            if part not in current or not isinstance(current[part], dict):
                current[part] = {}
            current = current[part]
        
        # Set the value
        current[parts[-1]] = value
        self.logger.debug(f"Set configuration {key} = {value}")
    
    def save_to_file(self, file_path: str, format: str = "json") -> bool:
        """
        Save the current configuration to a file.
        
        Args:
            file_path: Path to save the configuration file
            format: Format to save as ("json" or "yaml")
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
            
            with open(file_path, 'w') as f:
                if format.lower() == "json":
                    json.dump(self.config, f, indent=2)
                elif format.lower() in ["yaml", "yml"]:
                    yaml.dump(self.config, f, default_flow_style=False)
                else:
                    self.logger.error(f"Unsupported format: {format}")
                    return False
            
            self.logger.info(f"Saved configuration to {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving configuration to {file_path}: {str(e)}")
            return False
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """
        Get an entire configuration section.
        
        Args:
            section: The section name
            
        Returns:
            The configuration section as a dictionary
        """
        if section in self.config:
            return self.config[section].copy()
        return {}
    
    def update_section(self, section: str, values: Dict[str, Any]) -> None:
        """
        Update an entire configuration section.
        
        Args:
            section: The section name
            values: The new values for the section
        """
        if section not in self.config:
            self.config[section] = {}
        
        self._update_nested_dict(self.config[section], values)
        self.logger.info(f"Updated configuration section: {section}")
    
    def get_all(self) -> Dict[str, Any]:
        """
        Get the entire configuration.
        
        Returns:
            The complete configuration dictionary
        """
        return self.config.copy()
    
    def reset_to_defaults(self) -> None:
        """
        Reset the configuration to default values.
        """
        self.config = self.DEFAULT_CONFIG.copy()
        self.logger.info("Reset configuration to defaults")
    
    def reset_section(self, section: str) -> None:
        """
        Reset a specific configuration section to default values.
        
        Args:
            section: The section name to reset
        """
        if section in self.DEFAULT_CONFIG:
            self.config[section] = self.DEFAULT_CONFIG[section].copy()
            self.logger.info(f"Reset configuration section to defaults: {section}")
        else:
            self.logger.warning(f"Unknown configuration section: {section}")
