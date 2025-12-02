from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Union
from enum import Enum


# ============== Request Schemas ==============

class ChatMessage(BaseModel):
    """A single message in a chat conversation"""
    role: Literal["system", "user", "assistant"]
    content: str


class ChatCompletionRequest(BaseModel):
    """Request body for chat completions (OpenAI-compatible)"""
    model: str = Field(..., description="Model ID to use for completion")
    messages: List[ChatMessage] = Field(..., description="List of messages in the conversation")
    max_tokens: Optional[int] = Field(512, description="Maximum tokens to generate")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    top_p: Optional[float] = Field(0.9, ge=0.0, le=1.0, description="Nucleus sampling parameter")
    stream: Optional[bool] = Field(False, description="Whether to stream the response")
    stop: Optional[Union[str, List[str]]] = Field(None, description="Stop sequences")


class CompletionRequest(BaseModel):
    """Request body for text completions"""
    model: str = Field(..., description="Model ID to use for completion")
    prompt: str = Field(..., description="The prompt to complete")
    max_tokens: Optional[int] = Field(512, description="Maximum tokens to generate")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    top_p: Optional[float] = Field(0.9, ge=0.0, le=1.0, description="Nucleus sampling parameter")
    stream: Optional[bool] = Field(False, description="Whether to stream the response")
    stop: Optional[Union[str, List[str]]] = Field(None, description="Stop sequences")


# ============== Response Schemas ==============

class ModelInfo(BaseModel):
    """Information about a model"""
    id: str
    name: str
    filename: str
    downloaded: bool
    loaded: bool


class ModelsResponse(BaseModel):
    """Response for listing models"""
    models: List[ModelInfo]


class ChatChoice(BaseModel):
    """A single completion choice"""
    index: int
    message: ChatMessage
    finish_reason: Optional[str] = None


class CompletionChoice(BaseModel):
    """A single text completion choice"""
    index: int
    text: str
    finish_reason: Optional[str] = None


class Usage(BaseModel):
    """Token usage information"""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    """Response for chat completions (OpenAI-compatible)"""
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatChoice]
    usage: Usage


class CompletionResponse(BaseModel):
    """Response for text completions"""
    id: str
    object: str = "text_completion"
    created: int
    model: str
    choices: List[CompletionChoice]
    usage: Usage


# ============== Streaming Schemas ==============

class DeltaMessage(BaseModel):
    """Delta content for streaming"""
    role: Optional[str] = None
    content: Optional[str] = None


class StreamChoice(BaseModel):
    """Streaming choice"""
    index: int
    delta: DeltaMessage
    finish_reason: Optional[str] = None


class ChatCompletionChunk(BaseModel):
    """Streaming chunk for chat completions"""
    id: str
    object: str = "chat.completion.chunk"
    created: int
    model: str
    choices: List[StreamChoice]


# ============== Status Schemas ==============

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    gpu_enabled: bool
    loaded_models: List[str]


class ModelLoadResponse(BaseModel):
    """Response after loading/unloading a model"""
    status: str
    model: str
    message: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    detail: Optional[str] = None

