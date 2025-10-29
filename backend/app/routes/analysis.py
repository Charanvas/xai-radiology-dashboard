from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from PIL import Image
import numpy as np
import io
import base64
from typing import Dict
import cv2

from ..models.classifier import XRayClassifier
from ..models.gradcam_generator import GradCAMForViT
from ..models.lime_generator import LIMEExplainer
from ..models.vision_language import VisionLanguageModel
from ..utils.image_processing import (
    preprocess_image,
    apply_colormap,
    overlay_heatmap,
    denormalize_image
)
from ..config import Config

router = APIRouter()

# Initialize models (lazy loading)
classifier = None
gradcam = None
lime_explainer = None
vlm = None

def get_classifier():
    global classifier
    if classifier is None:
        classifier = XRayClassifier(
            model_name=Config.CLASSIFIER_MODEL,
            device=Config.DEVICE
        )
    return classifier

def get_gradcam():
    global gradcam
    if gradcam is None:
        model = get_classifier().model
        gradcam = GradCAMForViT(model, device=Config.DEVICE)
    return gradcam

def get_lime():
    global lime_explainer
    if lime_explainer is None:
        classifier_model = get_classifier()
        
        def predict_fn(images):
            predictions = []
            for img in images:
                pil_img = Image.fromarray(img.astype('uint8'))
                result = classifier_model.predict(pil_img)
                probs = [p["probability"] for p in result["predictions"]]
                # Pad to 8 classes
                while len(probs) < 8:
                    probs.append(0.0)
                predictions.append(probs[:8])
            return np.array(predictions)
        
        lime_explainer = LIMEExplainer(predict_fn)
    return lime_explainer

def get_vlm():
    global vlm
    if vlm is None:
        vlm = VisionLanguageModel(
            model_name=Config.VLM_MODEL,
            device=Config.DEVICE
        )
    return vlm

def numpy_to_base64(image_array: np.ndarray) -> str:
    """Convert numpy array to base64 string."""
    if image_array.dtype != np.uint8:
        image_array = (image_array * 255).astype(np.uint8)
    
    image = Image.fromarray(image_array)
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"

@router.post("/analyze")
async def analyze_xray(file: UploadFile = File(...)) -> JSONResponse:
    """
    Main endpoint for X-ray analysis.
    Returns classification, Grad-CAM, LIME, and text reasoning.
    """
    try:
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image
        contents = await file.read()
        if len(contents) > Config.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large")
        
        image = Image.open(io.BytesIO(contents))
        
        # Preprocess
        processed_image = preprocess_image(image, Config.IMAGE_SIZE)
        
        # Initialize models
        classifier_model = get_classifier()
        gradcam_model = get_gradcam()
        lime_model = get_lime()
        vlm_model = get_vlm()
        
        # 1. Classification
        classification_results = classifier_model.predict(image)
        
        # 2. Grad-CAM Heatmaps
        gradcam_heatmap = gradcam_model.generate_heatmap(image)
        
        # Apply colormap
        colored_heatmap = apply_colormap(gradcam_heatmap)
        
        # Overlay on original
        overlayed = overlay_heatmap(processed_image, colored_heatmap, alpha=0.5)
        
        # 3. LIME Explanation
        lime_explanation = lime_model.explain(image, top_labels=3, num_samples=500)
        
        # 4. Vision-Language Report
        detailed_report = vlm_model.generate_detailed_report(image, classification_results)
        
        # Convert images to base64
        original_b64 = numpy_to_base64(processed_image)
        heatmap_b64 = numpy_to_base64(colored_heatmap)
        overlay_b64 = numpy_to_base64(overlayed)
        lime_boundary_b64 = numpy_to_base64(lime_explanation["boundary_image"])
        lime_positive_b64 = numpy_to_base64(lime_explanation["positive_segments"])
        
        # Prepare response
        response = {
            "success": True,
            "images": {
                "original": original_b64,
                "gradcam_heatmap": heatmap_b64,
                "gradcam_overlay": overlay_b64,
                "lime_boundary": lime_boundary_b64,
                "lime_positive": lime_positive_b64
            },
            "classification": classification_results,
            "explainability": {
                "gradcam": {
                    "description": "Grad-CAM highlights the regions that most influenced the model's decision",
                    "method": "Gradient-weighted Class Activation Mapping"
                },
                "lime": {
                    "description": "LIME shows which image regions contribute positively or negatively to the prediction",
                    "method": "Local Interpretable Model-agnostic Explanations",
                    "top_features": lime_explanation["local_explanation"][:5]
                }
            },
            "report": detailed_report,
            "metadata": {
                "image_size": list(image.size),
                "model": Config.CLASSIFIER_MODEL,
                "device": Config.DEVICE
            }
        }
        
        return JSONResponse(content=response)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "models_loaded": {
            "classifier": classifier is not None,
            "gradcam": gradcam is not None,
            "lime": lime_explainer is not None,
            "vlm": vlm is not None
        }
    }

@router.post("/models/load")
async def load_models():
    """Preload all models."""
    try:
        get_classifier()
        get_gradcam()
        get_lime()
        get_vlm()
        
        return {
            "success": True,
            "message": "All models loaded successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load models: {str(e)}")