import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import numpy as np
from typing import Dict, List

class XRayClassifier:
    def __init__(self, device='cpu'):
        self.device = device
        self.model = models.resnet50(pretrained=True)
        
        # Modify the final layer for medical conditions
        num_classes = 8
        self.model.fc = nn.Linear(self.model.fc.in_features, num_classes)
        self.model.to(device)
        self.model.eval()
        
        # Medical conditions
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
        
        # Image preprocessing
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                               std=[0.229, 0.224, 0.225])
        ])
    
    def predict(self, image: Image.Image) -> Dict:
        """Predict medical condition from X-ray image."""
        # Preprocess
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        # Forward pass
        with torch.no_grad():
            outputs = self.model(input_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
            probabilities = probabilities.cpu().numpy()[0]
        
        # Get all predictions
        predictions = []
        for idx, prob in enumerate(probabilities):
            if idx < len(self.conditions):
                predictions.append({
                    "condition": self.conditions[idx],
                    "probability": float(prob),
                    "confidence": float(prob * 100)
                })
        
        # Sort by probability
        predictions.sort(key=lambda x: x['probability'], reverse=True)
        
        return {
            "predictions": predictions[:5],  # Top 5
            "primary_diagnosis": predictions[0]["condition"],
            "confidence": predictions[0]["confidence"]
        }
    
    def get_feature_maps(self, image: Image.Image) -> torch.Tensor:
        """Extract feature maps for Grad-CAM."""
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        # Hook to capture feature maps
        features = []
        def hook(module, input, output):
            features.append(output)
        
        # Register hook on the last convolutional layer
        handle = self.model.layer4.register_forward_hook(hook)
        
        with torch.no_grad():
            _ = self.model(input_tensor)
        
        handle.remove()
        return features[0], input_tensor