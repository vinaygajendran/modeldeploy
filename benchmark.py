#!/usr/bin/env python3
"""
Benchmark script to measure latency and throughput of Model Deploy API
"""

import requests
import time
import json
from statistics import mean, median, stdev

BASE_URL = "http://localhost:8000"


def benchmark_chat_completion(model_id: str, num_requests: int = 5):
    """Benchmark chat completion latency"""
    print(f"\n{'='*60}")
    print(f"Benchmarking: {model_id}")
    print(f"{'='*60}")
    
    # Load model first
    print(f"\nLoading model...")
    start = time.time()
    response = requests.post(f"{BASE_URL}/v1/models/{model_id}/load")
    load_time = time.time() - start
    print(f"Model load time: {load_time:.2f}s")
    
    if response.status_code != 200:
        print(f"Failed to load model: {response.json()}")
        return
    
    # Test prompts of varying lengths
    test_cases = [
        {
            "name": "Short prompt (simple question)",
            "messages": [{"role": "user", "content": "What is 2+2?"}],
            "max_tokens": 50
        },
        {
            "name": "Medium prompt (explanation request)",
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Explain what Python is in 2 sentences."}
            ],
            "max_tokens": 100
        },
        {
            "name": "Long prompt (code generation)",
            "messages": [
                {"role": "system", "content": "You are an expert Python programmer."},
                {"role": "user", "content": "Write a Python function to sort a list of dictionaries by a specific key. Include docstring and type hints."}
            ],
            "max_tokens": 200
        }
    ]
    
    for test_case in test_cases:
        print(f"\n{'-'*60}")
        print(f"Test: {test_case['name']}")
        print(f"{'-'*60}")
        
        latencies = []
        ttfts = []  # Time to first token
        tokens_per_sec = []
        prompt_tokens_list = []
        completion_tokens_list = []
        
        for i in range(num_requests):
            print(f"Request {i+1}/{num_requests}...", end=" ", flush=True)
            
            payload = {
                "model": model_id,
                "messages": test_case["messages"],
                "max_tokens": test_case["max_tokens"],
                "temperature": 0.7
            }
            
            start = time.time()
            response = requests.post(
                f"{BASE_URL}/v1/chat/completions",
                json=payload
            )
            end = time.time()
            
            if response.status_code == 200:
                result = response.json()
                latency = end - start
                latencies.append(latency)
                
                prompt_tokens = result["usage"]["prompt_tokens"]
                completion_tokens = result["usage"]["completion_tokens"]
                total_tokens = result["usage"]["total_tokens"]
                
                prompt_tokens_list.append(prompt_tokens)
                completion_tokens_list.append(completion_tokens)
                
                # Calculate tokens per second
                tps = completion_tokens / latency if latency > 0 else 0
                tokens_per_sec.append(tps)
                
                print(f"✓ {latency:.2f}s ({tps:.1f} tok/s)")
            else:
                print(f"✗ Failed: {response.status_code}")
        
        if latencies:
            print(f"\n{'Metric':<30} {'Value'}")
            print(f"{'-'*50}")
            print(f"{'Requests completed:':<30} {len(latencies)}")
            print(f"{'Average prompt tokens:':<30} {mean(prompt_tokens_list):.1f}")
            print(f"{'Average completion tokens:':<30} {mean(completion_tokens_list):.1f}")
            print(f"\n{'Latency (Total Time):':<30}")
            print(f"  {'Mean:':<28} {mean(latencies):.3f}s")
            print(f"  {'Median:':<28} {median(latencies):.3f}s")
            print(f"  {'Min:':<28} {min(latencies):.3f}s")
            print(f"  {'Max:':<28} {max(latencies):.3f}s")
            if len(latencies) > 1:
                print(f"  {'Std Dev:':<28} {stdev(latencies):.3f}s")
            
            print(f"\n{'Throughput:':<30}")
            print(f"  {'Mean tokens/sec:':<28} {mean(tokens_per_sec):.2f}")
            print(f"  {'Median tokens/sec:':<28} {median(tokens_per_sec):.2f}")
            print(f"  {'Min tokens/sec:':<28} {min(tokens_per_sec):.2f}")
            print(f"  {'Max tokens/sec:':<28} {max(tokens_per_sec):.2f}")
    
    # Unload model
    print(f"\n{'-'*60}")
    print("Unloading model...")
    requests.post(f"{BASE_URL}/v1/models/{model_id}/unload")
    print("Done!")


def benchmark_streaming(model_id: str):
    """Benchmark streaming latency (time to first token)"""
    print(f"\n{'='*60}")
    print(f"Streaming Benchmark: {model_id}")
    print(f"{'='*60}")
    
    # Load model
    requests.post(f"{BASE_URL}/v1/models/{model_id}/load")
    
    payload = {
        "model": model_id,
        "messages": [
            {"role": "user", "content": "Write a short story about a robot."}
        ],
        "max_tokens": 200,
        "stream": True
    }
    
    print("\nMeasuring time to first token (TTFT)...")
    ttfts = []
    
    for i in range(3):
        print(f"Request {i+1}/3...", end=" ", flush=True)
        
        start = time.time()
        response = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            json=payload,
            stream=True
        )
        
        first_token_time = None
        token_count = 0
        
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
                        if content and first_token_time is None:
                            first_token_time = time.time() - start
                        if content:
                            token_count += 1
                    except json.JSONDecodeError:
                        pass
        
        total_time = time.time() - start
        
        if first_token_time:
            ttfts.append(first_token_time)
            print(f"✓ TTFT: {first_token_time:.3f}s, Total: {total_time:.2f}s ({token_count} chunks)")
    
    if ttfts:
        print(f"\n{'Time to First Token (TTFT):':<30}")
        print(f"  {'Mean:':<28} {mean(ttfts):.3f}s")
        print(f"  {'Median:':<28} {median(ttfts):.3f}s")
        print(f"  {'Min:':<28} {min(ttfts):.3f}s")
        print(f"  {'Max:':<28} {max(ttfts):.3f}s")
    
    # Unload model
    requests.post(f"{BASE_URL}/v1/models/{model_id}/unload")


def main():
    print("\n" + "="*60)
    print("Model Deploy API - Performance Benchmark")
    print("="*60)
    
    try:
        # Check server
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        if response.status_code != 200:
            print("✗ Server not responding correctly")
            return
        
        print("✓ Server is running")
        
        # Get available models
        response = requests.get(f"{BASE_URL}/v1/models")
        models = response.json()["models"]
        
        downloaded_models = [m for m in models if m["downloaded"]]
        
        if not downloaded_models:
            print("\n✗ No models downloaded")
            return
        
        print(f"\nFound {len(downloaded_models)} downloaded model(s)")
        
        # Benchmark each model
        for model in downloaded_models:
            benchmark_chat_completion(model["id"], num_requests=5)
            benchmark_streaming(model["id"])
        
        print("\n" + "="*60)
        print("Benchmark Complete!")
        print("="*60)
        print("\nKey Metrics:")
        print("  - Latency: Total time from request to response")
        print("  - TTFT: Time to First Token (streaming)")
        print("  - Throughput: Tokens generated per second")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Could not connect to server")
        print("Make sure the server is running: python -m app.main\n")
    except Exception as e:
        print(f"\n✗ Error: {e}\n")


if __name__ == "__main__":
    main()

