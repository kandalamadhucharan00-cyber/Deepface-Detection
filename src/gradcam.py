"""
Grad-CAM (Gradient-weighted Class Activation Mapping) for model explainability
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import cv2
from typing import Optional, Tuple
import logging

from .model import DeepFakeDetector
from .utils import overlay_heatmap

logger = logging.getLogger(__name__)


class GradCAM:
    """
    Grad-CAM implementation for visualizing model attention.
    """
    
    def __init__(self, model: DeepFakeDetector, target_layer: Optional[nn.Module] = None):
        """
        Initialize Grad-CAM.
        
        Args:
            model: The DeepFake detection model
            target_layer: Target layer for Grad-CAM (if None, uses last conv layer)
        """
        self.model = model
        self.model.eval()
        
        # Find target layer if not specified
        if target_layer is None:
            target_layer = self._find_target_layer()
        
        self.target_layer = target_layer
        
        # Storage for activations and gradients
        self.activations = None
        self.gradients = None
        
        # Register hooks
        self._register_hooks()
        
        logger.info(f"GradCAM initialized with target layer: {target_layer.__class__.__name__}")
    
    def _find_target_layer(self) -> nn.Module:
        """
        Find the last convolutional layer in the model.
        For EfficientNet, this is typically in the features module.
        """
        # For EfficientNet-B0, the last conv layer is in features
        features = self.model.base_model.features
        
        # Find the last block with Conv2d
        target = None
        for module in features.modules():
            if isinstance(module, nn.Conv2d):
                target = module
        
        if target is None:
            raise ValueError("Could not find a convolutional layer in the model")
        
        return target
    
    def _register_hooks(self):
        """Register forward and backward hooks."""
        
        def forward_hook(module, input, output):
            self.activations = output.detach()
        
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0].detach()
        
        self.target_layer.register_forward_hook(forward_hook)
        self.target_layer.register_full_backward_hook(backward_hook)
    
    def generate_cam(
        self,
        input_tensor: torch.Tensor,
        target_class: Optional[int] = None
    ) -> np.ndarray:
        """
        Generate Grad-CAM heatmap.
        
        Args:
            input_tensor: Input image tensor (1, C, H, W) on correct device
            target_class: Target class index (if None, uses predicted class)
        
        Returns:
            Grad-CAM heatmap as numpy array (H, W) normalized to [0, 1]
        """
        # Ensure input requires gradient
        input_tensor.requires_grad = True
        
        # Forward pass
        output = self.model(input_tensor)
        
        # Get target class
        if target_class is None:
            target_class = output.argmax(dim=1).item()
        
        # Zero gradients
        self.model.zero_grad()
        
        # Backward pass for target class
        class_output = output[0, target_class]
        class_output.backward()
        
        # Get activations and gradients
        activations = self.activations
        gradients = self.gradients
        
        # Calculate weights by global average pooling of gradients
        weights = torch.mean(gradients, dim=(2, 3), keepdim=True)
        
        # Weighted combination of activation maps
        cam = torch.sum(weights * activations, dim=1, keepdim=True)
        
        # Apply ReLU to focus on positive influences
        cam = F.relu(cam)
        
        # Resize to input image size
        cam = F.interpolate(
            cam,
            size=(input_tensor.shape[2], input_tensor.shape[3]),
            mode='bilinear',
            align_corners=False
        )
        
        # Convert to numpy
        cam = cam.squeeze().cpu().numpy()
        
        # Normalize to [0, 1]
        if cam.max() > 0:
            cam = cam / cam.max()
        
        return cam
    
    def generate_cam_for_image(
        self,
        image_tensor: torch.Tensor,
        original_image: np.ndarray,
        target_class: Optional[int] = None,
        alpha: float = 0.4,
        colormap: int = cv2.COLORMAP_JET
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate Grad-CAM visualization overlaid on original image.
        
        Args:
            image_tensor: Preprocessed image tensor (1, C, H, W)
            original_image: Original image as numpy array (H, W, C) in RGB
            target_class: Target class for Grad-CAM
            alpha: Transparency for overlay
            colormap: OpenCV colormap
        
        Returns:
            Tuple of (heatmap, overlaid_image)
        """
        # Move tensor to model's device
        device = next(self.model.parameters()).device
        image_tensor = image_tensor.to(device)
        
        # Generate CAM
        cam = self.generate_cam(image_tensor, target_class)
        
        # Resize CAM to match original image size
        if cam.shape != original_image.shape[:2]:
            cam_resized = cv2.resize(cam, (original_image.shape[1], original_image.shape[0]))
        else:
            cam_resized = cam
        
        # Create colored heatmap
        heatmap = (cam_resized * 255).astype(np.uint8)
        heatmap = cv2.applyColorMap(heatmap, colormap)
        heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
        
        # Ensure original image is uint8
        if original_image.dtype != np.uint8:
            if original_image.max() <= 1:
                original_image = (original_image * 255).astype(np.uint8)
            else:
                original_image = original_image.astype(np.uint8)
        
        # Overlay
        overlaid = overlay_heatmap(original_image, cam_resized, alpha, colormap)
        
        return heatmap, overlaid
    
    def __call__(
        self,
        input_tensor: torch.Tensor,
        target_class: Optional[int] = None
    ) -> np.ndarray:
        """
        Make the class callable for convenience.
        
        Args:
            input_tensor: Input image tensor
            target_class: Target class index
        
        Returns:
            Grad-CAM heatmap
        """
        return self.generate_cam(input_tensor, target_class)


def create_gradcam_visualization(
    model: DeepFakeDetector,
    image_tensor: torch.Tensor,
    original_image: np.ndarray,
    target_class: Optional[int] = None,
    alpha: float = 0.4
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Convenience function to create Grad-CAM visualization.
    
    Args:
        model: DeepFake detection model
        image_tensor: Preprocessed image tensor (1, C, H, W)
        original_image: Original image (H, W, C) in RGB
        target_class: Target class for visualization
        alpha: Overlay transparency
    
    Returns:
        Tuple of (heatmap, overlaid_image)
    """
    gradcam = GradCAM(model)
    return gradcam.generate_cam_for_image(
        image_tensor,
        original_image,
        target_class,
        alpha
    )


if __name__ == "__main__":
    # Test Grad-CAM
    print("Testing Grad-CAM...")
    
    from .model import create_model
    
    # Create a dummy model
    model = create_model(num_classes=2, pretrained=False)
    model.eval()
    
    # Create Grad-CAM
    gradcam = GradCAM(model)
    print(f"GradCAM created for model")
    
    # Test with dummy input
    dummy_input = torch.randn(1, 3, 224, 224)
    cam = gradcam(dummy_input)
    
    print(f"Generated CAM shape: {cam.shape}")
    print(f"CAM value range: [{cam.min():.3f}, {cam.max():.3f}]")
    
    print("Grad-CAM working correctly!")
