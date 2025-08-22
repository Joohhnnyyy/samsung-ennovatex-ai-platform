import os
import sys
import shutil
from pathlib import Path

def create_directory(path):
    """
    Create directory if it doesn't exist
    """
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"Created directory: {path}")
    else:
        print(f"Directory already exists: {path}")

def create_file(path, content=""):
    """
    Create file with content if it doesn't exist
    """
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(content)
        print(f"Created file: {path}")
    else:
        print(f"File already exists: {path}")

def init_backend():
    """
    Initialize backend directory structure
    """
    print("\n=== Initializing Backend ===\n")
    
    # Create backend directories
    backend_dir = "backend"
    create_directory(backend_dir)
    create_directory(os.path.join(backend_dir, "adapters"))
    create_directory(os.path.join(backend_dir, "models"))
    create_directory(os.path.join(backend_dir, "utils"))
    create_directory(os.path.join(backend_dir, "logs"))
    create_directory(os.path.join(backend_dir, "model_cache"))
    
    # Create __init__.py files for Python packages
    create_file(os.path.join(backend_dir, "__init__.py"))
    create_file(os.path.join(backend_dir, "adapters", "__init__.py"))
    create_file(os.path.join(backend_dir, "models", "__init__.py"))
    create_file(os.path.join(backend_dir, "utils", "__init__.py"))

def init_frontend():
    """
    Initialize frontend directory structure
    """
    print("\n=== Initializing Frontend ===\n")
    
    # Create frontend directories
    frontend_dir = "frontend"
    create_directory(frontend_dir)
    create_directory(os.path.join(frontend_dir, "src"))
    create_directory(os.path.join(frontend_dir, "src", "components"))
    create_directory(os.path.join(frontend_dir, "src", "pages"))
    create_directory(os.path.join(frontend_dir, "src", "assets"))
    create_directory(os.path.join(frontend_dir, "src", "utils"))
    create_directory(os.path.join(frontend_dir, "public"))

def init_project():
    """
    Initialize the entire project structure
    """
    print("\n===== Initializing Samsung EnnovateX AI Platform =====\n")
    
    # Get the project root directory
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)
    print(f"Project root: {project_root}")
    
    # Initialize backend and frontend
    init_backend()
    init_frontend()
    
    print("\n===== Project Initialization Complete =====\n")
    print("Next steps:")
    print("1. Install backend dependencies: cd backend && pip install -r requirements.txt")
    print("2. Install frontend dependencies: cd frontend && npm install")
    print("3. Start the backend server: cd backend && python run.py")
    print("4. Start the frontend development server: cd frontend && npm start")

if __name__ == "__main__":
    init_project()
