"""
API Endpoints for Samsung EnnovateX AI Platform

This module defines the FastAPI endpoints for the Samsung EnnovateX AI Platform,
providing a unified interface for interacting with various foundation models.
"""

import os
import time
import json
import base64
from io import BytesIO
from typing import Dict, Any, List, Optional, Union
from fastapi import FastAPI, File, UploadFile, Form, Body, Query, HTTPException, Depends, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Import adapter classes
try:
    from ..adapters.text_adapter import TextAdapter
    from ..adapters.image_adapter import ImageAdapter
    from ..adapters.audio_adapter import AudioAdapter
    from ..adapters.video_adapter import VideoAdapter
    
    # Import utility classes
    from ..utils.logger import Logger
    from ..utils.model_manager import ModelManager
    from ..utils.performance_tracker import PerformanceTracker
    from ..utils.config_manager import ConfigManager
    from ..utils.data_preprocessor import DataPreprocessor
    from ..utils.multimodal_fusion import MultimodalFusion
    
    HAS_DEPENDENCIES = True
except ImportError as e:
    print(f"Import error: {e}")
    HAS_DEPENDENCIES = False

# Define API models
class TextGenerationRequest(BaseModel):
    prompt: str
    model_name: Optional[str] = None
    max_tokens: Optional[int] = 100
    temperature: Optional[float] = 0.7
    top_p: Optional[float] = 0.9
    stop_sequences: Optional[List[str]] = None

class TextGenerationResponse(BaseModel):
    text: str
    model: str
    tokens_generated: int
    latency: float

class TextClassificationRequest(BaseModel):
    text: str
    model_name: Optional[str] = None
    categories: Optional[List[str]] = None

class TextClassificationResponse(BaseModel):
    categories: List[Dict[str, Any]]
    model: str
    latency: float

class TextEmbeddingRequest(BaseModel):
    text: str
    model_name: Optional[str] = None

class TextEmbeddingResponse(BaseModel):
    embedding: List[float]
    dimensions: int
    model: str
    latency: float

class ImageClassificationRequest(BaseModel):
    model_name: Optional[str] = None
    top_k: Optional[int] = 5

class ImageClassificationResponse(BaseModel):
    predictions: List[Dict[str, Any]]
    model: str
    latency: float
    image_size: List[int]

class ObjectDetectionRequest(BaseModel):
    model_name: Optional[str] = None
    confidence_threshold: Optional[float] = 0.5

class ObjectDetectionResponse(BaseModel):
    detections: List[Dict[str, Any]]
    count: int
    model: str
    latency: float
    image_size: List[int]

class ImageGenerationRequest(BaseModel):
    prompt: str
    model_name: Optional[str] = None
    width: Optional[int] = 512
    height: Optional[int] = 512

class ImageGenerationResponse(BaseModel):
    image_base64: str
    prompt: str
    width: int
    height: int
    model: str
    latency: float

class AudioTranscriptionRequest(BaseModel):
    model_name: Optional[str] = None
    language: Optional[str] = None

class AudioTranscriptionResponse(BaseModel):
    text: str
    model: str
    latency: float
    audio_duration: float

class VideoAnalysisRequest(BaseModel):
    model_name: Optional[str] = None
    task: str = "action_recognition"  # action_recognition, object_tracking, captioning

class VideoAnalysisResponse(BaseModel):
    results: Dict[str, Any]
    model: str
    latency: float
    video_duration: float

class MultimodalRequest(BaseModel):
    text: Optional[str] = None
    fusion_strategy: Optional[str] = "attention"  # concatenation, average, weighted_average, attention

class MultimodalResponse(BaseModel):
    results: Dict[str, Any]
    fusion_strategy: str
    latency: float

class HealthResponse(BaseModel):
    status: str
    version: str
    adapters: Dict[str, bool]
    models_loaded: Dict[str, List[str]]

class MetricsResponse(BaseModel):
    text_metrics: Optional[Dict[str, Any]] = None
    image_metrics: Optional[Dict[str, Any]] = None
    audio_metrics: Optional[Dict[str, Any]] = None
    video_metrics: Optional[Dict[str, Any]] = None
    system_metrics: Dict[str, Any]

