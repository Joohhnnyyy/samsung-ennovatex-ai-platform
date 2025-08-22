# Samsung EnnovateX AI Platform - Model Registry and Adapters

This directory contains the model registry and adapter implementations for the Samsung EnnovateX AI Platform.

## Overview

The model registry and adapters provide a flexible architecture for integrating various AI models into the platform. The key components are:

### Model Registry

The `ModelRegistry` class in `registry.py` manages the lifecycle of AI model adapters. It provides functionality for:

- Loading model configurations from JSON files
- Creating appropriate adapters based on model types
- Retrieving adapters for specific models
- Listing available models by type
- Unloading all models when needed

### Adapters

The adapter classes provide a consistent interface for interacting with different types of AI models:

- **BaseAdapter**: Abstract base class defining the common interface for all adapters
- **TextAdapter**: Interface for text-based models (generation, classification, embedding)
- **ImageAdapter**: Interface for image-based models (generation, classification, object detection)
- **AudioAdapter**: Interface for audio-based models (transcription, classification, generation)
- **VideoAdapter**: Interface for video-based models (analysis, generation, frame extraction)
- **MultimodalAdapter**: Interface for models that handle multiple modalities

### Mock Implementations

For development and testing purposes, mock implementations of each adapter type are provided:

- `MockTextAdapter` in `text_adapter.py`
- `MockImageAdapter` in `image_adapter.py`
- `MockAudioAdapter` in `audio_adapter.py`
- `MockVideoAdapter` in `video_adapter.py`
- `MockMultimodalAdapter` in `multimodal_adapter.py`

## Usage

To use the model registry and adapters in your code:

```python
from models.registry import get_registry

# Get the singleton registry instance
registry = get_registry()

# List available models of a specific type
text_models = await registry.list_models("text")

# Get an adapter for a specific model
model_id = "samsung-t5-base"
adapter = await registry.get_adapter(model_id)

# Load the model
await adapter.load()

# Use the model
result = await adapter.generate("Samsung is")

# Unload the model when done
await adapter.unload()
```

## Adding New Models

To add support for a new model:

1. Identify the appropriate adapter type (text, image, audio, video, or multimodal)
2. Create a new adapter class that extends the corresponding base adapter
3. Implement the required methods for your model
4. Update the corresponding factory function (`create_X_adapter`) to return your adapter

## Configuration

Model configurations can be provided in JSON format. The registry will look for configurations in:

1. The path specified in the `MODEL_CONFIG_PATH` environment variable
2. `config/models.json`
3. `config/default_config.json`

A sample configuration might look like:

```json
{
  "samsung-t5-base": {
    "type": "text",
    "name": "Samsung T5 Base",
    "description": "A text-to-text transformer model",
    "parameters": {
      "max_length": 512,
      "temperature": 0.7
    }
  }
}
```
