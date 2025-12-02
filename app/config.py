from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Dict, Any, Optional
import yaml
from pathlib import Path
import os


class Settings(BaseSettings):
    """Application settings with YAML config support"""
    
    # Server settings
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Inference settings
    use_gpu: bool = False
    n_threads: int = 8
    n_ctx: int = 4096
    max_tokens: int = 512
    
    # Paths
    base_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent)
    models_dir: Optional[Path] = None
    config_path: Optional[Path] = None
    
    # Model configs loaded from YAML
    models_config: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        env_prefix = "MODELDEPLOY_"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Set default paths relative to base_dir
        if self.models_dir is None:
            self.models_dir = self.base_dir / "models"
        if self.config_path is None:
            self.config_path = self.base_dir / "config.yaml"
    
    def load_config(self) -> "Settings":
        """Load configuration from YAML file"""
        if self.config_path and self.config_path.exists():
            with open(self.config_path) as f:
                config = yaml.safe_load(f)
                
                # Load server settings
                if "server" in config:
                    for key, val in config["server"].items():
                        if hasattr(self, key):
                            setattr(self, key, val)
                
                # Load inference settings
                if "inference" in config:
                    for key, val in config["inference"].items():
                        if hasattr(self, key):
                            setattr(self, key, val)
                
                # Load model configurations
                self.models_config = config.get("models", {})
        
        # Ensure models directory exists
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        return self


# Global settings instance
settings = Settings().load_config()

