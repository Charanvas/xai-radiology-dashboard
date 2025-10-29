import os
from pathlib import Path

class Config:
    # Base paths
    BASE_DIR = Path(__file__).resolve().parent.parent
    UPLOAD_DIR = BASE_DIR / "uploads"
    MODELS_DIR = BASE_DIR / "models"
    
    # Create directories
    UPLOAD_DIR.mkdir(exist_ok=True)
    MODELS_DIR.mkdir(exist_ok=True)
    
    # Model configurations
    CLASSIFIER_MODEL = "google/vit-base-patch16-224"
    VLM_MODEL = "Salesforce/blip-image-captioning-base"
    
    # Image processing
    IMAGE_SIZE = (224, 224)
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    # CORS
    CORS_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]
    
    # Device
    DEVICE = "cuda" if os.getenv("USE_CUDA", "false").lower() == "true" else "cpu"