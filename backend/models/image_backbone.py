import torch
from transformers import AutoImageProcessor, AutoModelForImageClassification
import logging
from PIL import Image
import io

logger = logging.getLogger(__name__)

class ImageBackbone:
    """Image foundation model using an open-source vision model."""
    
    def __init__(self, model_name="google/vit-base-patch16-224", device=None):
        """
        Initialize the image backbone model.
        
        Args:
            model_name: HuggingFace model identifier
            device: Device to load the model on (None for auto-detection)
        """
        self.model_name = model_name
        
        # Auto-detect device if not specified
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
            
        logger.info(f"Initializing ImageBackbone with model {model_name} on {self.device}")
        
        try:
            # Load processor and model
            self.processor = AutoImageProcessor.from_pretrained(model_name)
            self.model = AutoModelForImageClassification.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            ).to(self.device)
            
            logger.info(f"Successfully loaded {model_name}")
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {str(e)}")
            raise
    
    def classify(self, image_data):
        """
        Classify the image.
        
        Args:
            image_data: Raw image data (bytes)
            
        Returns:
            Dictionary with classification results
        """
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_data)).convert("RGB")
            
            # Process image
            inputs = self.processor(images=image, return_tensors="pt").to(self.device)
            
            # Get predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.nn.functional.softmax(logits, dim=-1)[0]
            
            # Get top predictions
            values, indices = torch.topk(probabilities, 5)
            
            # Convert to list of (label, probability) tuples
            predictions = [
                (self.model.config.id2label[idx.item()], prob.item())
                for idx, prob in zip(indices, values)
            ]
            
            return {
                "top_predictions": predictions,
                "top_class": predictions[0][0],
                "confidence": predictions[0][1]
            }
        
        except Exception as e:
            logger.error(f"Error in image classification: {str(e)}")
            raise
    
    def embed(self, image_data):
        """
        Generate embeddings for the input image.
        
        Args:
            image_data: Raw image data (bytes)
            
        Returns:
            Image embedding vector
        """
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_data)).convert("RGB")
            
            # Process image
            inputs = self.processor(images=image, return_tensors="pt").to(self.device)
            
            # Get embeddings from the model's last hidden state
            with torch.no_grad():
                outputs = self.model(**inputs, output_hidden_states=True)
                
            # Use the last hidden state as the embedding
            # This is a simple approach; more sophisticated methods could be used
            last_hidden_state = outputs.hidden_states[-1]
            embedding = last_hidden_state[:, 0].cpu().numpy()  # Use CLS token embedding
            
            return embedding
        
        except Exception as e:
            logger.error(f"Error in image embedding: {str(e)}")
            raise
