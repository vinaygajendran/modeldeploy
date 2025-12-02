Quick Postman Commands
1. Health Check
GET http://localhost:8000/health
2. List Models
GET http://localhost:8000/v1/models
3. Load Model
POST http://localhost:8000/v1/models/llama-3.2-3b/load
4. Chat Completion (Main Inference)
POST http://localhost:8000/v1/chat/completionsContent-Type: application/json{  "model": "llama-3.2-3b",  "messages": [    {"role": "user", "content": "What is Python?"}  ],  "max_tokens": 200}
5. With System Prompt
POST http://localhost:8000/v1/chat/completionsContent-Type: application/json{  "model": "llama-3.2-3b",  "messages": [    {"role": "system", "content": "You are a helpful coding assistant."},    {"role": "user", "content": "Write a hello world in Python"}  ],  "max_tokens": 100,  "temperature": 0.7}
6. Streaming (see response in real-time)
POST http://localhost:8000/v1/chat/completionsContent-Type: application/json{  "model": "llama-3.2-3b",  "messages": [    {"role": "user", "content": "Count from 1 to 10"}  ],  "stream": true}
7. Use Qwen Model
POST http://localhost:8000/v1/chat/completionsContent-Type: application/json{  "model": "qwen-2.5-3b",  "messages": [    {"role": "user", "content": "Explain quantum computing"}  ],  "max_tokens": 150}
8. Unload Model
POST http://localhost:8000/v1/models/llama-3.2-3b/unload
That's it. Start with #4 for inference.