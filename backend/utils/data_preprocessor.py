"""
Data Preprocessor for Samsung EnnovateX AI Platform

This module provides utilities for preprocessing data across different
modalities (text, image, audio, video) before passing to foundation models.
"""

import os
import numpy as np
import re
import json
from typing import Dict, Any, List, Optional, Union, Tuple, BinaryIO
import logging
from io import BytesIO

# These imports would be used in a real implementation
# We're including them as placeholders to show what would be needed
try:
    import cv2
    import PIL
    from PIL import Image
    import librosa
    import torch
    import transformers
    HAS_DEPENDENCIES = True
except ImportError:
    HAS_DEPENDENCIES = False

class DataPreprocessor:
    """
    Handles preprocessing of data for different modalities.
    
    This class provides methods to preprocess text, image, audio, and video data
    before passing them to foundation models. It handles normalization,
    resizing, tokenization, and other preprocessing steps.
    
    Attributes:
        config (Dict[str, Any]): Configuration parameters
        logger: Logger instance
    """
    
    def __init__(self, config: Dict[str, Any], logger=None):
        """
        Initialize the data preprocessor.
        
        Args:
            config: Configuration dictionary with settings
            logger: Logger instance for tracking operations
        """
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        
        # Check if required dependencies are available
        if not HAS_DEPENDENCIES:
            self.logger.warning("Some dependencies are missing. Not all preprocessing functions will work.")
        
        self.logger.info("DataPreprocessor initialized")
    
    def preprocess_text(self, text: str, max_length: Optional[int] = None, 
                       tokenizer: Any = None, **kwargs) -> Dict[str, Any]:
        """
        Preprocess text data.
        
        Args:
            text: Input text to preprocess
            max_length: Maximum sequence length
            tokenizer: Optional tokenizer to use
            **kwargs: Additional preprocessing parameters
            
        Returns:
            Dictionary with preprocessed text data
        """
        if not text:
            raise ValueError("Input text cannot be empty")
        
        # Basic text cleaning
        cleaned_text = self._clean_text(text)
        
        # Truncate if max_length is specified
        if max_length and len(cleaned_text) > max_length:
            cleaned_text = cleaned_text[:max_length]
        
        result = {"cleaned_text": cleaned_text}
        
        # Tokenize if tokenizer is provided
        if tokenizer:
            try:
                tokens = tokenizer(cleaned_text, **kwargs)
                result["tokens"] = tokens
            except Exception as e:
                self.logger.error(f"Tokenization error: {str(e)}")
        
        return result
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text by removing extra whitespace and special characters.
        
        Args:
            text: Input text to clean
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove special characters if specified in config
        if self.config.get("remove_special_chars", False):
            text = re.sub(r'[^\w\s]', '', text)
        
        return text
    
    def preprocess_image(self, image: Union[str, bytes, np.ndarray, BinaryIO], 
                        target_size: Optional[Tuple[int, int]] = None,
                        normalize: bool = True, **kwargs) -> Dict[str, Any]:
        """
        Preprocess image data.
        
        Args:
            image: Input image (file path, bytes, numpy array, or file-like object)
            target_size: Target size for resizing (height, width)
            normalize: Whether to normalize pixel values
            **kwargs: Additional preprocessing parameters
            
        Returns:
            Dictionary with preprocessed image data
            
        Raises:
            ValueError: If the image cannot be loaded or processed
        """
        if not HAS_DEPENDENCIES:
            raise ImportError("Image preprocessing requires PIL and OpenCV")
        
        try:
            # Load the image based on input type
            if isinstance(image, str):
                # Assume it's a file path
                if not os.path.exists(image):
                    raise ValueError(f"Image file not found: {image}")
                img = Image.open(image)
            elif isinstance(image, bytes):
                # Bytes data
                img = Image.open(BytesIO(image))
            elif isinstance(image, np.ndarray):
                # Numpy array
                img = Image.fromarray(np.uint8(image))
            elif hasattr(image, 'read'):
                # File-like object
                img = Image.open(image)
            else:
                raise ValueError("Unsupported image input type")
            
            # Convert to RGB if needed
            if img.mode != "RGB":
                img = img.convert("RGB")
            
            # Resize if target_size is specified
            if target_size:
                img = img.resize(target_size, Image.LANCZOS)
            
            # Convert to numpy array
            img_array = np.array(img)
            
            # Normalize if requested
            if normalize:
                img_array = img_array.astype(np.float32) / 255.0
            
            result = {
                "image": img_array,
                "height": img_array.shape[0],
                "width": img_array.shape[1],
                "channels": img_array.shape[2] if len(img_array.shape) > 2 else 1
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Image preprocessing error: {str(e)}")
            raise ValueError(f"Failed to preprocess image: {str(e)}")
    
    def preprocess_audio(self, audio: Union[str, bytes, np.ndarray, BinaryIO],
                        sample_rate: Optional[int] = None,
                        target_length: Optional[float] = None,
                        **kwargs) -> Dict[str, Any]:
        """
        Preprocess audio data.
        
        Args:
            audio: Input audio (file path, bytes, numpy array, or file-like object)
            sample_rate: Target sample rate
            target_length: Target length in seconds
            **kwargs: Additional preprocessing parameters
            
        Returns:
            Dictionary with preprocessed audio data
            
        Raises:
            ValueError: If the audio cannot be loaded or processed
        """
        if not HAS_DEPENDENCIES:
            raise ImportError("Audio preprocessing requires librosa")
        
        try:
            # Load the audio based on input type
            if isinstance(audio, str):
                # Assume it's a file path
                if not os.path.exists(audio):
                    raise ValueError(f"Audio file not found: {audio}")
                y, sr = librosa.load(audio, sr=sample_rate)
            elif isinstance(audio, bytes):
                # Bytes data
                y, sr = librosa.load(BytesIO(audio), sr=sample_rate)
            elif isinstance(audio, np.ndarray):
                # Numpy array (assume sample_rate is provided)
                if not sample_rate:
                    raise ValueError("Sample rate must be provided for numpy array input")
                y = audio
                sr = sample_rate
            elif hasattr(audio, 'read'):
                # File-like object
                y, sr = librosa.load(audio, sr=sample_rate)
            else:
                raise ValueError("Unsupported audio input type")
            
            # Resample if target sample rate is different
            if sample_rate and sr != sample_rate:
                y = librosa.resample(y, orig_sr=sr, target_sr=sample_rate)
                sr = sample_rate
            
            # Adjust length if target_length is specified
            if target_length:
                target_samples = int(target_length * sr)
                if len(y) > target_samples:
                    # Truncate
                    y = y[:target_samples]
                elif len(y) < target_samples:
                    # Pad with zeros
                    y = np.pad(y, (0, target_samples - len(y)))
            
            # Extract features if specified
            features = {}
            if kwargs.get("extract_mfcc", False):
                n_mfcc = kwargs.get("n_mfcc", 13)
                mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)
                features["mfcc"] = mfccs
            
            if kwargs.get("extract_mel_spectrogram", False):
                n_mels = kwargs.get("n_mels", 128)
                mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=n_mels)
                features["mel_spectrogram"] = mel_spec
            
            result = {
                "audio": y,
                "sample_rate": sr,
                "duration": len(y) / sr,
                "features": features
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Audio preprocessing error: {str(e)}")
            raise ValueError(f"Failed to preprocess audio: {str(e)}")
    
    def preprocess_video(self, video: Union[str, bytes, BinaryIO],
                        target_size: Optional[Tuple[int, int]] = None,
                        target_fps: Optional[float] = None,
                        max_frames: Optional[int] = None,
                        **kwargs) -> Dict[str, Any]:
        """
        Preprocess video data.
        
        Args:
            video: Input video (file path, bytes, or file-like object)
            target_size: Target frame size (height, width)
            target_fps: Target frames per second
            max_frames: Maximum number of frames to extract
            **kwargs: Additional preprocessing parameters
            
        Returns:
            Dictionary with preprocessed video data
            
        Raises:
            ValueError: If the video cannot be loaded or processed
        """
        if not HAS_DEPENDENCIES:
            raise ImportError("Video preprocessing requires OpenCV")
        
        try:
            # Load the video based on input type
            if isinstance(video, str):
                # Assume it's a file path
                if not os.path.exists(video):
                    raise ValueError(f"Video file not found: {video}")
                cap = cv2.VideoCapture(video)
            elif isinstance(video, bytes):
                # Save bytes to a temporary file and open it
                temp_file = os.path.join(self.config.get("temp_directory", "/tmp"), "temp_video.mp4")
                with open(temp_file, "wb") as f:
                    f.write(video)
                cap = cv2.VideoCapture(temp_file)
            elif hasattr(video, 'read'):
                # File-like object - save to temp file first
                temp_file = os.path.join(self.config.get("temp_directory", "/tmp"), "temp_video.mp4")
                with open(temp_file, "wb") as f:
                    f.write(video.read())
                cap = cv2.VideoCapture(temp_file)
            else:
                raise ValueError("Unsupported video input type")
            
            # Check if video opened successfully
            if not cap.isOpened():
                raise ValueError("Failed to open video")
            
            # Get video properties
            orig_fps = cap.get(cv2.CAP_PROP_FPS)
            orig_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            orig_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Determine frame sampling rate
            sampling_rate = 1
            if target_fps and target_fps < orig_fps:
                sampling_rate = int(orig_fps / target_fps)
            
            # Determine max frames to extract
            if not max_frames:
                max_frames = frame_count
            else:
                max_frames = min(max_frames, frame_count)
            
            # Extract frames
            frames = []
            frame_idx = 0
            while len(frames) < max_frames and frame_idx < frame_count:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Apply sampling rate
                if frame_idx % sampling_rate == 0:
                    # Resize if target_size is specified
                    if target_size:
                        frame = cv2.resize(frame, target_size)
                    
                    # Convert BGR to RGB
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    frames.append(frame)
                
                frame_idx += 1
            
            # Release the video capture object
            cap.release()
            
            # Convert frames to numpy array
            frames_array = np.array(frames)
            
            result = {
                "frames": frames_array,
                "frame_count": len(frames),
                "fps": orig_fps / sampling_rate if sampling_rate > 1 else orig_fps,
                "height": frames_array.shape[1] if len(frames) > 0 else orig_height,
                "width": frames_array.shape[2] if len(frames) > 0 else orig_width,
                "duration": len(frames) / (orig_fps / sampling_rate) if sampling_rate > 1 else len(frames) / orig_fps
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Video preprocessing error: {str(e)}")
            raise ValueError(f"Failed to preprocess video: {str(e)}")
    
    def preprocess_multimodal(self, inputs: Dict[str, Any], **kwargs) -> Dict[str, Dict[str, Any]]:
        """
        Preprocess multimodal inputs.
        
        Args:
            inputs: Dictionary mapping modality names to input data
            **kwargs: Additional preprocessing parameters
            
        Returns:
            Dictionary mapping modality names to preprocessed data
            
        Raises:
            ValueError: If inputs are invalid
        """
        if not inputs:
            raise ValueError("No inputs provided for preprocessing")
        
        result = {}
        
        # Process each modality
        for modality, data in inputs.items():
            try:
                if modality == "text":
                    result["text"] = self.preprocess_text(data, **kwargs.get("text_params", {}))
                elif modality == "image":
                    result["image"] = self.preprocess_image(data, **kwargs.get("image_params", {}))
                elif modality == "audio":
                    result["audio"] = self.preprocess_audio(data, **kwargs.get("audio_params", {}))
                elif modality == "video":
                    result["video"] = self.preprocess_video(data, **kwargs.get("video_params", {}))
                else:
                    self.logger.warning(f"Unknown modality: {modality}, skipping")
            except Exception as e:
                self.logger.error(f"Error preprocessing {modality}: {str(e)}")
                # Skip this modality if preprocessing fails
        
        if not result:
            raise ValueError("Failed to preprocess any inputs")
        
        return result
    
    def update_config(self, new_config: Dict[str, Any]) -> None:
        """
        Update the preprocessor configuration.
        
        Args:
            new_config: New configuration parameters
        """
        self.config.update(new_config)
        self.logger.info(f"Updated DataPreprocessor config: {new_config}")
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get the current preprocessor configuration.
        
        Returns:
            Current configuration dictionary
        """
        return self.config
