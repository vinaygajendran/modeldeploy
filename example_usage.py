#!/usr/bin/env python3
"""
Example usage of the Model Deploy API
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def example_chat_completion():
    """Example: Simple chat completion"""
    print("\n" + "="*50)
    print("Example 1: Chat Completion")
    print("="*50)
    
    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json={
            "model": "llama-3.2-3b",
            "messages": [
                {"role": "system", "content": "You are a helpful coding assistant."},
                {"role": "user", "content": "Write a Python function to calculate fibonacci numbers."}
            ],
            "max_tokens": 200,
            "temperature": 0.7
        }
    )
    
    result = response.json()
    print(f"\nModel: {result['model']}")
    print(f"Response:\n{result['choices'][0]['message']['content']}")
    print(f"\nTokens used: {result['usage']['total_tokens']}")


def example_streaming():
    """Example: Streaming chat completion"""
    print("\n" + "="*50)
    print("Example 2: Streaming Response")
    print("="*50)
    
    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json={
            "model": "qwen-2.5-3b",
            "messages": [
                {"role": "user", "content": "Write a haiku about programming."}
            ],
            "max_tokens": 100,
            "stream": True
        },
        stream=True
    )
    
    print("\nStreaming response:")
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
                except json.JSONDecodeError:
                    pass
    print("\n")


def example_with_openai_client():
    """Example: Using OpenAI Python client"""
    print("\n" + "="*50)
    print("Example 3: Using OpenAI Python Client")
    print("="*50)
    
    try:
        from openai import OpenAI
        
        client = OpenAI(
            base_url=f"{BASE_URL}/v1",
            api_key="not-needed"
        )
        
        response = client.chat.completions.create(
            model="llama-3.2-3b",
            messages=[
                {"role": "user", "content": "What is the capital of France?"}
            ],
            max_tokens=50
        )
        
        print(f"\nResponse: {response.choices[0].message.content}")
        
    except ImportError:
        print("\nOpenAI client not installed. Install with: pip install openai")


def example_model_management():
    """Example: Model management"""
    print("\n" + "="*50)
    print("Example 4: Model Management")
    print("="*50)
    
    # List models
    response = requests.get(f"{BASE_URL}/v1/models")
    models = response.json()["models"]
    
    print("\nAvailable models:")
    for model in models:
        status = "✓ Loaded" if model["loaded"] else "○ Not loaded"
        print(f"  - {model['id']}: {model['name']} [{status}]")
    
    # Load a model
    print("\nLoading qwen-2.5-3b...")
    response = requests.post(f"{BASE_URL}/v1/models/qwen-2.5-3b/load")
    print(f"Status: {response.json()['status']}")
    
    # Check loaded models
    response = requests.get(f"{BASE_URL}/health")
    loaded = response.json()["loaded_models"]
    print(f"Currently loaded: {loaded}")
    
    # Unload model
    print("\nUnloading qwen-2.5-3b...")
    response = requests.post(f"{BASE_URL}/v1/models/qwen-2.5-3b/unload")
    print(f"Status: {response.json()['status']}")


if __name__ == "__main__":
    print("\n" + "="*50)
    print("Model Deploy API - Usage Examples")
    print("="*50)
    print("\nMake sure the server is running:")
    print("  python -m app.main")
    print("\n" + "="*50)
    
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        if response.status_code == 200:
            print("✓ Server is running\n")
            
            # Run examples
            example_model_management()
            example_chat_completion()
            example_streaming()
            example_with_openai_client()
            
            print("\n" + "="*50)
            print("All examples completed!")
            print("="*50 + "\n")
        else:
            print("✗ Server returned unexpected status")
            
    except requests.exceptions.ConnectionError:
        print("\n✗ Could not connect to server")
        print("Make sure the server is running: python -m app.main\n")
    except Exception as e:
        print(f"\n✗ Error: {e}\n")

