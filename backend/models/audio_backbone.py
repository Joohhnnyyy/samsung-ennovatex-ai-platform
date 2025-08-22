import torch
from transformers import AutoFeatureExtractor, AutoModelForAudioClassification
import librosa
import numpy as np
import io
import logging

logger = logging.getLogger(__name__)

class AudioBackbone:
    """Audio foundation model using an open-source audio model."""
    
    def __init__(self, model_name="facebook/wav2vec2-base-960h", device=None):
        """
        Initialize the audio backbone model.
        
        Args:
            model_name: HuggingFace model identifier
            device: Device to load the model on (None for auto-detection)
        """
        self.model_name = model_name
        self.sample_rate = 16000  # Default sample rate for wav2vec2
        
        # Auto-detect device if not specified
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
            
        logger.info(f"Initializing AudioBackbone with model {model_name} on {self.device}")
        
        try:
            # Load feature extractor and model
            self.feature_extractor = AutoFeatureExtractor.from_pretrained(model_name)
            self.model = AutoModelForAudioClassification.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                num_labels=10  # Default number of labels, can be adjusted
            ).to(self.device)
            
            logger.info(f"Successfully loaded {model_name}")
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {str(e)}")
            # Fallback to a different model if the first one fails
            try:
                fallback_model = "superb/wav2vec2-base-superb-ks"
                logger.info(f"Trying fallback model {fallback_model}")
                self.feature_extractor = AutoFeatureExtractor.from_pretrained(fallback_model)
                self.model = AutoModelForAudioClassification.from_pretrained(
                    fallback_model,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
                ).to(self.device)
                self.model_name = fallback_model
                logger.info(f"Successfully loaded fallback model {fallback_model}")
            except Exception as e2:
                logger.error(f"Failed to load fallback model: {str(e2)}")
                raise
    
    def _load_audio(self, audio_data):
        """
        Load and preprocess audio data.
        
        Args:
            audio_data: Raw audio data (bytes)
            
        Returns:
            Processed audio array
        """
        try:
            # Load audio from bytes
            audio_array, _ = librosa.load(io.BytesIO(audio_data), sr=self.sample_rate, mono=True)
            return audio_array
        except Exception as e:
            logger.error(f"Error loading audio: {str(e)}")
            raise
    
    def transcribe(self, audio_data):
        """
        Transcribe speech in the audio.
        
        Args:
            audio_data: Raw audio data (bytes)
            
        Returns:
            Transcription text
        """
        try:
            # For transcription, we would ideally use a speech recognition model
            # This is a placeholder that would need to be replaced with actual transcription logic
            # using a model like Whisper or wav2vec2 with CTC
            audio_array = self._load_audio(audio_data)
            
            # Process audio
            inputs = self.feature_extractor(
                audio_array, 
                sampling_rate=self.sample_rate, 
                return_tensors="pt"
            ).to(self.device)
            
            # Get predictions (this would need to be adapted for actual transcription)
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                predicted_class = torch.argmax(logits, dim=-1).item()
            
            # This is just a placeholder - real transcription would return text
            return f"Audio class detected: {predicted_class}"  # Placeholder
        
        except Exception as e:
            logger.error(f"Error in audio transcription: {str(e)}")
            raise
    
    def classify(self, audio_data):
        """
        Classify the audio.
        
        Args:
            audio_data: Raw audio data (bytes)
            
        Returns:
            Dictionary with classification results
        """
        try:
            audio_array = self._load_audio(audio_data)
            
            # Process audio
            inputs = self.feature_extractor(
                audio_array, 
                sampling_rate=self.sample_rate, 
                return_tensors="pt"
            ).to(self.device)
            
            # Get predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.nn.functional.softmax(logits, dim=-1)[0]
            
            # Get top predictions
            values, indices = torch.topk(probabilities, min(5, len(probabilities)))
            
            # Convert to list of (label, probability) tuples
            predictions = [
                (str(idx.item()), prob.item())  # Using index as label since we don't have actual labels
                for idx, prob in zip(indices, values)
            ]
            
            return {
                "top_predictions": predictions,
                "top_class": predictions[0][0],
                "confidence": predictions[0][1]
            }
        
        except Exception as e:
            logger.error(f"Error in audio classification: {str(e)}")
            raise
    
    def embed(self, audio_data):
        """
        Generate embeddings for the input audio.
        
        Args:
            audio_data: Raw audio data (bytes)
            
        Returns:
            Audio embedding vector
        """
        try:
            audio_array = self._load_audio(audio_data)
            
            # Process audio
            inputs = self.feature_extractor(
                audio_array, 
                sampling_rate=self.sample_rate, 
                return_tensors="pt"
            ).to(self.device)
            
            # Get embeddings from the model's last hidden state
            with torch.no_grad():
                outputs = self.model(**inputs, output_hidden_states=True)
                
            # Use the last hidden state as the embedding
            # This is a simple approach; more sophisticated methods could be used
            last_hidden_state = outputs.hidden_states[-1]
            embedding = last_hidden_state.mean(dim=1).cpu().numpy()
            
            return embedding
        
        except Exception as e:
            logger.error(f"Error in audio embedding: {str(e)}")
            raise
