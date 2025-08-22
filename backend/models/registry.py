from typing import Dict, Any, Optional, List, Type
import logging
import os
import json
from pathlib import Path

from .adapters import BaseAdapter, TextAdapter, ImageAdapter, AudioAdapter, VideoAdapter, MultimodalAdapter
from .adapters.text_adapter import create_text_adapter
from .adapters.image_adapter import create_image_adapter
from .adapters.audio_adapter import create_audio_adapter
from .adapters.video_adapter import create_video_adapter
from .adapters.multimodal_adapter import create_multimodal_adapter

logger = logging.getLogger(__name__)


class ModelRegistry:
    """Registry for managing AI model adapters."""

    def __init__(self, config_path: Optional[str] = None):
        self.models: Dict[str, BaseAdapter] = {}
        self.config: Dict[str, Any] = {}
        
        # Load configuration
        if config_path:
            self.load_config(config_path)
        else:
            # Try to load from default locations
            default_paths = [
                os.environ.get("MODEL_CONFIG_PATH"),
                "config/models.json",
                "config/default_config.json",
            ]
            
            for path in default_paths:
                if path and Path(path).exists():
                    self.load_config(path)
                    break
            else:
                logger.warning("No model configuration found. Using default empty configuration.")

    def load_config(self, config_path: str) -> None:
        """Load model configuration from a JSON file."""
        try:
            with open(config_path, "r") as f:
                config = json.load(f)
                
                # Extract model configuration if it exists in a nested structure
                if "models" in config:
                    self.config = config["models"]
                else:
                    self.config = config
                    
                logger.info(f"Loaded model configuration from {config_path}")
        except Exception as e:
            logger.error(f"Failed to load model configuration from {config_path}: {e}")
            self.config = {}

    async def get_adapter(self, model_id: str) -> BaseAdapter:
        """Get or create an adapter for the specified model."""
        if model_id in self.models:
            return self.models[model_id]
        
        # Create a new adapter
        adapter = self._create_adapter(model_id)
        if adapter:
            self.models[model_id] = adapter
            return adapter
        else:
            raise ValueError(f"Could not create adapter for model: {model_id}")

    def _create_adapter(self, model_id: str) -> BaseAdapter:
        """Create an appropriate adapter based on the model ID."""
        # Get model config if available
        model_config = self.config.get(model_id, {})
        if not model_config:
            # Try to infer config from model_id
            model_type = self._infer_model_type(model_id)
            model_config = {"type": model_type}
        
        model_type = model_config.get("type", "unknown")
        
        # Create the appropriate adapter based on model type
        if model_type == "text":
            return create_text_adapter(model_id, model_config)
        elif model_type == "image":
            return create_image_adapter(model_id, model_config)
        elif model_type == "audio":
            return create_audio_adapter(model_id, model_config)
        elif model_type == "video":
            return create_video_adapter(model_id, model_config)
        elif model_type == "multimodal":
            return create_multimodal_adapter(model_id, model_config)
        else:
            raise ValueError(f"Unknown model type: {model_type} for model: {model_id}")

    def _infer_model_type(self, model_id: str) -> str:
        """Infer the model type from the model ID."""
        model_id_lower = model_id.lower()
        
        # Text models
        if any(name in model_id_lower for name in ["t5", "llama", "gpt", "bert", "roberta"]):
            return "text"
        
        # Image models
        elif any(name in model_id_lower for name in ["vit", "clip", "diffusion", "gan", "yolo"]):
            return "image"
        
        # Audio models
        elif any(name in model_id_lower for name in ["wav2vec", "whisper", "musicgen", "audioldm"]):
            return "audio"
        
        # Video models
        elif any(name in model_id_lower for name in ["videogen", "videoformer", "movinet"]):
            return "video"
        
        # Multimodal models
        elif "multimodal" in model_id_lower:
            return "multimodal"
        
        # Default to text if unknown
        else:
            logger.warning(f"Could not infer model type for {model_id}, defaulting to 'text'")
            return "text"

    async def list_models(self, model_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """List available models, optionally filtered by type."""
        result = []
        
        # If we have explicit configuration, use that
        if self.config:
            for model_id, config in self.config.items():
                if model_type is None or config.get("type") == model_type:
                    model_info = {
                        "id": model_id,
                        "type": config.get("type", "unknown"),
                        "name": config.get("name", model_id),
                        "description": config.get("description", ""),
                    }
                    result.append(model_info)
        else:
            # Fallback to hardcoded models by type
            if model_type in [None, "text"]:
                result.extend([
                    {"id": "samsung-t5-base", "type": "text", "name": "Samsung T5 Base"},
                    {"id": "samsung-llama-7b", "type": "text", "name": "Samsung LLaMA 7B"},
                    {"id": "samsung-gpt-medium", "type": "text", "name": "Samsung GPT Medium"},
                ])
            
            if model_type in [None, "image"]:
                result.extend([
                    {"id": "samsung-vit-base", "type": "image", "name": "Samsung ViT Base"},
                    {"id": "samsung-clip", "type": "image", "name": "Samsung CLIP"},
                    {"id": "samsung-diffusion-v1", "type": "image", "name": "Samsung Diffusion v1"},
                ])
            
            if model_type in [None, "audio"]:
                result.extend([
                    {"id": "samsung-wav2vec", "type": "audio", "name": "Samsung Wav2Vec"},
                    {"id": "samsung-musicgen", "type": "audio", "name": "Samsung MusicGen"},
                    {"id": "samsung-audioldm", "type": "audio", "name": "Samsung AudioLDM"},
                ])
            
            if model_type in [None, "video"]:
                result.extend([
                    {"id": "samsung-videogen", "type": "video", "name": "Samsung VideoGen"},
                    {"id": "samsung-videoformer", "type": "video", "name": "Samsung VideoFormer"},
                    {"id": "samsung-movinet", "type": "video", "name": "Samsung MoViNet"},
                ])
            
            if model_type in [None, "multimodal"]:
                result.extend([
                    {"id": "samsung-multimodal-base", "type": "multimodal", "name": "Samsung Multimodal Base"},
                    {"id": "samsung-multimodal-vision", "type": "multimodal", "name": "Samsung Multimodal Vision"},
                    {"id": "samsung-multimodal-mobile", "type": "multimodal", "name": "Samsung Multimodal Mobile"},
                ])
        
        return result
    
    async def unload_all(self) -> None:
        """Unload all loaded models."""
        for model_id, adapter in list(self.models.items()):
            try:
                await adapter.unload()
                logger.info(f"Unloaded model: {model_id}")
            except Exception as e:
                logger.error(f"Error unloading model {model_id}: {e}")
        
        self.models = {}


# Singleton instance
_registry: Optional[ModelRegistry] = None


def get_registry(config_path: Optional[str] = None) -> ModelRegistry:
    """Get or create the model registry singleton."""
    global _registry
    if _registry is None:
        _registry = ModelRegistry(config_path)
    return _registry
