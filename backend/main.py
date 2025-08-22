"""
Main entry point for Samsung EnnovateX AI Platform

This module serves as the entry point for the Samsung EnnovateX AI Platform,
starting the FastAPI server and initializing all components.
"""

import os
import sys
import uvicorn
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# Add the parent directory to the path so we can import our modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the FastAPI app from the endpoints module
from api.endpoints import app

def main():
    """
    Main entry point for the application.
    """
    # Get configuration from environment variables or use defaults
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    reload = os.getenv("API_RELOAD", "False").lower() == "true"
    workers = int(os.getenv("API_WORKERS", "1"))
    
    print(f"Starting Samsung EnnovateX AI Platform API on {host}:{port}")
    print(f"Workers: {workers}, Reload: {reload}")
    
    # Start the FastAPI server
    uvicorn.run(
        "backend.api.endpoints:app",
        host=host,
        port=port,
        reload=reload,
        workers=workers
    )

if __name__ == "__main__":
    main()
