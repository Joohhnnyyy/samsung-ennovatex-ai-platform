"""
Demo script to showcase the Samsung EnnovateX AI Platform model registry and adapters.
"""

import asyncio
import logging
from typing import Dict, Any, List

from models.registry import get_registry

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def demo_model_registry():
    """Demonstrate the model registry functionality."""
    # Get the model registry
    registry = get_registry()
    
    # List all available models
    logger.info("Listing all available models:")
    all_models = await registry.list_models()
    for model in all_models:
        logger.info(f"  - {model['id']} ({model['type']}): {model.get('name', '')}")
    
    # Test each model type
    model_types = ["text", "image", "audio", "video", "multimodal"]
    
    for model_type in model_types:
        logger.info(f"\nTesting {model_type} models:")
        
        # Get models of this type
        models = await registry.list_models(model_type)
        if not models:
            logger.warning(f"No {model_type} models available")
            continue
        
        # Use the first model of this type
        model_id = models[0]["id"]
        logger.info(f"Using model: {model_id}")
        
        try:
            # Get adapter for the model
            adapter = await registry.get_adapter(model_id)
            
            # Load the model
            await adapter.load()
            logger.info(f"Successfully loaded {model_id}")
            
            # Perform a prediction based on model type
            if model_type == "text":
                result = await adapter.generate("Samsung is")
                logger.info(f"Text generation result: {result}")
            elif model_type == "image":
                result = await adapter.generate("A Samsung smartphone with AI features")
                logger.info(f"Image generation result: {result}")
            elif model_type == "audio":
                result = await adapter.generate("Welcome to Samsung EnnovateX AI Platform")
                logger.info(f"Audio generation result: {result}")
            elif model_type == "video":
                result = await adapter.generate("A Samsung product demonstration")
                logger.info(f"Video generation result: {result}")
            elif model_type == "multimodal":
                result = await adapter.process({"text": "Describe this image", "image": "sample.jpg"})
                logger.info(f"Multimodal processing result: {result}")
            
            # Unload the model
            await adapter.unload()
            logger.info(f"Successfully unloaded {model_id}")
            
        except Exception as e:
            logger.error(f"Error testing {model_id}: {e}")
    
    logger.info("\nDemo completed successfully!")

async def main():
    """Main entry point."""
    try:
        await demo_model_registry()
    except Exception as e:
        logger.error(f"Error in demo: {e}")
    finally:
        # Ensure all models are unloaded
        registry = get_registry()
        await registry.unload_all()

if __name__ == "__main__":
    asyncio.run(main())
