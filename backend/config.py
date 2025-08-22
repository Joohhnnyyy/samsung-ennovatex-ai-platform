import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

class Config:
    """
    Configuration class for the Samsung EnnovateX AI Platform.
    Handles environment variables, default settings, and configuration management.
    """
    
    # API settings
    API_VERSION = os.getenv("API_VERSION", "1.0.0")
    API_TITLE = os.getenv("API_TITLE", "Samsung EnnovateX AI Platform")
    API_DESCRIPTION = os.getenv("API_DESCRIPTION", "A multimodal foundation model platform with adapter architecture")
    API_PREFIX = os.getenv("API_PREFIX", "/api/v1")
    
    # Server settings
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "8000"))
    DEBUG = os.getenv("DEBUG", "False").lower() in ("true", "1", "t")
    RELOAD = os.getenv("RELOAD", "True").lower() in ("true", "1", "t")
    WORKERS = int(os.getenv("WORKERS", "1"))
    
    # CORS settings
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
    CORS_ALLOW_CREDENTIALS = os.getenv("CORS_ALLOW_CREDENTIALS", "True").lower() in ("true", "1", "t")
    
    # Security settings
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    
    # Database settings (if needed)
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./samsung_ai.db")
    
    # Logging settings
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR = os.getenv("LOG_DIR", "logs")
    LOG_TO_FILE = os.getenv("LOG_TO_FILE", "True").lower() in ("true", "1", "t")
    LOG_TO_CONSOLE = os.getenv("LOG_TO_CONSOLE", "True").lower() in ("true", "1", "t")
    
    # Model settings
    MODEL_CACHE_DIR = os.getenv("MODEL_CACHE_DIR", "model_cache")
    MAX_MEMORY_MB = int(os.getenv("MAX_MEMORY_MB", "4096"))  # 4GB default
    USE_GPU = os.getenv("USE_GPU", "True").lower() in ("true", "1", "t")
    
    # Default model configurations
    TEXT_MODEL = os.getenv("TEXT_MODEL", "gpt2")
    IMAGE_MODEL = os.getenv("IMAGE_MODEL", "vit-base-patch16-224")
    AUDIO_MODEL = os.getenv("AUDIO_MODEL", "facebook/wav2vec2-base-960h")
    VIDEO_MODEL = os.getenv("VIDEO_MODEL", "MCG-NJU/videomae-base")
    
    # Performance settings
    PERFORMANCE_TRACKING = os.getenv("PERFORMANCE_TRACKING", "True").lower() in ("true", "1", "t")
    METRICS_RETENTION_DAYS = int(os.getenv("METRICS_RETENTION_DAYS", "30"))
    
    # File upload settings
    MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "100"))  # 100MB default
    ALLOWED_IMAGE_EXTENSIONS = os.getenv("ALLOWED_IMAGE_EXTENSIONS", "jpg,jpeg,png,gif,bmp,webp").split(",")
    ALLOWED_AUDIO_EXTENSIONS = os.getenv("ALLOWED_AUDIO_EXTENSIONS", "mp3,wav,ogg,flac,m4a").split(",")
    ALLOWED_VIDEO_EXTENSIONS = os.getenv("ALLOWED_VIDEO_EXTENSIONS", "mp4,avi,mov,wmv,mkv,webm").split(",")
    
    @classmethod
    def get_all(cls) -> Dict[str, Any]:
        """
        Get all configuration values as a dictionary.
        
        Returns:
            Dictionary containing all configuration values
        """
        return {
            key: value for key, value in cls.__dict__.items()
            if not key.startswith("__") and not callable(value)
        }
    
    @classmethod
    def get_api_settings(cls) -> Dict[str, Any]:
        """
        Get API-related configuration values.
        
        Returns:
            Dictionary containing API configuration values
        """
        return {
            "API_VERSION": cls.API_VERSION,
            "API_TITLE": cls.API_TITLE,
            "API_DESCRIPTION": cls.API_DESCRIPTION,
            "API_PREFIX": cls.API_PREFIX
        }
    
    @classmethod
    def get_server_settings(cls) -> Dict[str, Any]:
        """
        Get server-related configuration values.
        
        Returns:
            Dictionary containing server configuration values
        """
        return {
            "HOST": cls.HOST,
            "PORT": cls.PORT,
            "DEBUG": cls.DEBUG,
            "RELOAD": cls.RELOAD,
            "WORKERS": cls.WORKERS
        }
    
    @classmethod
    def get_model_settings(cls) -> Dict[str, Any]:
        """
        Get model-related configuration values.
        
        Returns:
            Dictionary containing model configuration values
        """
        return {
            "MODEL_CACHE_DIR": cls.MODEL_CACHE_DIR,
            "MAX_MEMORY_MB": cls.MAX_MEMORY_MB,
            "USE_GPU": cls.USE_GPU,
            "TEXT_MODEL": cls.TEXT_MODEL,
            "IMAGE_MODEL": cls.IMAGE_MODEL,
            "AUDIO_MODEL": cls.AUDIO_MODEL,
            "VIDEO_MODEL": cls.VIDEO_MODEL
        }

# Create a config instance for easy import
config = Config()
