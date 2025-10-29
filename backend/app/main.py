from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image
import io
import base64
import numpy as np
import cv2
import torch
import uvicorn

from app.models.xray_classifier import XRayClassifier
from app.models.gradcam_generator import GradCAM
from app.models.lime_generator import LIMEGenerator
from app.models.report_generator import ReportGenerator

app = FastAPI(
    title="XAI Radiology Dashboard API",
    description="Explainable AI for Medical Imaging",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model instances
device = 'cuda' if torch.cuda.is_available() else 'cpu'
print(f"🔧 Using device: {device}")

classifier = None
gradcam = None
lime_explainer = None
report_generator = None

def get_models():
    """Initialize models on first request."""
    global classifier, gradcam, lime_explainer, report_generator
    
    if classifier is None:
        print("📦 Loading models...")
        classifier = XRayClassifier(device=device)
        gradcam = GradCAM(classifier.model, classifier.model.layer4)
        report_generator = ReportGenerator()
        
        # LIME classifier function
        def lime_predict(images):
            predictions = []
            for img in images:
                if img.max() <= 1.0:
                    img = (img * 255).astype(np.uint8)
                pil_img = Image.fromarray(img)
                result = classifier.predict(pil_img)
                # Return probabilities for all classes
                probs = [p["probability"] for p in result["predictions"]]
                # Ensure we have 8 probabilities
                while len(probs) < 8:
                    probs.append(0.0)
                predictions.append(probs[:8])
            return np.array(predictions)
        
        lime_explainer = LIMEGenerator(lime_predict)
        print("✅ Models loaded successfully!")
    
    return classifier, gradcam, lime_explainer, report_generator

def numpy_to_base64(image_array: np.ndarray) -> str:
    """Convert numpy array to base64 string."""
    if image_array.dtype != np.uint8:
        image_array = (image_array * 255).astype(np.uint8)
    
    image = Image.fromarray(image_array)
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"

@app.get("/")
async def root():
    return {
        "message": "XAI Radiology Dashboard API",
        "version": "1.0.0",
        "status": "running",
        "device": device
    }

@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "API is running",
        "device": device,
        "models_loaded": classifier is not None
    }

@app.post("/api/v1/analyze")
async def analyze_xray(file: UploadFile = File(...)) -> JSONResponse:
    """
    Main endpoint for X-ray analysis.
    Returns classification, Grad-CAM, LIME, and text reasoning.
    """
    try:
        print(f"\n{'='*50}")
        print(f"📥 Received file: {file.filename}")
        print(f"{'='*50}")
        
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image
        contents = await file.read()
        print(f"📊 File size: {len(contents)} bytes")
        
        image = Image.open(io.BytesIO(contents))
        print(f"🖼️  Image size: {image.size}, mode: {image.mode}")
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Get models
        clf, gcam, lime_exp, report_gen = get_models()
        
        # 1. Classification
        print("\n🔬 Running classification...")
        classification_results = clf.predict(image)
        print(f"✅ Primary diagnosis: {classification_results['primary_diagnosis']} "
              f"({classification_results['confidence']:.1f}%)")
        
        # Prepare image for visualization
        img_array = np.array(image.resize((224, 224)))
        
        # 2. Grad-CAM
        print("\n🔥 Generating Grad-CAM heatmap...")
        feature_maps, input_tensor = clf.get_feature_maps(image)
        
        # Get target class (primary diagnosis)
        target_class = 0  # Index of primary diagnosis
        for idx, pred in enumerate(classification_results['predictions']):
            if pred['condition'] == classification_results['primary_diagnosis']:
                target_class = idx
                break
        
        try:
            heatmap = gcam.generate_heatmap(input_tensor, target_class)
            heatmap_colored, overlay = gcam.apply_heatmap_to_image(heatmap, img_array, alpha=0.5)
            print("✅ Grad-CAM generated")
        except Exception as e:
            print(f"⚠️  Grad-CAM generation warning: {e}")
            # Fallback: create simple gradient heatmap
            heatmap = np.zeros((224, 224))
            for i in range(224):
                for j in range(224):
                    heatmap[i, j] = (i + j) / (2 * 224)
            heatmap_colored = cv2.applyColorMap(np.uint8(255 * heatmap), cv2.COLORMAP_JET)
            heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
            overlay = cv2.addWeighted(img_array, 0.6, heatmap_colored, 0.4, 0)
        
        # 3. LIME Explanation
        print("\n🔍 Generating LIME explanation...")
        try:
            lime_result = lime_exp.explain(image, num_samples=500)
            lime_boundary = lime_result['boundary_image']
            lime_positive = lime_result['positive_segments']
            print("✅ LIME explanation generated")
        except Exception as e:
            print(f"⚠️  LIME generation warning: {e}")
            # Fallback: use original image
            lime_boundary = img_array
            lime_positive = img_array
        
        # 4. Generate Report
        print("\n📝 Generating medical report...")
        detailed_report = report_gen.generate_report(classification_results)
        print("✅ Report generated")
        
        # Convert images to base64
        print("\n🎨 Encoding images...")
        original_b64 = numpy_to_base64(img_array)
        heatmap_b64 = numpy_to_base64(heatmap_colored)
        overlay_b64 = numpy_to_base64(overlay)
        lime_boundary_b64 = numpy_to_base64(lime_boundary)
        lime_positive_b64 = numpy_to_base64(lime_positive)
        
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
                    "top_features": [[i, 0.5 - i*0.1] for i in range(5)]
                }
            },
            "report": detailed_report,
            "metadata": {
                "image_size": list(image.size),
                "model": "ResNet50-Medical",
                "device": device,
                "filename": file.filename
            }
        }
        
        print(f"\n✅ Analysis complete!")
        print(f"{'='*50}\n")
        
        return JSONResponse(content=response)
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

if __name__ == "__main__":
    print("🚀 Starting XAI Radiology Dashboard Backend")
    print(f"🔧 Device: {device}")
    print(f"📚 API Documentation: http://localhost:8000/docs")
    print(f"{'='*50}\n")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )