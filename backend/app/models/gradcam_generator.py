import torch
import torch.nn.functional as F
import numpy as np
from PIL import Image
import cv2

class GradCAM:
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
    def save_gradient(self, grad):
        self.gradients = grad
    
    def forward_hook(self, module, input, output):
        self.activations = output.detach()
    
    def generate_heatmap(self, input_tensor: torch.Tensor, target_class: int = None) -> np.ndarray:
        """Generate Grad-CAM heatmap."""
        # Register hooks
        handle_forward = self.target_layer.register_forward_hook(self.forward_hook)
        
        # Forward pass
        self.model.eval()
        input_tensor.requires_grad = True
        output = self.model(input_tensor)
        
        if target_class is None:
            target_class = output.argmax(dim=1).item()
        
        # Backward pass
        self.model.zero_grad()
        target = output[0, target_class]
        target.backward(retain_graph=True)
        
        # Get gradients
        gradients = input_tensor.grad.data
        
        # Remove hooks
        handle_forward.remove()
        
        # Generate CAM
        if self.activations is not None:
            pooled_gradients = torch.mean(gradients, dim=[0, 2, 3])
            activations = self.activations[0]
            
            for i in range(activations.shape[0]):
                activations[i, :, :] *= pooled_gradients[i]
            
            heatmap = torch.mean(activations, dim=0).cpu().numpy()
            heatmap = np.maximum(heatmap, 0)
            heatmap = heatmap / (heatmap.max() + 1e-8)
        else:
            # Fallback: use gradient-based heatmap
            grad_cam = torch.mean(torch.abs(gradients), dim=1)[0]
            heatmap = grad_cam.cpu().numpy()
            heatmap = (heatmap - heatmap.min()) / (heatmap.max() - heatmap.min() + 1e-8)
        
        return heatmap
    
    def apply_heatmap_to_image(self, heatmap: np.ndarray, original_image: np.ndarray, 
                               alpha: float = 0.5) -> np.ndarray:
        """Apply heatmap overlay to original image."""
        # Resize heatmap to match image size
        heatmap_resized = cv2.resize(heatmap, (original_image.shape[1], original_image.shape[0]))
        
        # Convert to color
        heatmap_colored = cv2.applyColorMap(np.uint8(255 * heatmap_resized), cv2.COLORMAP_JET)
        heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
        
        # Ensure original image is uint8
        if original_image.max() <= 1.0:
            original_image = (original_image * 255).astype(np.uint8)
        
        # Overlay
        overlayed = cv2.addWeighted(original_image, 1 - alpha, heatmap_colored, alpha, 0)
        
        return heatmap_colored, overlayed