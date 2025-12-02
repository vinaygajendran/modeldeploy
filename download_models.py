#!/usr/bin/env python3
"""
Download GGUF models from Hugging Face Hub.

Usage:
    python download_models.py              # Download all configured models
    python download_models.py llama-3.2-3b # Download specific model
    python download_models.py --list       # List available models
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from huggingface_hub import hf_hub_download
from app.config import settings


def list_models():
    """List all configured models"""
    print("\nConfigured Models:")
    print("-" * 60)
    
    for model_id, config in settings.models_config.items():
        model_path = settings.models_dir / config["filename"]
        status = "✓ Downloaded" if model_path.exists() else "✗ Not downloaded"
        
        print(f"\n  ID: {model_id}")
        print(f"  Name: {config['name']}")
        print(f"  Repo: {config['repo_id']}")
        print(f"  File: {config['filename']}")
        print(f"  Status: {status}")
    
    print("\n" + "-" * 60)


def download_model(model_id: str):
    """Download a specific model from Hugging Face"""
    if model_id not in settings.models_config:
        print(f"Error: Unknown model '{model_id}'")
        print(f"Available models: {list(settings.models_config.keys())}")
        return False
    
    config = settings.models_config[model_id]
    local_path = settings.models_dir / config["filename"]
    
    if local_path.exists():
        print(f"Model already exists: {local_path}")
        return True
    
    print(f"\nDownloading: {config['name']}")
    print(f"  From: {config['repo_id']}")
    print(f"  File: {config['filename']}")
    print(f"  To: {settings.models_dir}")
    print("\nThis may take a while depending on your connection speed...")
    
    try:
        downloaded_path = hf_hub_download(
            repo_id=config["repo_id"],
            filename=config["filename"],
            local_dir=settings.models_dir,
            local_dir_use_symlinks=False
        )
        print(f"\n✓ Downloaded successfully: {downloaded_path}")
        return True
    except Exception as e:
        print(f"\n✗ Download failed: {e}")
        return False


def download_all_models():
    """Download all configured models"""
    print("\nDownloading all configured models...")
    print(f"Models directory: {settings.models_dir}")
    
    settings.models_dir.mkdir(parents=True, exist_ok=True)
    
    success = True
    for model_id in settings.models_config.keys():
        if not download_model(model_id):
            success = False
    
    return success


def main():
    parser = argparse.ArgumentParser(
        description="Download GGUF models from Hugging Face Hub"
    )
    parser.add_argument(
        "model_id",
        nargs="?",
        help="Specific model ID to download (optional, downloads all if not specified)"
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List available models"
    )
    
    args = parser.parse_args()
    
    if args.list:
        list_models()
        return
    
    if args.model_id:
        success = download_model(args.model_id)
    else:
        success = download_all_models()
    
    if success:
        print("\n" + "=" * 50)
        print("Download complete!")
        print("Start the server with: python -m app.main")
        print("=" * 50)
    else:
        print("\nSome downloads failed. Check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()

