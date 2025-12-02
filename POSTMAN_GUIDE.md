# Postman Testing Guide for Model Deploy API

## 🚀 Quick Setup

1. **Start the server** (if not already running):
   ```powershell
   cd C:\Users\user\Documents\CODE\modeldeploy
   .\venv\Scripts\activate
   python -m app.main
   ```

2. **Open Postman** and create a new collection called "Model Deploy API"

3. **Base URL**: `http://localhost:8000`

---

## 📡 API Endpoints to Test

### 1. Health Check ✅

**GET** `http://localhost:8000/health`

**Headers**: None required

**Expected Response**:
```json
{
  "status": "healthy",
  "gpu_enabled": false,
  "loaded_models": []
}
```

---

### 2. List Available Models 📋

**GET** `http://localhost:8000/v1/models`

**Headers**: None required

**Expected Response**:
```json
{
  "models": [
    {
      "id": "llama-3.2-3b",
      "name": "Llama 3.2 3B Instruct",
      "filename": "Llama-3.2-3B-Instruct-Q4_K_M.gguf",
      "downloaded": true,
      "loaded": false
    },
    {
      "id": "qwen-2.5-3b",
      "name": "Qwen 2.5 3B Instruct",
      "filename": "qwen2.5-3b-instruct-q4_k_m.gguf",
      "downloaded": true,
      "loaded": false
    }
  ]
}
```

---

### 3. Load a Model 🔄

**POST** `http://localhost:8000/v1/models/llama-3.2-3b/load`

**Headers**: 
- `Content-Type: application/json`

**Body**: None (empty)

**Expected Response**:
```json
{
  "status": "loaded",
  "model": "llama-3.2-3b",
  "message": "Model llama-3.2-3b loaded successfully"
}
```

**Note**: This takes ~2 seconds. The model stays loaded until you unload it.

---

### 4. Chat Completion (Main Inference Endpoint) 💬

**POST** `http://localhost:8000/v1/chat/completions`

**Headers**: 
- `Content-Type: application/json`

**Body** (raw JSON):
```json
{
  "model": "llama-3.2-3b",
  "messages": [
    {
      "role": "user",
      "content": "What is Python?"
    }
  ],
  "max_tokens": 100,
  "temperature": 0.7
}
```

**Expected Response**:
```json
{
  "id": "chatcmpl-abc123def456",
  "object": "chat.completion",
  "created": 1701234567,
  "model": "llama-3.2-3b",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Python is a high-level, interpreted programming language..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 15,
    "completion_tokens": 87,
    "total_tokens": 102
  }
}
```

---

### 5. Chat with System Prompt 🎯

**POST** `http://localhost:8000/v1/chat/completions`

**Body** (raw JSON):
```json
{
  "model": "llama-3.2-3b",
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful coding assistant. Keep answers brief and practical."
    },
    {
      "role": "user",
      "content": "How do I read a file in Python?"
    }
  ],
  "max_tokens": 150,
  "temperature": 0.7
}
```

---

### 6. Multi-turn Conversation 🔄

**POST** `http://localhost:8000/v1/chat/completions`

**Body** (raw JSON):
```json
{
  "model": "qwen-2.5-3b",
  "messages": [
    {
      "role": "user",
      "content": "What is FastAPI?"
    },
    {
      "role": "assistant",
      "content": "FastAPI is a modern, fast web framework for building APIs with Python."
    },
    {
      "role": "user",
      "content": "What are its main advantages?"
    }
  ],
  "max_tokens": 200,
  "temperature": 0.7
}
```

---

### 7. Text Completion (Alternative Endpoint) 📝

**POST** `http://localhost:8000/v1/completions`

**Body** (raw JSON):
```json
{
  "model": "llama-3.2-3b",
  "prompt": "Once upon a time in a land far away,",
  "max_tokens": 100,
  "temperature": 0.8
}
```

**Expected Response**:
```json
{
  "id": "cmpl-abc123def456",
  "object": "text_completion",
  "created": 1701234567,
  "model": "llama-3.2-3b",
  "choices": [
    {
      "index": 0,
      "text": " there lived a brave knight...",
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 90,
    "total_tokens": 100
  }
}
```

---

### 8. Streaming Response 🌊

**POST** `http://localhost:8000/v1/chat/completions`

**Body** (raw JSON):
```json
{
  "model": "llama-3.2-3b",
  "messages": [
    {
      "role": "user",
      "content": "Write a short poem about coding"
    }
  ],
  "max_tokens": 100,
  "stream": true
}
```

**Note**: In Postman, you'll see the response stream in real-time. Each chunk looks like:
```
data: {"id":"chatcmpl-xxx","object":"chat.completion.chunk","created":1701234567,"model":"llama-3.2-3b","choices":[{"index":0,"delta":{"content":"Code"},"finish_reason":null}]}

data: {"id":"chatcmpl-xxx","object":"chat.completion.chunk","created":1701234567,"model":"llama-3.2-3b","choices":[{"index":0,"delta":{"content":" flows"},"finish_reason":null}]}

data: [DONE]
```

---

### 9. Unload Model 🔽

**POST** `http://localhost:8000/v1/models/llama-3.2-3b/unload`

**Headers**: 
- `Content-Type: application/json`

**Body**: None (empty)

**Expected Response**:
```json
{
  "status": "unloaded",
  "model": "llama-3.2-3b",
  "message": "Model llama-3.2-3b unloaded successfully"
}
```

