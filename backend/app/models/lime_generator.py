import numpy as np
from lime import lime_image
from skimage.segmentation import mark_boundaries
from PIL import Image
from typing import Callable

class LIMEGenerator:
    def __init__(self, classifier_fn: Callable):
        self.classifier_fn = classifier_fn
        self.explainer = lime_image.LimeImageExplainer()
    
    def explain(self, image: Image.Image, num_samples: int = 1000) -> dict:
        """Generate LIME explanation for image."""
        # Convert to numpy array
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        image_array = np.array(image)
        
        # Ensure image is in correct format
        if image_array.max() > 1.0:
            image_array = image_array / 255.0
        
        # Generate explanation
        explanation = self.explainer.explain_instance(
            image_array,
            self.classifier_fn,
            top_labels=3,
            hide_color=0,
            num_samples=num_samples,
            batch_size=10
        )
        
        # Get top label
        top_label = explanation.top_labels[0]
        
        # Get image and mask
        temp, mask = explanation.get_image_and_mask(
            top_label,
            positive_only=True,
            num_features=10,
            hide_rest=False
        )
        
        # Create boundary image
        boundary_image = mark_boundaries(temp, mask, color=(0, 1, 0))
        boundary_image = (boundary_image * 255).astype(np.uint8)
        
        # Get positive segments
        segments_positive, _ = explanation.get_image_and_mask(
            top_label,
            positive_only=True,
            num_features=5,
            hide_rest=True
        )
        
        return {
            "boundary_image": boundary_image,
            "positive_segments": (segments_positive * 255).astype(np.uint8),
            "top_label": int(top_label)
        }