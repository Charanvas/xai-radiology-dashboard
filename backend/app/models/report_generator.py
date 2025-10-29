from typing import Dict, List

class ReportGenerator:
    def __init__(self):
        self.severity_levels = {
            "Normal": "benign",
            "Pneumonia": "moderate",
            "COVID-19": "severe",
            "Tuberculosis": "severe",
            "Lung Opacity": "moderate",
            "Pleural Effusion": "moderate",
            "Atelectasis": "mild",
            "Cardiomegaly": "moderate"
        }
    
    def generate_report(self, predictions: Dict) -> Dict:
        """Generate detailed medical report."""
        primary = predictions["primary_diagnosis"]
        confidence = predictions["confidence"]
        all_predictions = predictions["predictions"]
        
        # Generate findings
        findings = self._generate_findings(all_predictions)
        
        # Generate visual description
        visual_desc = self._generate_visual_description(primary, confidence)
        
        # Generate impression
        impression = self._generate_impression(primary, confidence)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(primary, confidence, all_predictions)
        
        # Assess confidence
        conf_assessment = self._assess_confidence(confidence)
        
        return {
            "summary": f"Analysis of chest X-ray reveals findings consistent with {primary}.",
            "visual_description": visual_desc,
            "findings": findings,
            "impression": impression,
            "recommendations": recommendations,
            "confidence_assessment": conf_assessment
        }
    
    def _generate_findings(self, predictions: List[Dict]) -> List[str]:
        """Generate findings section."""
        findings = []
        
        for pred in predictions[:5]:
            condition = pred["condition"]
            confidence = pred["confidence"]
            
            if confidence > 50:
                findings.append(
                    f"High probability of {condition} detected (confidence: {confidence:.1f}%)"
                )
            elif confidence > 20:
                findings.append(
                    f"Moderate indicators of {condition} present (confidence: {confidence:.1f}%)"
                )
            elif confidence > 10:
                findings.append(
                    f"Low probability of {condition} (confidence: {confidence:.1f}%)"
                )
        
        return findings
    
    def _generate_visual_description(self, diagnosis: str, confidence: float) -> str:
        """Generate visual description based on diagnosis."""
        descriptions = {
            "Normal": "The chest X-ray shows clear lung fields with no obvious abnormalities. Cardiomediastinal silhouette appears within normal limits.",
            "Pneumonia": "The X-ray demonstrates areas of increased opacity in the lung fields, consistent with consolidation or infiltration.",
            "COVID-19": "Bilateral ground-glass opacities are visible, a pattern commonly associated with viral pneumonia.",
            "Tuberculosis": "Upper lobe predominant infiltrates and possible cavitation are noted, raising concern for tuberculosis.",
            "Lung Opacity": "Areas of increased density are present in the lung parenchyma, requiring further clinical correlation.",
            "Pleural Effusion": "Blunting of the costophrenic angles suggests fluid accumulation in the pleural space.",
            "Atelectasis": "Volume loss and increased opacity in a specific region suggest collapse of lung tissue.",
            "Cardiomegaly": "The cardiothoracic ratio appears increased, suggesting cardiac enlargement."
        }
        
        return descriptions.get(diagnosis, "Chest X-ray findings require clinical correlation.")
    
    def _generate_impression(self, diagnosis: str, confidence: float) -> str:
        """Generate impression section."""
        if confidence > 80:
            certainty = "High confidence"
        elif confidence > 60:
            certainty = "Moderate confidence"
        elif confidence > 40:
            certainty = "Low-moderate confidence"
        else:
            certainty = "Low confidence"
        
        severity = self.severity_levels.get(diagnosis, "unknown")
        
        impression = f"{certainty} diagnosis: {diagnosis}."
        
        if severity in ["severe", "moderate"]:
            impression += " Clinical correlation and follow-up strongly recommended."
        else:
            impression += " Clinical correlation recommended."
        
        return impression
    
    def _generate_recommendations(self, diagnosis: str, confidence: float, 
                                  all_predictions: List[Dict]) -> List[str]:
        """Generate recommendations."""
        recommendations = [
            "Clinical correlation with patient history and symptoms is essential",
            "Compare with prior imaging studies if available"
        ]
        
        # Add specific recommendations based on diagnosis
        if diagnosis != "Normal":
            severity = self.severity_levels.get(diagnosis, "unknown")
            
            if severity == "severe":
                recommendations.append("Immediate clinical evaluation is recommended")
                recommendations.append("Consider specialist consultation")
            elif severity == "moderate":
                recommendations.append("Follow-up imaging may be warranted based on clinical presentation")
                recommendations.append("Consider additional diagnostic tests as clinically indicated")
            
            # Check for differential diagnoses
            high_prob_conditions = [p for p in all_predictions[1:3] if p["confidence"] > 20]
            if high_prob_conditions:
                conditions_str = ", ".join([p["condition"] for p in high_prob_conditions])
                recommendations.append(f"Consider differential diagnoses including: {conditions_str}")
        
        if confidence < 70:
            recommendations.append("Expert radiologist review recommended due to model uncertainty")
        
        return recommendations
    
    def _assess_confidence(self, confidence: float) -> Dict:
        """Assess model confidence."""
        if confidence > 85:
            level = "Very High"
            reliability = "Model shows very strong confidence in diagnosis. However, clinical validation is still essential."
        elif confidence > 70:
            level = "High"
            reliability = "Model shows strong confidence in diagnosis. Clinical correlation recommended."
        elif confidence > 55:
            level = "Moderate"
            reliability = "Model shows moderate confidence. Expert review and additional testing recommended."
        elif confidence > 40:
            level = "Low-Moderate"
            reliability = "Model shows limited confidence. Expert review strongly recommended."
        else:
            level = "Low"
            reliability = "Model shows low confidence. Expert radiologist review is essential before any clinical decision."
        
        return {
            "level": level,
            "score": confidence,
            "reliability": reliability
        }