# Create FastAPI app
app = FastAPI(
    title="Samsung EnnovateX AI Platform API",
    description="Unified API for Samsung's multimodal foundation models",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
config_manager = None
logger = None
model_manager = None
performance_tracker = None
data_preprocessor = None
multimodal_fusion = None

# Initialize adapters
text_adapter = None
image_adapter = None
audio_adapter = None
video_adapter = None

@app.on_event("startup")
async def startup_event():
    """
    Initialize all components on startup.
    """
    global config_manager, logger, model_manager, performance_tracker
    global data_preprocessor, multimodal_fusion
    global text_adapter, image_adapter, audio_adapter, video_adapter
    
    try:
        # Initialize config manager
        config_manager = ConfigManager()
        config = config_manager.get_all()
        
        # Initialize logger
        logger = Logger(config.get("logging", {}))
        logger.info("Starting Samsung EnnovateX AI Platform API")
        
        # Initialize model manager
        model_manager = ModelManager(config.get("models", {}), logger)
        
        # Initialize performance tracker
        performance_tracker = PerformanceTracker(logger)
        
        # Initialize data preprocessor
        data_preprocessor = DataPreprocessor(config.get("preprocessing", {}), logger)
        
        # Initialize adapters
        text_adapter = TextAdapter(config.get("text_adapter", {}), logger, model_manager)
        image_adapter = ImageAdapter(config.get("image_adapter", {}), logger, model_manager)
        audio_adapter = AudioAdapter(config.get("audio_adapter", {}), logger, model_manager)
        video_adapter = VideoAdapter(config.get("video_adapter", {}), logger, model_manager)
        
        # Initialize multimodal fusion
        multimodal_fusion = MultimodalFusion(
            config.get("multimodal_fusion", {}),
            logger,
            text_adapter=text_adapter,
            image_adapter=image_adapter,
            audio_adapter=audio_adapter,
            video_adapter=video_adapter
        )
        
        logger.info("All components initialized successfully")
        
    except Exception as e:
        print(f"Error during startup: {str(e)}")
        # In a real application, we might want to exit here if critical components fail

@app.on_event("shutdown")
async def shutdown_event():
    """
    Clean up resources on shutdown.
    """
    global logger, model_manager
    
    if logger:
        logger.info("Shutting down Samsung EnnovateX AI Platform API")
    
    # Unload models to free resources
    if model_manager:
        model_manager.unload_all_models()

# Middleware for request logging and performance tracking
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to log requests and track performance.
    """
    global logger, performance_tracker
    
    # Generate request ID
    request_id = f"{time.time()}-{os.urandom(4).hex()}"
    
    # Start tracking request
    start_time = time.time()
    
    if logger:
        logger.log_request(
            request_id=request_id,
            method=request.method,
            url=str(request.url),
            client_host=request.client.host if request.client else "unknown"
        )
    
    if performance_tracker:
        performance_tracker.start_request(request_id)
    
    # Process request
    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception as e:
        if logger:
            logger.error(f"Request {request_id} failed: {str(e)}")
        status_code = 500
        response = JSONResponse(
            status_code=status_code,
            content={"detail": "Internal server error"}
        )
    
    # End tracking request
    end_time = time.time()
    duration = end_time - start_time
    
    if logger:
        logger.log_response(
            request_id=request_id,
            status_code=status_code,
            duration=duration
        )
    
    if performance_tracker:
        performance_tracker.end_request(
            request_id=request_id,
            status_code=status_code,
            latency=duration
        )
    
    return response

# Health check endpoint
@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Check the health of the API and its components.
    """
    global text_adapter, image_adapter, audio_adapter, video_adapter, model_manager
    
    # Check if adapters are initialized
    adapters_status = {
        "text": text_adapter is not None,
        "image": image_adapter is not None,
        "audio": audio_adapter is not None,
        "video": video_adapter is not None
    }
    
    # Get loaded models
    loaded_models = {}
    if model_manager:
        loaded_models = model_manager.get_loaded_models_info()
    
    return {
        "status": "healthy",
        "version": "1.0.0",
        "adapters": adapters_status,
        "models_loaded": loaded_models
    }

# Metrics endpoint
@app.get("/metrics", response_model=MetricsResponse, tags=["System"])
async def get_metrics():
    """
    Get performance metrics for all adapters and the system.
    """
    global text_adapter, image_adapter, audio_adapter, video_adapter, performance_tracker
    
    metrics = {}
    
    # Get adapter metrics
    if text_adapter:
        metrics["text_metrics"] = text_adapter.get_metrics()
    
    if image_adapter:
        metrics["image_metrics"] = image_adapter.get_metrics()
    
    if audio_adapter:
        metrics["audio_metrics"] = audio_adapter.get_metrics()
    
    if video_adapter:
        metrics["video_metrics"] = video_adapter.get_metrics()
    
    # Get system metrics
    if performance_tracker:
        metrics["system_metrics"] = performance_tracker.get_metrics()
    else:
        metrics["system_metrics"] = {}
    
    return metrics

# Reset metrics endpoint
@app.post("/metrics/reset", tags=["System"])
async def reset_metrics():
    """
    Reset all performance metrics.
    """
    global text_adapter, image_adapter, audio_adapter, video_adapter, performance_tracker
    
    if text_adapter:
        text_adapter.reset_metrics()
    
    if image_adapter:
        image_adapter.reset_metrics()
    
    if audio_adapter:
        audio_adapter.reset_metrics()
    
    if video_adapter:
        video_adapter.reset_metrics()
    
    if performance_tracker:
        performance_tracker.reset_metrics()
    
    return {"status": "success", "message": "All metrics reset"}

# Text generation endpoint
@app.post("/text/generate", response_model=TextGenerationResponse, tags=["Text"])
async def generate_text(request: TextGenerationRequest):
    """
    Generate text based on a prompt.
    """
    global text_adapter, logger
    
    if not text_adapter:
        raise HTTPException(status_code=503, detail="Text adapter not available")
    
    try:
        result = text_adapter.generate_text(
            prompt=request.prompt,
            model_name=request.model_name,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            stop_sequences=request.stop_sequences
        )
        
        if logger:
            logger.log_model_usage(
                model_name=result["model"],
                task="text_generation",
                tokens_in=len(request.prompt.split()),
                tokens_out=result["tokens_generated"],
                latency=result["latency"]
            )
        
        return result
    
    except Exception as e:
        if logger:
            logger.error(f"Text generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Text classification endpoint
@app.post("/text/classify", response_model=TextClassificationResponse, tags=["Text"])
async def classify_text(request: TextClassificationRequest):
    """
    Classify text into categories.
    """
    global text_adapter, logger
    
    if not text_adapter:
        raise HTTPException(status_code=503, detail="Text adapter not available")
    
    try:
        result = text_adapter.classify_text(
            text=request.text,
            model_name=request.model_name,
            categories=request.categories
        )
        
        if logger:
            logger.log_model_usage(
                model_name=result["model"],
                task="text_classification",
                tokens_in=len(request.text.split()),
                tokens_out=0,
                latency=result["latency"]
            )
        
        return result
    
    except Exception as e:
        if logger:
            logger.error(f"Text classification error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Text embedding endpoint
@app.post("/text/embed", response_model=TextEmbeddingResponse, tags=["Text"])
async def embed_text(request: TextEmbeddingRequest):
    """
    Get vector embedding for text.
    """
    global text_adapter, logger
    
    if not text_adapter:
        raise HTTPException(status_code=503, detail="Text adapter not available")
    
    try:
        result = text_adapter.get_text_embedding(
            text=request.text,
            model_name=request.model_name
        )
        
        if logger:
            logger.log_model_usage(
                model_name=result["model"],
                task="text_embedding",
                tokens_in=len(request.text.split()),
                tokens_out=0,
                latency=result["latency"]
            )
        
        return result
    
    except Exception as e:
        if logger:
            logger.error(f"Text embedding error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Image classification endpoint
@app.post("/image/classify", response_model=ImageClassificationResponse, tags=["Image"])
async def classify_image(
    file: UploadFile = File(...),
    model_name: Optional[str] = Form(None),
    top_k: Optional[int] = Form(5)
):
    """
    Classify an image.
    """
    global image_adapter, logger
    
    if not image_adapter:
        raise HTTPException(status_code=503, detail="Image adapter not available")
    
    try:
        # Read image data
        image_data = await file.read()
        
        result = image_adapter.classify_image(
            image=image_data,
            model_name=model_name,
            top_k=top_k
        )
        
        if logger:
            logger.log_model_usage(
                model_name=result["model"],
                task="image_classification",
                tokens_in=0,
                tokens_out=0,
                latency=result["latency"]
            )
        
        # Convert image size tuple to list for JSON serialization
        result["image_size"] = list(result["image_size"])
        
        return result
    
    except Exception as e:
        if logger:
            logger.error(f"Image classification error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Object detection endpoint
@app.post("/image/detect", response_model=ObjectDetectionResponse, tags=["Image"])
async def detect_objects(
    file: UploadFile = File(...),
    model_name: Optional[str] = Form(None),
    confidence_threshold: Optional[float] = Form(0.5)
):
    """
    Detect objects in an image.
    """
    global image_adapter, logger
    
    if not image_adapter:
        raise HTTPException(status_code=503, detail="Image adapter not available")
    
    try:
        # Read image data
        image_data = await file.read()
        
        result = image_adapter.detect_objects(
            image=image_data,
            model_name=model_name,
            confidence_threshold=confidence_threshold
        )
        
        if logger:
            logger.log_model_usage(
                model_name=result["model"],
                task="object_detection",
                tokens_in=0,
                tokens_out=0,
                latency=result["latency"]
            )
        
        # Convert image size tuple to list for JSON serialization
        result["image_size"] = list(result["image_size"])
        
        return result
    
    except Exception as e:
        if logger:
            logger.error(f"Object detection error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Image generation endpoint
@app.post("/image/generate", response_model=ImageGenerationResponse, tags=["Image"])
async def generate_image(request: ImageGenerationRequest):
    """
    Generate an image from a text prompt.
    """
    global image_adapter, logger
    
    if not image_adapter:
        raise HTTPException(status_code=503, detail="Image adapter not available")
    
    try:
        result = image_adapter.generate_image(
            prompt=request.prompt,
            model_name=request.model_name,
            width=request.width,
            height=request.height
        )
        
        if logger:
            logger.log_model_usage(
                model_name=result["model"],
                task="image_generation",
                tokens_in=len(request.prompt.split()),
                tokens_out=0,
                latency=result["latency"]
            )
        
        return result
    
    except Exception as e:
        if logger:
            logger.error(f"Image generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Audio transcription endpoint
@app.post("/audio/transcribe", response_model=AudioTranscriptionResponse, tags=["Audio"])
async def transcribe_audio(
    file: UploadFile = File(...),
    model_name: Optional[str] = Form(None),
    language: Optional[str] = Form(None)
):
    """
    Transcribe speech in an audio file to text.
    """
    global audio_adapter, logger
    
    if not audio_adapter:
        raise HTTPException(status_code=503, detail="Audio adapter not available")
    
    try:
        # Read audio data
        audio_data = await file.read()
        
        result = audio_adapter.transcribe_audio(
            audio=audio_data,
            model_name=model_name,
            language=language
        )
        
        if logger:
            logger.log_model_usage(
                model_name=result["model"],
                task="audio_transcription",
                tokens_in=0,
                tokens_out=len(result["text"].split()),
                latency=result["latency"]
            )
        
        return result
    
    except Exception as e:
        if logger:
            logger.error(f"Audio transcription error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Video analysis endpoint
@app.post("/video/analyze", response_model=VideoAnalysisResponse, tags=["Video"])
async def analyze_video(
    file: UploadFile = File(...),
    model_name: Optional[str] = Form(None),
    task: str = Form("action_recognition")
):
    """
    Analyze video content (action recognition, object tracking, captioning).
    """
    global video_adapter, logger
    
    if not video_adapter:
        raise HTTPException(status_code=503, detail="Video adapter not available")
    
    try:
        # Read video data
        video_data = await file.read()
        
        # Call appropriate method based on task
        if task == "action_recognition":
            result = video_adapter.recognize_actions(video=video_data, model_name=model_name)
        elif task == "object_tracking":
            result = video_adapter.track_objects(video=video_data, model_name=model_name)
        elif task == "captioning":
            result = video_adapter.caption_video(video=video_data, model_name=model_name)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported video task: {task}")
        
        if logger:
            logger.log_model_usage(
                model_name=result["model"],
                task=f"video_{task}",
                tokens_in=0,
                tokens_out=0,
                latency=result["latency"]
            )
        
        return result
    
    except Exception as e:
        if logger:
            logger.error(f"Video analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Multimodal fusion endpoint
@app.post("/multimodal/analyze", response_model=MultimodalResponse, tags=["Multimodal"])
async def analyze_multimodal(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None),
    video: Optional[UploadFile] = File(None),
    fusion_strategy: Optional[str] = Form("attention")
):
    """
    Analyze content using multiple modalities.
    """
    global multimodal_fusion, logger
    
    if not multimodal_fusion:
        raise HTTPException(status_code=503, detail="Multimodal fusion not available")
    
    try:
        # Prepare inputs for each modality
        inputs = {}
        
        if text:
            inputs["text"] = text
        
        if image:
            image_data = await image.read()
            inputs["image"] = image_data
        
        if audio:
            audio_data = await audio.read()
            inputs["audio"] = audio_data
        
        if video:
            video_data = await video.read()
            inputs["video"] = video_data
        
        # Check if we have at least two modalities
        if len(inputs) < 2:
            raise HTTPException(
                status_code=400,
                detail="Multimodal analysis requires at least two different modalities"
            )
        
        # Perform multimodal fusion
        start_time = time.time()
        results = multimodal_fusion.fuse_modalities(
            inputs=inputs,
            strategy=fusion_strategy
        )
        latency = time.time() - start_time
        
        if logger:
            logger.info(f"Multimodal fusion completed in {latency:.2f}s using {fusion_strategy} strategy")
        
        return {
            "results": results,
            "fusion_strategy": fusion_strategy,
            "latency": latency
        }
    
    except Exception as e:
        if logger:
            logger.error(f"Multimodal fusion error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Main entry point
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("endpoints:app", host="0.0.0.0", port=8000, reload=True)
