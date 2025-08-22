from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union


class BaseAdapter(ABC):
    """Base adapter interface for all model adapters."""

    def __init__(self, model_id: str, config: Dict[str, Any]):
        self.model_id = model_id
        self.config = config
        self.model = None

    @abstractmethod
    async def load(self) -> None:
        """Load the model into memory."""
        pass

    @abstractmethod
    async def unload(self) -> None:
        """Unload the model from memory."""
        pass

    @abstractmethod
    async def predict(self, inputs: Any) -> Any:
        """Run inference on the model."""
        pass

    @property
    def is_loaded(self) -> bool:
        """Check if the model is loaded."""
        return self.model is not None

    def get_info(self) -> Dict[str, Any]:
        """Get information about the adapter and model."""
        return {
            "model_id": self.model_id,
            "config": self.config,
            "is_loaded": self.is_loaded,
        }


class TextAdapter(BaseAdapter):
    """Adapter for text-based models."""

    @abstractmethod
    async def generate(self, prompt: str, max_length: int = 100, temperature: float = 0.7) -> str:
        """Generate text based on a prompt."""
        pass

    @abstractmethod
    async def classify(self, text: str, categories: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Classify text into categories."""
        pass

    @abstractmethod
    async def embed(self, text: str) -> List[float]:
        """Generate embeddings for text."""
        pass


class ImageAdapter(BaseAdapter):
    """Adapter for image-based models."""

    @abstractmethod
    async def classify(self, image_bytes: bytes) -> List[Dict[str, Any]]:
        """Classify an image."""
        pass

    @abstractmethod
    async def generate(self, prompt: str, width: int = 512, height: int = 512) -> bytes:
        """Generate an image based on a text prompt."""
        pass

    @abstractmethod
    async def detect_objects(self, image_bytes: bytes, confidence_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """Detect objects in an image."""
        pass


class AudioAdapter(BaseAdapter):
    """Adapter for audio-based models."""

    @abstractmethod
    async def transcribe(self, audio_bytes: bytes, language: Optional[str] = None) -> Dict[str, Any]:
        """Transcribe audio to text."""
        pass

    @abstractmethod
    async def classify(self, audio_bytes: bytes) -> List[Dict[str, Any]]:
        """Classify audio."""
        pass

    @abstractmethod
    async def generate(self, prompt: str, duration: float = 5.0) -> bytes:
        """Generate audio based on a text prompt."""
        pass


class VideoAdapter(BaseAdapter):
    """Adapter for video-based models."""

    @abstractmethod
    async def analyze(self, video_bytes: bytes, analysis_type: str = "action_recognition") -> Dict[str, Any]:
        """Analyze video content."""
        pass

    @abstractmethod
    async def generate(self, prompt: str, duration: float = 3.0, width: int = 512, height: int = 512) -> bytes:
        """Generate video based on a text prompt."""
        pass

    @abstractmethod
    async def extract_frames(self, video_bytes: bytes, frame_interval: float = 1.0, max_frames: int = 10) -> List[Dict[str, Any]]:
        """Extract frames from a video."""
        pass


class MultimodalAdapter(BaseAdapter):
    """Adapter for multimodal models that can process multiple input types."""

    @abstractmethod
    async def process(
        self,
        text: Optional[str] = None,
        image_bytes: Optional[bytes] = None,
        audio_bytes: Optional[bytes] = None,
        video_bytes: Optional[bytes] = None,
        output_modality: str = "text",
    ) -> Dict[str, Any]:
        """Process multimodal inputs and generate output in the specified modality."""
        pass

    @abstractmethod
    async def generate(
        self,
        inputs: List[Dict[str, Any]],
        output_modality: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Generate content in the specified modality based on multimodal inputs."""
        pass
