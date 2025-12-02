#!/usr/bin/env python3
"""
Test script for Model Deploy API.

Usage:
    python test_api.py                    # Run all tests
    python test_api.py --base-url URL     # Test against custom URL
"""

import requests
import argparse
import json
import sys

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n[TEST] Health Check")
    print("-" * 40)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("✓ Health check passed")


def test_list_models():
    """Test list models endpoint"""
    print("\n[TEST] List Models")
    print("-" * 40)
    
    response = requests.get(f"{BASE_URL}/v1/models")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    assert "models" in response.json()
    print("✓ List models passed")
    
    return response.json()["models"]


def test_load_model(model_id: str):
    """Test loading a model"""
    print(f"\n[TEST] Load Model: {model_id}")
    print("-" * 40)
    
    response = requests.post(f"{BASE_URL}/v1/models/{model_id}/load")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        print(f"✓ Model {model_id} loaded")
        return True
    else:
        print(f"✗ Failed to load model: {response.json()}")
        return False


def test_chat_completion(model_id: str):
    """Test chat completion"""
    print(f"\n[TEST] Chat Completion with {model_id}")
    print("-" * 40)
    
    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant. Keep responses brief."},
            {"role": "user", "content": "What is 2+2? Answer in one word."}
        ],
        "max_tokens": 50,
        "temperature": 0.1
    }
    
    print(f"Request: {json.dumps(payload, indent=2)}")
    
    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json=payload
    )
    
    print(f"\nStatus: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Response ID: {result['id']}")
        print(f"Model: {result['model']}")
        print(f"Content: {result['choices'][0]['message']['content']}")
        print(f"Usage: {result['usage']}")
        print("✓ Chat completion passed")
        return True
    else:
        print(f"✗ Chat completion failed: {response.json()}")
        return False


def test_chat_streaming(model_id: str):
    """Test streaming chat completion"""
    print(f"\n[TEST] Streaming Chat Completion with {model_id}")
    print("-" * 40)
    
    payload = {
        "model": model_id,
        "messages": [
            {"role": "user", "content": "Count from 1 to 5."}
        ],
        "max_tokens": 50,
        "stream": True
    }
    
    print(f"Request: {json.dumps(payload, indent=2)}")
    print("\nStreaming response:")
    
    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json=payload,
        stream=True
    )
    
    if response.status_code == 200:
        full_content = ""
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data = line[6:]
                    if data == '[DONE]':
                        break
                    try:
                        chunk = json.loads(data)
                        content = chunk['choices'][0]['delta'].get('content', '')
                        if content:
                            print(content, end='', flush=True)
                            full_content += content
                    except json.JSONDecodeError:
                        pass
        
        print("\n\n✓ Streaming completed")
        return True
    else:
        print(f"✗ Streaming failed: {response.status_code}")
        return False


def test_unload_model(model_id: str):
    """Test unloading a model"""
    print(f"\n[TEST] Unload Model: {model_id}")
    print("-" * 40)
    
    response = requests.post(f"{BASE_URL}/v1/models/{model_id}/unload")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print(f"✓ Model {model_id} unloaded")


def main():
    global BASE_URL
    
    parser = argparse.ArgumentParser(description="Test Model Deploy API")
    parser.add_argument(
        "--base-url",
        default="http://localhost:8000",
        help="Base URL of the API"
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Specific model to test (default: first downloaded model)"
    )
    
    args = parser.parse_args()
    BASE_URL = args.base_url
    
    print("=" * 50)
    print("Model Deploy API Test Suite")
    print(f"Testing: {BASE_URL}")
    print("=" * 50)
    
    try:
        # Test health
        test_health()
        
        # List models
        models = test_list_models()
        
        # Find a downloaded model to test
        test_model = args.model
        if not test_model:
            for m in models:
                if m["downloaded"]:
                    test_model = m["id"]
                    break
        
        if not test_model:
            print("\n⚠ No downloaded models found. Run 'python download_models.py' first.")
            print("Skipping inference tests.")
            return
        
        print(f"\nUsing model for tests: {test_model}")
        
        # Load model
        if test_load_model(test_model):
            # Test chat completion
            test_chat_completion(test_model)
            
            # Test streaming
            test_chat_streaming(test_model)
            
            # Unload model
            test_unload_model(test_model)
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print(f"\n✗ Could not connect to {BASE_URL}")
        print("Make sure the server is running: python -m app.main")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

