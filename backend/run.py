import uvicorn
from config import config

def run_server():
    """
    Run the FastAPI server with configuration from config.py
    """
    print(f"Starting Samsung EnnovateX AI Platform API v{config.API_VERSION}")
    print(f"Server running at http://{config.HOST}:{config.PORT}")
    print(f"Debug mode: {config.DEBUG}")
    print(f"API Documentation available at http://{config.HOST}:{config.PORT}/docs")
    
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.RELOAD,
        workers=config.WORKERS,
        log_level=config.LOG_LEVEL.lower()
    )

if __name__ == "__main__":
    run_server()
