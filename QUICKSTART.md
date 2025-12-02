# Model Deploy - Quick Start Guide

## ✅ Setup Complete!

Your model serving API is fully configured and tested with:
- **Llama 3.2 3B Instruct** (Q4_K_M quantized) - 2.02GB
- **Qwen 2.5 3B Instruct** (Q4_K_M quantized) - 2.10GB

## 🚀 Quick Commands

### Start the Server
```powershell
cd C:\Users\user\Documents\CODE\modeldeploy
.\venv\Scripts\activate
python -m app.main
```

Server will be available at: `http://localhost:8000`

### Run Tests
```powershell
# In a new terminal
cd C:\Users\user\Documents\CODE\modeldeploy
.\venv\Scripts\activate
python test_api.py
```

### Run Examples
```powershell
python example_usage.py
```

## 📡 API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### List Models
```bash
curl http://localhost:8000/v1/models
```

### Load a Model
```bash
curl -X POST http://localhost:8000/v1/models/llama-3.2-3b/load
```

### Chat Completion
```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.2-3b",
    "messages": [
      {"role": "user", "content": "Hello!"}
    ],
    "max_tokens": 100
  }'
```

### Streaming Chat
```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.2-3b",
    "messages": [
      {"role": "user", "content": "Write a poem"}
    ],
    "stream": true
  }'
```

## 🐍 Python Usage

### Basic Example
```python
import requests

response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "model": "llama-3.2-3b",
        "messages": [
            {"role": "user", "content": "What is Python?"}
        ],
        "max_tokens": 200
    }
)

print(response.json()["choices"][0]["message"]["content"])
```

### With OpenAI Client
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="not-needed"
)

response = client.chat.completions.create(
    model="llama-3.2-3b",
    messages=[{"role": "user", "content": "Hello!"}]
)

print(response.choices[0].message.content)
```

## ⚙️ Configuration

Edit `config.yaml` to customize:

```yaml
inference:
  use_gpu: false      # Set to true for GPU acceleration
  n_threads: 8        # CPU threads (adjust for your system)
  n_ctx: 4096         # Context window size
  max_tokens: 512     # Default max generation
```

### Enable GPU (Optional)

1. Install CUDA toolkit
2. Reinstall llama-cpp-python with CUDA:
   ```powershell
   pip uninstall llama-cpp-python
   $env:CMAKE_ARGS="-DLLAMA_CUBLAS=on"
   pip install llama-cpp-python --no-cache-dir
   ```
3. Set `use_gpu: true` in `config.yaml`

## 📊 API Documentation

Interactive API docs available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔧 Troubleshooting

### Server won't start
- Make sure virtual environment is activated
- Check if port 8000 is already in use
- Verify all dependencies are installed: `pip install -r requirements.txt`

### Out of memory
- Reduce `n_ctx` in config.yaml (try 2048)
- Close other applications
- Use only one model at a time

### Slow inference
- Increase `n_threads` (but don't exceed CPU cores)
- Consider GPU acceleration
- Use smaller quantized models (Q4_K_S instead of Q4_K_M)

## 📝 Project Structure

```
modeldeploy/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Configuration
│   ├── api/
│   │   ├── routes.py        # API endpoints
│   │   └── schemas.py       # Request/response models
│   └── core/
│       └── model_manager.py # Model management
├── models/                   # Downloaded GGUF files
├── config.yaml              # Configuration
├── download_models.py       # Download script
├── test_api.py              # Test suite
├── example_usage.py         # Usage examples
└── requirements.txt
```

## 🎯 Next Steps

1. **Try both models**: Test Llama and Qwen to see which works better for your use case
2. **Adjust settings**: Tune `temperature`, `top_p`, and `max_tokens` for your needs
3. **Integrate**: Use the OpenAI-compatible API in your applications
4. **Monitor**: Check server logs for performance metrics
5. **Scale**: Consider GPU acceleration for faster inference

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [llama.cpp GitHub](https://github.com/ggerganov/llama.cpp)
- [Hugging Face Models](https://huggingface.co/models?library=gguf)

---

**Tested and Working on:**
- Windows 11
- Python 3.13
- CPU: 16 vCPUs, 64GB RAM
- Models: Llama 3.2 3B & Qwen 2.5 3B (Q4_K_M)