---

## 🎯 Common Test Scenarios

### Scenario 1: Quick Question
```json
{
  "model": "llama-3.2-3b",
  "messages": [
    {"role": "user", "content": "What is 2+2?"}
  ],
  "max_tokens": 50,
  "temperature": 0.1
}
```

### Scenario 2: Code Generation
```json
{
  "model": "qwen-2.5-3b",
  "messages": [
    {
      "role": "system",
      "content": "You are an expert Python programmer."
    },
    {
      "role": "user",
      "content": "Write a function to reverse a string"
    }
  ],
  "max_tokens": 200,
  "temperature": 0.7
}
```

### Scenario 3: Creative Writing
```json
{
  "model": "llama-3.2-3b",
  "messages": [
    {
      "role": "user",
      "content": "Write a haiku about artificial intelligence"
    }
  ],
  "max_tokens": 50,
  "temperature": 0.9
}
```

### Scenario 4: Explain Like I'm 5
```json
{
  "model": "qwen-2.5-3b",
  "messages": [
    {
      "role": "system",
      "content": "Explain concepts in simple terms for a 5-year-old."
    },
    {
      "role": "user",
      "content": "What is machine learning?"
    }
  ],
  "max_tokens": 150,
  "temperature": 0.7
}
```

---

## ⚙️ Parameter Guide

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | string | required | Model ID: `llama-3.2-3b` or `qwen-2.5-3b` |
| `messages` | array | required | List of message objects with `role` and `content` |
| `max_tokens` | integer | 512 | Maximum tokens to generate |
| `temperature` | float | 0.7 | Randomness (0.0-2.0). Lower = more focused |
| `top_p` | float | 0.9 | Nucleus sampling (0.0-1.0) |
| `stream` | boolean | false | Enable streaming response |
| `stop` | string/array | null | Stop sequences |

### Temperature Guide:
- **0.1-0.3**: Factual, deterministic (math, code)
- **0.7**: Balanced (default, general use)
- **0.9-1.2**: Creative (stories, brainstorming)

---

## 🔍 Testing Workflow

### Step-by-Step Test Flow:

1. **Check Health**
   - `GET /health`
   - Verify server is running

2. **List Models**
   - `GET /v1/models`
   - Confirm models are downloaded

3. **Load Model**
   - `POST /v1/models/llama-3.2-3b/load`
   - Wait ~2 seconds

4. **Test Inference**
   - `POST /v1/chat/completions`
   - Try different prompts

5. **Test Streaming**
   - Same endpoint with `"stream": true`

6. **Switch Models**
   - Unload current: `POST /v1/models/llama-3.2-3b/unload`
   - Load new: `POST /v1/models/qwen-2.5-3b/load`
   - Test again

7. **Compare Performance**
   - Note response times
   - Compare quality

---

## 📊 Expected Response Times (CPU)

| Scenario | Tokens | Expected Time |
|----------|--------|---------------|
| Short answer | 5-10 | 2-3 seconds |
| Medium answer | 50-100 | 6-12 seconds |
| Long answer | 200+ | 20-30 seconds |

---

## ❌ Common Errors

### Error: Model not found
```json
{
  "detail": "Unknown model: invalid-model. Available: ['llama-3.2-3b', 'qwen-2.5-3b']"
}
```
**Solution**: Use correct model ID

### Error: Model file not found
```json
{
  "detail": "Model file not found: ... Run 'python download_models.py' to download models."
}
```
**Solution**: Download models first

### Error: Connection refused
```
Could not send request
```
**Solution**: Start the server with `python -m app.main`

---

## 💡 Pro Tips

1. **Save requests as Postman Collection** for easy reuse
2. **Use Environment Variables** for base URL
3. **Test both models** to see which works better for your use case
4. **Monitor server logs** in the terminal while testing
5. **Start with short prompts** to verify setup before long generations

---

## 🎨 Postman Collection JSON

You can import this into Postman:

```json
{
  "info": {
    "name": "Model Deploy API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "http://localhost:8000/health",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["health"]
        }
      }
    },
    {
      "name": "List Models",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "http://localhost:8000/v1/models",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["v1", "models"]
        }
      }
    },
    {
      "name": "Load Model",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": {
          "raw": "http://localhost:8000/v1/models/llama-3.2-3b/load",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["v1", "models", "llama-3.2-3b", "load"]
        }
      }
    },
    {
      "name": "Chat Completion",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"model\": \"llama-3.2-3b\",\n  \"messages\": [\n    {\n      \"role\": \"user\",\n      \"content\": \"What is Python?\"\n    }\n  ],\n  \"max_tokens\": 100,\n  \"temperature\": 0.7\n}"
        },
        "url": {
          "raw": "http://localhost:8000/v1/chat/completions",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["v1", "chat", "completions"]
        }
      }
    }
  ]
}
```

Save this as `Model_Deploy_API.postman_collection.json` and import into Postman!

---

## 🌐 Alternative: Using cURL

If you prefer command line:

```bash
# Health check
curl http://localhost:8000/health

# List models
curl http://localhost:8000/v1/models

# Load model
curl -X POST http://localhost:8000/v1/models/llama-3.2-3b/load

# Chat completion
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.2-3b",
    "messages": [{"role": "user", "content": "Hello!"}],
    "max_tokens": 50
  }'
```

---

**Ready to test! 🚀** Start with the health check and work your way through the endpoints.

