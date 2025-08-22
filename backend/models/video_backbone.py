import torch
from transformers import VideoMAEFeatureExtractor, VideoMAEForVideoClassification
import numpy as np
import cv2
import io
import logging
from typing import List, Dict, Any, Union

logger = logging.getLogger(__name__)

class VideoBackbone:
    """Video foundation model using an open-source video model."""
    
    def __init__(self, model_name="MCG-NJU/videomae-base-finetuned-kinetics", device=None):
        """
        Initialize the video backbone model.
        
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
            
        logger.info(f"Initializing VideoBackbone with model {model_name} on {self.device}")
        
        try:
            # Load feature extractor and model
            self.feature_extractor = VideoMAEFeatureExtractor.from_pretrained(model_name)
            self.model = VideoMAEForVideoClassification.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            ).to(self.device)
            
            logger.info(f"Successfully loaded {model_name}")
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {str(e)}")
            # Fallback to a different model if the first one fails
            try:
                fallback_model = "facebook/timesformer-base-finetuned-k400"
                logger.info(f"Trying fallback model {fallback_model}")
                self.feature_extractor = VideoMAEFeatureExtractor.from_pretrained(fallback_model)
                self.model = VideoMAEForVideoClassification.from_pretrained(
                    fallback_model,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
                ).to(self.device)
                self.model_name = fallback_model
                logger.info(f"Successfully loaded fallback model {fallback_model}")
            except Exception as e2:
                logger.error(f"Failed to load fallback model: {str(e2)}")
                raise
    
    def _load_video(self, video_data, num_frames=8):
        """
        Load and preprocess video data.
        
        Args:
            video_data: Raw video data (bytes)
            num_frames: Number of frames to extract
            
        Returns:
            List of video frames as numpy arrays
        """
        try:
            # Create a temporary file-like object
            video_file = io.BytesIO(video_data)
            
            # Create a video capture object
            cap = cv2.VideoCapture(video_file.name)
            
            if not cap.isOpened():
                raise ValueError("Could not open video file")
            
            # Get video properties
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            if total_frames == 0:
                raise ValueError("Video has no frames")
            
            # Calculate frame indices to extract (evenly distributed)
            if total_frames <= num_frames:
                frame_indices = list(range(total_frames))
            else:
                frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int).tolist()
            
            # Extract frames
            frames = []
            for idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ret, frame = cap.read()
                if ret:
                    # Convert BGR to RGB
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frames.append(frame)
            
            cap.release()
            
            if not frames:
                raise ValueError("Failed to extract frames from video")
            
            return frames
        
        except Exception as e:
            logger.error(f"Error loading video: {str(e)}")
            raise
    
    def classify(self, video_data):
        """
        Classify the video content.
        
        Args:
            video_data: Raw video data (bytes)
            
        Returns:
            Dictionary with classification results
        """
        try:
            # Extract frames from video
            frames = self._load_video(video_data)
            
            # Process video frames
            inputs = self.feature_extractor(frames, return_tensors="pt").to(self.device)
            
            # Get predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.nn.functional.softmax(logits, dim=-1)[0]
            
            # Get top predictions
            values, indices = torch.topk(probabilities, min(5, len(probabilities)))
            
            # Get class labels if available
            if hasattr(self.model.config, "id2label"):
                predictions = [
                    (self.model.config.id2label[idx.item()], prob.item())
                    for idx, prob in zip(indices, values)
                ]
            else:
                # Fallback to indices if labels not available
                predictions = [
                    (str(idx.item()), prob.item())
                    for idx, prob in zip(indices, values)
                ]
            
            return {
                "top_predictions": predictions,
                "top_class": predictions[0][0],
                "confidence": predictions[0][1]
            }
        
        except Exception as e:
            logger.error(f"Error in video classification: {str(e)}")
            raise
    
    def embed(self, video_data):
        """
        Generate embeddings for the input video.
        
        Args:
            video_data: Raw video data (bytes)
            
        Returns:
            Video embedding vector
        """
        try:
            # Extract frames from video
            frames = self._load_video(video_data)
            
            # Process video frames
            inputs = self.feature_extractor(frames, return_tensors="pt").to(self.device)
            
            # Get embeddings from the model's last hidden state
            with torch.no_grad():
                outputs = self.model(**inputs, output_hidden_states=True)
            
            # Use the last hidden state as the embedding
            # This is a simple approach; more sophisticated methods could be used
            last_hidden_state = outputs.hidden_states[-1]
            embedding = last_hidden_state.mean(dim=1).cpu().numpy()
            
            return embedding
        
        except Exception as e:
            logger.error(f"Error in video embedding: {str(e)}")
            raise
    
    def extract_keyframes(self, video_data, max_frames=5):
        """
        Extract key frames from the video.
        
        Args:
            video_data: Raw video data (bytes)
            max_frames: Maximum number of key frames to extract
            
        Returns:
            List of key frames as numpy arrays
        """
        try:
            # This is a simplified implementation that just extracts evenly spaced frames
            # A more sophisticated approach would use scene detection or content analysis
            frames = self._load_video(video_data, num_frames=max_frames)
            return frames
        
        except Exception as e:
            logger.error(f"Error extracting key frames: {str(e)}")
            raise
