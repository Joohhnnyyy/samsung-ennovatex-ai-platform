from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .text import router as text_router
from .image import router as image_router
from .audio import router as audio_router
from .video import router as video_router
from .multimodal import router as multimodal_router

app = FastAPI(
    title="Samsung EnnovateX AI Platform API",
    description="API for Samsung's multimodal AI platform with adapter architecture",
    version="0.1.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configured from environment in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(text_router, prefix="/api/text", tags=["text"])
app.include_router(image_router, prefix="/api/image", tags=["image"])
app.include_router(audio_router, prefix="/api/audio", tags=["audio"])
app.include_router(video_router, prefix="/api/video", tags=["video"])
app.include_router(multimodal_router, prefix="/api/multimodal", tags=["multimodal"])


@app.get("/", tags=["health"])
async def health_check():
    return {"status": "ok", "message": "Samsung EnnovateX AI Platform API is running"}


@app.get("/api/models", tags=["models"])
async def list_models():
    # This would be replaced with actual model registry lookup
    return {
        "text": ["samsung-t5-base", "samsung-llama-7b", "samsung-gpt-medium"],
        "image": ["samsung-vit-base", "samsung-clip", "samsung-diffusion-v1"],
        "audio": ["samsung-wav2vec", "samsung-musicgen", "samsung-audioldm"],
        "video": ["samsung-videogen", "samsung-videoformer", "samsung-movinet"],
    }
