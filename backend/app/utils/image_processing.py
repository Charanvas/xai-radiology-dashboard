import numpy as np
from PIL import Image
import cv2
from typing import Tuple

def preprocess_image(image: Image.Image, target_size: Tuple[int, int] = (224, 224)) -> np.ndarray:
    """Preprocess image for model input."""
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Resize
    image = image.resize(target_size, Image.LANCZOS)
    
    # Convert to numpy array
    img_array = np.array(image)
    
    return img_array

def normalize_image(image: np.ndarray) -> np.ndarray:
    """Normalize image array."""
    # Convert to float32
    image = image.astype(np.float32) / 255.0
    
    # ImageNet normalization
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    
    image = (image - mean) / std
    
    return image

def denormalize_image(image: np.ndarray) -> np.ndarray:
    """Denormalize image for visualization."""
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    
    image = image * std + mean
    image = np.clip(image, 0, 1)
    
    return image

def apply_colormap(heatmap: np.ndarray, colormap=cv2.COLORMAP_JET) -> np.ndarray:
    """Apply colormap to heatmap."""
    heatmap = np.uint8(255 * heatmap)
    heatmap = cv2.applyColorMap(heatmap, colormap)
    heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
    
    return heatmap

def overlay_heatmap(image: np.ndarray, heatmap: np.ndarray, alpha: float = 0.4) -> np.ndarray:
    """Overlay heatmap on original image."""
    # Ensure image is in correct format
    if image.max() <= 1.0:
        image = (image * 255).astype(np.uint8)
    
    # Resize heatmap to match image
    heatmap_resized = cv2.resize(heatmap, (image.shape[1], image.shape[0]))
    
    # Overlay
    overlayed = cv2.addWeighted(image, 1 - alpha, heatmap_resized, alpha, 0)
    
    return overlayed