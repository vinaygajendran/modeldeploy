from llama_cpp import Llama
from typing import Dict, Optional, List, Any
from app.config import settings
import threading
import logging

logger = logging.getLogger(__name__)


class ModelManager:
    """
    Singleton class to manage model loading and inference.
    Handles loading/unloading GGUF models via llama-cpp-python.
    """
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._models: Dict[str, Llama] = {}
                    cls._instance._current_model: Optional[str] = None
                    cls._instance._initialized = True
        return cls._instance
    
    def list_available_models(self) -> List[Dict[str, Any]]:
        """
        List all configured models and their status.
        
        Returns:
            List of model info dictionaries with id, name, filename, 
            downloaded status, and loaded status.
        """
        models = []
        for model_id, config in settings.models_config.items():
            model_path = settings.models_dir / config["filename"]
            models.append({
                "id": model_id,
                "name": config["name"],
                "filename": config["filename"],
                "downloaded": model_path.exists(),
                "loaded": model_id in self._models
            })
        return models
    
    def get_model_config(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Get configuration for a specific model"""
        return settings.models_config.get(model_id)
    
    def load_model(self, model_id: str) -> Llama:
        """
        Load a model into memory.
        
        Args:
            model_id: The model identifier from config.yaml
            
        Returns:
            Loaded Llama model instance
            
        Raises:
            ValueError: If model_id is not in configuration
            FileNotFoundError: If model file doesn't exist
        """
        # Return if already loaded
        if model_id in self._models:
            logger.info(f"Model {model_id} already loaded")
            return self._models[model_id]
        
        # Validate model exists in config
        if model_id not in settings.models_config:
            raise ValueError(f"Unknown model: {model_id}. Available: {list(settings.models_config.keys())}")
        
        config = settings.models_config[model_id]
        model_path = settings.models_dir / config["filename"]
        
        # Check if file exists
        if not model_path.exists():
            raise FileNotFoundError(
                f"Model file not found: {model_path}. "
                f"Run 'python download_models.py' to download models."
            )
        
        logger.info(f"Loading model: {config['name']} from {model_path}")
        logger.info(f"GPU enabled: {settings.use_gpu}, Threads: {settings.n_threads}")
        
        # Load model with llama-cpp-python
        model = Llama(
            model_path=str(model_path),
            n_ctx=settings.n_ctx,
            n_threads=settings.n_threads,
            n_gpu_layers=-1 if settings.use_gpu else 0,  # -1 = all layers on GPU
            chat_format=config.get("chat_format", "chatml"),
            verbose=False
        )
        
        self._models[model_id] = model
        self._current_model = model_id
        logger.info(f"Model loaded successfully: {model_id}")
        
        return model
    
    def get_model(self, model_id: str) -> Optional[Llama]:
        """
        Get a loaded model by ID.
        
        Args:
            model_id: The model identifier
            
        Returns:
            Llama model instance or None if not loaded
        """
        return self._models.get(model_id)
    
    def unload_model(self, model_id: str) -> bool:
        """
        Unload a model from memory.
        
        Args:
            model_id: The model identifier
            
        Returns:
            True if model was unloaded, False if it wasn't loaded
        """
        if model_id in self._models:
            del self._models[model_id]
            logger.info(f"Model unloaded: {model_id}")
            
            if self._current_model == model_id:
                self._current_model = None
            return True
        return False
    
    def unload_all_models(self):
        """Unload all models from memory"""
        for model_id in list(self._models.keys()):
            self.unload_model(model_id)
        logger.info("All models unloaded")
    
    def get_loaded_models(self) -> List[str]:
        """Get list of currently loaded model IDs"""
        return list(self._models.keys())
    
    def is_model_loaded(self, model_id: str) -> bool:
        """Check if a model is currently loaded"""
        return model_id in self._models


# Global model manager instance
model_manager = ModelManager()

