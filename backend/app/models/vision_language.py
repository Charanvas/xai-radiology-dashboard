import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
from typing import Dict, List

class VisionLanguageModel:
    def __init__(self, model_name: str = "Salesforce/blip-image-captioning-base", device: str = "cpu"):
        self.device = device
        self.processor = BlipProcessor.from_pretrained(model_name)
        self.model = BlipForConditionalGeneration.from_pretrained(model_name)
        self.model.to(device)
        self.model.eval()
        
    def generate_caption(self, image: Image.Image) -> str:
        """Generate natural language caption for X-ray."""
        inputs = self.processor(image, return_tensors="pt").to(self.device)
        
        with torch.no_grad():
            out = self.model.generate(**inputs, max_length=100, num_beams=5)
        
        caption = self.processor.decode(out[0], skip_special_tokens=True)
        return caption
    
    def generate_detailed_report(self, image: Image.Image, predictions: Dict) -> Dict:
        """Generate detailed medical report with reasoning."""
        caption = self.generate_caption(image)
        
        # Extract primary diagnosis
        primary = predictions.get("primary_diagnosis", "Unknown")
        confidence = predictions.get("confidence", 0.0)
        all_predictions = predictions.get("predictions", [])
        
        # Generate structured report
        report = {
            "summary": f"Analysis of chest X-ray reveals findings consistent with {primary}.",
            "visual_description": caption,
            "findings": self._generate_findings(all_predictions),
            "impression": self._generate_impression(primary, confidence),
            "recommendations": self._generate_recommendations(primary, confidence),
            "confidence_assessment": self._assess_confidence(confidence)
        }
        
        return report
    
    def _generate_findings(self, predictions: List[Dict]) -> List[str]:
        """Generate findings section."""
        findings = []
        
        for pred in predictions[:3]:
            condition = pred["condition"]
            prob = pred["probability"]
            
            if prob > 0.5:
                findings.append(f"High probability of {condition} detected (confidence: {prob*100:.1f}%)")
            elif prob > 0.2:
                findings.append(f"Moderate indicators of {condition} present (confidence: {prob*100:.1f}%)")
            else:
                findings.append(f"Low probability of {condition} (confidence: {prob*100:.1f}%)")
        
        return findings
    
    def _generate_impression(self, diagnosis: str, confidence: float) -> str:
        """Generate impression section."""
        if confidence > 80:
            certainty = "High confidence"
        elif confidence > 60:
            certainty = "Moderate confidence"
        else:
            certainty = "Low confidence - requires further review"
        
        return f"{certainty} diagnosis: {diagnosis}. Clinical correlation recommended."
    
    def _generate_recommendations(self, diagnosis: str, confidence: float) -> List[str]:
        """Generate recommendations."""
        recommendations = [
            "Clinical correlation with patient history and symptoms is recommended",
            "Compare with prior imaging if available"
        ]
        
        if confidence < 70:
            recommendations.append("Consider additional imaging studies or specialist consultation")
        
        if diagnosis != "Normal":
            recommendations.append("Follow-up imaging may be warranted based on clinical presentation")
        
        return recommendations
    
    def _assess_confidence(self, confidence: float) -> Dict:
        """Assess model confidence."""
        if confidence > 85:
            level = "Very High"
            reliability = "Model shows strong confidence in diagnosis"
        elif confidence > 70:
            level = "High"
            reliability = "Model shows good confidence in diagnosis"
        elif confidence > 55:
            level = "Moderate"
            reliability = "Model shows moderate confidence - expert review recommended"
        else:
            level = "Low"
            reliability = "Model shows low confidence - expert review strongly recommended"
        
        return {
            "level": level,
            "score": confidence,
            "reliability": reliability
        }