from typing import Any, Dict, List, Optional, Union
import random
import logging
from . import TextAdapter

logger = logging.getLogger(__name__)


class MockTextAdapter(TextAdapter):
    """Mock implementation of TextAdapter for development and testing."""

    async def load(self) -> None:
        """Simulate loading a text model."""
        logger.info(f"Loading text model: {self.model_id}")
        # In a real implementation, this would load the actual model
        self.model = {"name": self.model_id, "type": "text"}
        logger.info(f"Text model {self.model_id} loaded successfully")

    async def unload(self) -> None:
        """Simulate unloading a text model."""
        logger.info(f"Unloading text model: {self.model_id}")
        self.model = None
        logger.info(f"Text model {self.model_id} unloaded successfully")

    async def predict(self, inputs: Any) -> Any:
        """Generic prediction method for text models."""
        if not self.is_loaded:
            await self.load()
        
        logger.info(f"Running prediction with {self.model_id}")
        # This would call the appropriate method based on the input type
        if isinstance(inputs, str):
            return await self.generate(inputs)
        elif isinstance(inputs, dict) and "text" in inputs and "categories" in inputs:
            return await self.classify(inputs["text"], inputs["categories"])
        elif isinstance(inputs, dict) and "text" in inputs:
            return await self.embed(inputs["text"])
        else:
            raise ValueError(f"Unsupported input format for text model: {type(inputs)}")

    async def generate(self, prompt: str, max_length: int = 100, temperature: float = 0.7) -> str:
        """Generate text based on a prompt."""
        if not self.is_loaded:
            await self.load()
        
        logger.info(f"Generating text with {self.model_id}, max_length={max_length}, temp={temperature}")
        
        # Mock implementation - in a real adapter, this would call the actual model
        if "llama" in self.model_id.lower():
            return f"This is a mock response from {self.model_id} for the prompt: {prompt[:30]}..."
        elif "t5" in self.model_id.lower():
            return f"T5 model {self.model_id} generated this text for: {prompt[:20]}..."
        else:
            return f"Generated text from {self.model_id}: Response to '{prompt[:15]}...'"

    async def classify(self, text: str, categories: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Classify text into categories."""
        if not self.is_loaded:
            await self.load()
        
        logger.info(f"Classifying text with {self.model_id}")
        
        # Use default categories if none provided
        if not categories:
            categories = ["technology", "business", "entertainment", "health", "sports"]
        
        # Mock implementation - in a real adapter, this would call the actual model
        result = []
        for category in categories:
            # Generate a random score, but make technology more likely to be higher
            score = random.uniform(0.1, 0.9)
            if category == "technology" and "samsung" in text.lower():
                score = random.uniform(0.7, 0.95)  # Bias towards technology for Samsung-related text
            
            result.append({"category": category, "score": score})
        
        # Sort by score descending
        result.sort(key=lambda x: x["score"], reverse=True)
        return result

    async def embed(self, text: str) -> List[float]:
        """Generate embeddings for text."""
        if not self.is_loaded:
            await self.load()
        
        logger.info(f"Generating embeddings with {self.model_id}")
        
        # Mock implementation - in a real adapter, this would call the actual model
        # Generate a deterministic but seemingly random embedding based on the text
        import hashlib
        
        # Use hash of text to seed the random generator for deterministic results
        text_hash = hashlib.md5(text.encode()).hexdigest()
        random.seed(int(text_hash[:8], 16))
        
        # Generate a mock embedding vector
        embedding_size = 10  # Small for demo purposes, real embeddings would be larger (e.g., 768, 1024)
        embedding = [random.uniform(-1, 1) for _ in range(embedding_size)]
        
        return embedding


class SamsungT5Adapter(MockTextAdapter):
    """Adapter for Samsung's T5 text model."""
    
    async def load(self) -> None:
        logger.info(f"Loading Samsung T5 model: {self.model_id}")
        # In a real implementation, this would load the T5 model with Samsung's customizations
        self.model = {"name": self.model_id, "type": "text", "architecture": "T5"}
        logger.info(f"Samsung T5 model {self.model_id} loaded successfully")


class SamsungLlamaAdapter(MockTextAdapter):
    """Adapter for Samsung's LLaMA text model."""
    
    async def load(self) -> None:
        logger.info(f"Loading Samsung LLaMA model: {self.model_id}")
        # In a real implementation, this would load the LLaMA model with Samsung's customizations
        self.model = {"name": self.model_id, "type": "text", "architecture": "LLaMA"}
        logger.info(f"Samsung LLaMA model {self.model_id} loaded successfully")


class SamsungGPTAdapter(MockTextAdapter):
    """Adapter for Samsung's GPT text model."""
    
    async def load(self) -> None:
        logger.info(f"Loading Samsung GPT model: {self.model_id}")
        # In a real implementation, this would load the GPT model with Samsung's customizations
        self.model = {"name": self.model_id, "type": "text", "architecture": "GPT"}
        logger.info(f"Samsung GPT model {self.model_id} loaded successfully")


# Factory function to create the appropriate adapter based on model_id
def create_text_adapter(model_id: str, config: Dict[str, Any]) -> TextAdapter:
    """Create a text adapter instance based on the model_id."""
    if "t5" in model_id.lower():
        return SamsungT5Adapter(model_id, config)
    elif "llama" in model_id.lower():
        return SamsungLlamaAdapter(model_id, config)
    elif "gpt" in model_id.lower():
        return SamsungGPTAdapter(model_id, config)
    else:
        # Default to mock adapter for unknown models
        return MockTextAdapter(model_id, config)
