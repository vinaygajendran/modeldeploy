from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse
from app.api.schemas import (
    ChatCompletionRequest, ChatCompletionResponse,
    CompletionRequest, CompletionResponse,
    ModelsResponse, ModelInfo, ChatMessage, ChatChoice, 
    CompletionChoice, Usage, HealthResponse, ModelLoadResponse,
    ChatCompletionChunk, StreamChoice, DeltaMessage
)
from app.core.model_manager import model_manager
from app.config import settings
import uuid
import json
import time
import logging
from typing import AsyncGenerator

logger = logging.getLogger(__name__)

router = APIRouter()


# ============== Health & Status ==============

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check API health and status"""
    return HealthResponse(
        status="healthy",
        gpu_enabled=settings.use_gpu,
        loaded_models=model_manager.get_loaded_models()
    )


@router.get("/v1/models", response_model=ModelsResponse)
async def list_models():
    """List all available models and their status"""
    models = model_manager.list_available_models()
    return ModelsResponse(models=[ModelInfo(**m) for m in models])


# ============== Model Management ==============

@router.post("/v1/models/{model_id}/load", response_model=ModelLoadResponse)
async def load_model(model_id: str):
    """Load a model into memory"""
    try:
        model_manager.load_model(model_id)
        return ModelLoadResponse(
            status="loaded",
            model=model_id,
            message=f"Model {model_id} loaded successfully"
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error loading model {model_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/v1/models/{model_id}/unload", response_model=ModelLoadResponse)
async def unload_model(model_id: str):
    """Unload a model from memory"""
    if model_manager.unload_model(model_id):
        return ModelLoadResponse(
            status="unloaded",
            model=model_id,
            message=f"Model {model_id} unloaded successfully"
        )
    else:
        return ModelLoadResponse(
            status="not_loaded",
            model=model_id,
            message=f"Model {model_id} was not loaded"
        )


# ============== Chat Completions ==============

async def stream_chat_response(
    model, 
    request: ChatCompletionRequest, 
    messages: list,
    completion_id: str
) -> AsyncGenerator[str, None]:
    """Generate streaming chat response"""
    created = int(time.time())
    
    try:
        stream = model.create_chat_completion(
            messages=messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            stop=request.stop,
            stream=True
        )
        
        for chunk in stream:
            if "choices" in chunk and len(chunk["choices"]) > 0:
                delta = chunk["choices"][0].get("delta", {})
                finish_reason = chunk["choices"][0].get("finish_reason")
                
                response_chunk = ChatCompletionChunk(
                    id=completion_id,
                    created=created,
                    model=request.model,
                    choices=[
                        StreamChoice(
                            index=0,
                            delta=DeltaMessage(
                                role=delta.get("role"),
                                content=delta.get("content")
                            ),
                            finish_reason=finish_reason
                        )
                    ]
                )
                
                yield f"data: {response_chunk.model_dump_json()}\n\n"
        
        yield "data: [DONE]\n\n"
        
    except Exception as e:
        logger.error(f"Streaming error: {e}")
        error_data = {"error": str(e)}
        yield f"data: {json.dumps(error_data)}\n\n"


@router.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """
    OpenAI-compatible chat completions endpoint.
    Supports both streaming and non-streaming responses.
    """
    # Get or load model
    model = model_manager.get_model(request.model)
    if model is None:
        try:
            model = model_manager.load_model(request.model)
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    # Prepare messages for llama-cpp
    messages = [{"role": m.role, "content": m.content} for m in request.messages]
    completion_id = f"chatcmpl-{uuid.uuid4().hex[:12]}"
    
    # Handle streaming
    if request.stream:
        return EventSourceResponse(
            stream_chat_response(model, request, messages, completion_id),
            media_type="text/event-stream"
        )
    
    # Non-streaming response
    try:
        response = model.create_chat_completion(
            messages=messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            stop=request.stop
        )
        
        return ChatCompletionResponse(
            id=completion_id,
            created=int(time.time()),
            model=request.model,
            choices=[
                ChatChoice(
                    index=0,
                    message=ChatMessage(
                        role="assistant",
                        content=response["choices"][0]["message"]["content"]
                    ),
                    finish_reason=response["choices"][0].get("finish_reason", "stop")
                )
            ],
            usage=Usage(
                prompt_tokens=response["usage"]["prompt_tokens"],
                completion_tokens=response["usage"]["completion_tokens"],
                total_tokens=response["usage"]["total_tokens"]
            )
        )
    except Exception as e:
        logger.error(f"Chat completion error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== Text Completions ==============

async def stream_completion_response(
    model,
    request: CompletionRequest,
    completion_id: str
) -> AsyncGenerator[str, None]:
    """Generate streaming text completion response"""
    created = int(time.time())
    
    try:
        stream = model.create_completion(
            prompt=request.prompt,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            stop=request.stop,
            stream=True
        )
        
        for chunk in stream:
            if "choices" in chunk and len(chunk["choices"]) > 0:
                text = chunk["choices"][0].get("text", "")
                finish_reason = chunk["choices"][0].get("finish_reason")
                
                response_chunk = {
                    "id": completion_id,
                    "object": "text_completion.chunk",
                    "created": created,
                    "model": request.model,
                    "choices": [{
                        "index": 0,
                        "text": text,
                        "finish_reason": finish_reason
                    }]
                }
                
                yield f"data: {json.dumps(response_chunk)}\n\n"
        
        yield "data: [DONE]\n\n"
        
    except Exception as e:
        logger.error(f"Streaming error: {e}")
        error_data = {"error": str(e)}
        yield f"data: {json.dumps(error_data)}\n\n"


@router.post("/v1/completions")
async def completions(request: CompletionRequest):
    """
    Text completions endpoint.
    Supports both streaming and non-streaming responses.
    """
    # Get or load model
    model = model_manager.get_model(request.model)
    if model is None:
        try:
            model = model_manager.load_model(request.model)
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    completion_id = f"cmpl-{uuid.uuid4().hex[:12]}"
    
    # Handle streaming
    if request.stream:
        return EventSourceResponse(
            stream_completion_response(model, request, completion_id),
            media_type="text/event-stream"
        )
    
    # Non-streaming response
    try:
        response = model.create_completion(
            prompt=request.prompt,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            stop=request.stop
        )
        
        return CompletionResponse(
            id=completion_id,
            created=int(time.time()),
            model=request.model,
            choices=[
                CompletionChoice(
                    index=0,
                    text=response["choices"][0]["text"],
                    finish_reason=response["choices"][0].get("finish_reason", "stop")
                )
            ],
            usage=Usage(
                prompt_tokens=response["usage"]["prompt_tokens"],
                completion_tokens=response["usage"]["completion_tokens"],
                total_tokens=response["usage"]["total_tokens"]
            )
        )
    except Exception as e:
        logger.error(f"Completion error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

