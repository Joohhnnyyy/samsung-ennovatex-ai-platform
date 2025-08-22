import requests
import json
import time
import os
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

def test_health_check():
    """
    Test the health check endpoint
    """
    print("\n=== Testing Health Check ===\n")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_text_processing():
    """
    Test the text processing endpoint
    """
    print("\n=== Testing Text Processing ===\n")
    payload = {
        "text": "Samsung is a global leader in technology and innovation.",
        "context": "Analyze the sentiment of this text.",
        "options": {"enable_classification": True}
    }
    response = requests.post(f"{BASE_URL}/process/text", json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200
    assert "result" in response.json()
    assert "performance" in response.json()

def test_image_processing():
    """
    Test the image processing endpoint with a sample image
    """
    print("\n=== Testing Image Processing ===\n")
    
    # Check if sample image exists, if not create a simple one
    sample_image_path = "sample_image.jpg"
    if not os.path.exists(sample_image_path):
        try:
            from PIL import Image
            img = Image.new('RGB', (100, 100), color = (73, 109, 137))
            img.save(sample_image_path)
            print(f"Created sample image at {sample_image_path}")
        except ImportError:
            print("PIL not installed, skipping image test")
            return
    
    with open(sample_image_path, "rb") as img_file:
        files = {"file": ("sample_image.jpg", img_file, "image/jpeg")}
        data = {
            "context": "Describe this image.",
            "options": json.dumps({"enable_captioning": True})
        }
        response = requests.post(f"{BASE_URL}/process/image", files=files, data=data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 200
        assert "result" in response.json()
        assert "performance" in response.json()

def test_metrics():
    """
    Test the metrics endpoint
    """
    print("\n=== Testing Metrics ===\n")
    response = requests.get(f"{BASE_URL}/metrics")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200

def test_models():
    """
    Test the models endpoint
    """
    print("\n=== Testing Models Info ===\n")
    response = requests.get(f"{BASE_URL}/models")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200

def test_config():
    """
    Test the config endpoint
    """
    print("\n=== Testing Config ===\n")
    response = requests.get(f"{BASE_URL}/config")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200

def run_all_tests():
    """
    Run all API tests
    """
    print("\n===== Starting API Tests =====\n")
    start_time = time.time()
    
    try:
        test_health_check()
        test_text_processing()
        test_image_processing()
        test_metrics()
        test_models()
        test_config()
        
        print("\n===== All Tests Passed =====\n")
    except Exception as e:
        print(f"\n===== Test Failed: {str(e)} =====\n")
    finally:
        end_time = time.time()
        print(f"Total test time: {round(end_time - start_time, 2)} seconds")

if __name__ == "__main__":
    run_all_tests()
