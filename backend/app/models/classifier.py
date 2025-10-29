import torch
import torch.nn as nn
from transformers import ViTForImageClassification, ViTFeatureExtractor
from PIL import Image
import numpy as np
from typing import Dict, List, Tuple

class XRayClassifier:
    def __init__(self, model_name: str = "google/vit-base-patch16-224", device: str = "cpu"):
        self.device = device
        self.model_name = model_name
        
        # Load model and feature extractor
        self.feature_extractor = ViTFeatureExtractor.from_pretrained(model_name)
        self.model = ViTForImageClassification.from_pretrained(model_name)
        self.model.to(device)
        self.model.eval()
        
        # Define medical conditions (simulated - replace with actual trained model)
        self.conditions = [
            "Normal",
            "Pneumonia",
            "COVID-19",
            "Tuberculosis",
            "Lung Opacity",
            "Pleural Effusion",
            "Atelectasis",
            "Cardiomegaly"
        ]
        
    def predict(self, image: Image.Image) -> Dict:
        """Predict medical condition from X-ray image."""
        # Preprocess
        inputs = self.feature_extractor(images=image, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Forward pass
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
            
        # Apply softmax
        probabilities = torch.nn.functional.softmax(logits, dim=-1)
        probabilities = probabilities.cpu().numpy()[0]
        
        # Get top predictions
        top_k = min(5, len(self.conditions))
        top_indices = np.argsort(probabilities)[-top_k:][::-1]
        
        predictions = []
        for idx in top_indices:
            if idx < len(self.conditions):
                predictions.append({
                    "condition": self.conditions[idx],
                    "probability": float(probabilities[idx]),
                    "confidence": float(probabilities[idx] * 100)
                })
        
        return {
            "predictions": predictions,
            "primary_diagnosis": predictions[0]["condition"] if predictions else "Unknown",
            "confidence": predictions[0]["confidence"] if predictions else 0.0
        }
    
    def get_features(self, image: Image.Image) -> torch.Tensor:
        """Extract features for explainability."""
        inputs = self.feature_extractor(images=image, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model.vit(**inputs, output_hidden_states=True)
            features = outputs.last_hidden_state
            
        return features