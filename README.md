# Model Deploy

A lightweight Python API for serving LLM inference with GGUF quantized models. Similar to LM Studio or vLLM, but simpler and focused on CPU inference.

## Features

- 🚀 **OpenAI-compatible API** - Works with existing OpenAI clients
- 💻 **CPU Optimized** - Designed for CPU inference with quantized GGUF models
- 🔧 **Configurable** - Easy YAML configuration for models and settings
- 📡 **Streaming Support** - Server-Sent Events for real-time responses
- 🔄 **Hot Loading** - Load/unload models without restarting

## Supported Models

- **Llama 3.2 3B Instruct** (Q4_K_M quantized)
- **Qwen 2.5 3B Instruct** (Q4_K_M quantized)

## Quick Start

### 1. Create Virtual Environment

```bash
cd modeldeploy
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

> **Note for Windows**: If `llama-cpp-python` fails to install, you may need to install it with:
> ```bash
> pip install llama-cpp-python --prefer-binary
> ```

### 3. Download Models

```bash
# Download all models
python download_models.py

# Or download a specific model
python download_models.py llama-3.2-3b

# List available models
python download_models.py --list
```

### 4. Start the Server

```bash
python -m app.main
```

The API will be available at `http://localhost:8000`

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API info |
| `/health` | GET | Health check |
| `/docs` | GET | Swagger UI documentation |
| `/v1/models` | GET | List available models |
| `/v1/models/{id}/load` | POST | Load a model |
| `/v1/models/{id}/unload` | POST | Unload a model |
| `/v1/chat/completions` | POST | Chat completions (OpenAI-compatible) |
| `/v1/completions` | POST | Text completions |

## Usage Examples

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
      {"role": "user", "content": "Hello, how are you?"}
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
      {"role": "user", "content": "Write a short poem about coding"}
    ],
    "stream": true
  }'
```

### Python Client Example

```python
import requests

# Chat completion
response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "model": "llama-3.2-3b",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "What is Python?"}
        ],
        "max_tokens": 200
    }
)
print(response.json()["choices"][0]["message"]["content"])
```

### Using with OpenAI Python Client

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="not-needed"  # API key not required
)

response = client.chat.completions.create(
    model="llama-3.2-3b",
    messages=[
        {"role": "user", "content": "Hello!"}
    ]
)
print(response.choices[0].message.content)
```

## Configuration

Edit `config.yaml` to customize settings:

```yaml
server:
  host: "0.0.0.0"
  port: 8000

inference:
  use_gpu: false      # Set to true if you have CUDA
  n_threads: 8        # CPU threads (adjust for your VM)
  n_ctx: 4096         # Context window
  max_tokens: 512     # Default max generation

models:
  llama-3.2-3b:
    name: "Llama 3.2 3B Instruct"
    repo_id: "bartowski/Llama-3.2-3B-Instruct-GGUF"
    filename: "Llama-3.2-3B-Instruct-Q4_K_M.gguf"
    chat_format: "llama-3"
```

### Environment Variables

You can also configure via environment variables (prefix with `MODELDEPLOY_`):

```bash
export MODELDEPLOY_USE_GPU=true
export MODELDEPLOY_N_THREADS=16
```

## GPU Support

To enable GPU acceleration:

1. Install CUDA toolkit
2. Reinstall llama-cpp-python with CUDA support:
   ```bash
   CMAKE_ARGS="-DLLAMA_CUBLAS=on" pip install llama-cpp-python --force-reinstall --no-cache-dir
   ```
3. Set `use_gpu: true` in `config.yaml`

## Project Structure

```
modeldeploy/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Configuration management
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py        # API endpoints
│   │   └── schemas.py       # Pydantic models
│   └── core/
│       ├── __init__.py
│       └── model_manager.py # Model loading/management
├── models/                   # Downloaded GGUF files
├── config.yaml              # Configuration file
├── download_models.py       # Model download script
├── requirements.txt
└── README.md
```

## Troubleshooting

### Model download fails
- Check your internet connection
- Ensure you have enough disk space (~2-3GB per model)
- Try downloading manually from Hugging Face

### Out of memory
- Reduce `n_ctx` in config.yaml
- Use smaller quantized models (Q4_K_S instead of Q4_K_M)
- Close other applications

### Slow inference
- Increase `n_threads` (but don't exceed CPU cores)
- Use GPU if available
- Consider smaller models

## License

MIT License

