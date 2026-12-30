"""
Visualization utilities for DeepFake Detection
Includes Grad-CAM heatmap generation to show manipulated regions
"""

import torch
import torch.nn.functional as F
import numpy as np
import cv2
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from io import BytesIO


class GradCAM:
    """
    Gradient-weighted Class Activation Mapping (Grad-CAM)
    Shows which parts of the image the model focuses on for its decision
    """
    
    def __init__(self, model, target_layer):
        """
        Initialize Grad-CAM
        
        Args:
            model: The neural network model
            target_layer: The layer to compute gradients from (usually last conv layer)
        """
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # Register hooks
        self.target_layer.register_forward_hook(self.save_activation)
        self.target_layer.register_full_backward_hook(self.save_gradient)
    
    def save_activation(self, module, input, output):
        """Save forward pass activations"""
        self.activations = output.detach()
    
    def save_gradient(self, module, grad_input, grad_output):
        """Save backward pass gradients"""
        self.gradients = grad_output[0].detach()
    
    def generate_heatmap(self, input_tensor, class_idx=None):
        """
        Generate Grad-CAM heatmap
        
        Args:
            input_tensor: Input image tensor (1, C, H, W)
            class_idx: Target class index (None for predicted class)
        
        Returns:
            Heatmap array (H, W) in range [0, 1]
        """
        self.model.eval()
        
        # Forward pass
        output = self.model(input_tensor)
        
        # Get predicted class if not specified
        if class_idx is None:
            class_idx = output.argmax(dim=1).item()
        
        # Backward pass
        self.model.zero_grad()
        class_score = output[0, class_idx]
        class_score.backward()
        
        # Generate heatmap
        gradients = self.gradients[0]  # (C, H, W)
        activations = self.activations[0]  # (C, H, W)
        
        # Global average pooling on gradients
        weights = gradients.mean(dim=(1, 2))  # (C,)
        
        # Weighted combination of activation maps
        cam = torch.zeros(activations.shape[1:], dtype=torch.float32)
        for i, w in enumerate(weights):
            cam += w * activations[i]
        
        # Apply ReLU and normalize
        cam = F.relu(cam)
        cam = cam.cpu().numpy()
        
        if cam.max() > 0:
            cam = (cam - cam.min()) / (cam.max() - cam.min())
        
        return cam


def generate_gradcam_visualization(model, image, image_tensor, prediction_class):
    """
    Generate Grad-CAM visualization showing manipulated regions
    
    Args:
        model: Trained model
        image: Original PIL Image
        image_tensor: Preprocessed image tensor
        prediction_class: Predicted class (0=Real, 1=Fake)
    
    Returns:
        PIL Image with heatmap overlay
    """
    try:
        # Find the last convolutional layer
        # For EfficientNet-B0, it's in base_model.features
        target_layer = None
        if hasattr(model, 'base_model') and hasattr(model.base_model, 'features'):
            # EfficientNet structure
            target_layer = model.base_model.features[-1]
        elif hasattr(model, 'features'):
            target_layer = model.features[-1]
        
        if target_layer is None:
            # Fallback: return original image
            return image
        
        # Create Grad-CAM instance
        grad_cam = GradCAM(model, target_layer)
        
        # Generate heatmap for the predicted class
        heatmap = grad_cam.generate_heatmap(image_tensor.unsqueeze(0), class_idx=prediction_class)
        
        # Resize heatmap to match image size
        heatmap_resized = cv2.resize(heatmap, (image.width, image.height))
        
        # Convert image to numpy array
        img_array = np.array(image.convert('RGB'))
        
        # Apply colormap to heatmap
        heatmap_colored = cm.jet(heatmap_resized)[:, :, :3]  # Remove alpha channel
        heatmap_colored = (heatmap_colored * 255).astype(np.uint8)
        
        # Overlay heatmap on image
        overlay = cv2.addWeighted(img_array, 0.6, heatmap_colored, 0.4, 0)
        
        # Convert back to PIL Image
        result_image = Image.fromarray(overlay)
        
        return result_image
        
    except Exception as e:
        print(f"Error generating Grad-CAM: {e}")
        return image


def create_side_by_side_comparison(original_image, heatmap_image):
    """
    Create side-by-side comparison of original and heatmap
    
    Args:
        original_image: Original PIL Image
        heatmap_image: Grad-CAM overlay PIL Image
    
    Returns:
        Combined PIL Image
    """
    # Ensure same size
    width = max(original_image.width, heatmap_image.width)
    height = max(original_image.height, heatmap_image.height)
    
    original_resized = original_image.resize((width, height))
    heatmap_resized = heatmap_image.resize((width, height))
    
    # Create new image with double width
    combined = Image.new('RGB', (width * 2, height))
    
    # Paste images side by side
    combined.paste(original_resized, (0, 0))
    combined.paste(heatmap_resized, (width, 0))
    
    return combined


def generate_attention_map(model, image, image_tensor):
    """
    Generate simple attention map showing model focus areas
    
    Args:
        model: Trained model
        image: Original PIL Image
        image_tensor: Preprocessed image tensor
    
    Returns:
        PIL Image with attention overlay
    """
    try:
        model.eval()
        
        # Get model features
        with torch.no_grad():
            if hasattr(model, 'get_features'):
                features = model.get_features(image_tensor.unsqueeze(0))
            elif hasattr(model, 'base_model') and hasattr(model.base_model, 'features'):
                features = model.base_model.features(image_tensor.unsqueeze(0))
            else:
                return image
        
        # Average across channels
        attention = features.mean(dim=1).squeeze().cpu().numpy()
        
        # Normalize
        if attention.max() > attention.min():
            attention = (attention - attention.min()) / (attention.max() - attention.min())
        
        # Resize to image size
        attention_resized = cv2.resize(attention, (image.width, image.height))
        
        # Apply colormap
        attention_colored = cm.hot(attention_resized)[:, :, :3]
        attention_colored = (attention_colored * 255).astype(np.uint8)
        
        # Convert image to array
        img_array = np.array(image.convert('RGB'))
        
        # Overlay
        overlay = cv2.addWeighted(img_array, 0.7, attention_colored, 0.3, 0)
        
        return Image.fromarray(overlay)
        
    except Exception as e:
        print(f"Error generating attention map: {e}")
        return image


def save_visualization_to_bytes(image):
    """
    Save PIL Image to bytes buffer
    
    Args:
        image: PIL Image
    
    Returns:
        BytesIO buffer
    """
    buffer = BytesIO()
    image.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer


def create_detection_proof_image(original_image, model, image_tensor, prediction, confidence):
    """
    Create comprehensive visualization showing detection proof
    
    Args:
        original_image: Original PIL Image
        model: Trained model
        image_tensor: Preprocessed tensor
        prediction: 0 (Real) or 1 (Fake)
        confidence: Confidence score
    
    Returns:
        PIL Image with annotations
    """
    try:
        # Generate Grad-CAM
        heatmap_image = generate_gradcam_visualization(model, original_image, image_tensor, prediction)
        
        # Create figure with subplots
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        
        # Original image
        axes[0].imshow(original_image)
        axes[0].set_title('Original Image', fontsize=14, fontweight='bold')
        axes[0].axis('off')
        
        # Heatmap
        axes[1].imshow(heatmap_image)
        label = "FAKE" if prediction == 1 else "REAL"
        color = 'red' if prediction == 1 else 'green'
        axes[1].set_title(f'Detection Map: {label} ({confidence:.1f}%)', 
                         fontsize=14, fontweight='bold', color=color)
        axes[1].axis('off')
        
        # Add explanation
        if prediction == 1:
            explanation = "Red/yellow areas show regions the AI identified as potentially manipulated"
        else:
            explanation = "Heatmap shows areas the AI focused on to determine authenticity"
        
        fig.text(0.5, 0.02, explanation, ha='center', fontsize=10, style='italic')
        
        plt.tight_layout()
        
        # Save to buffer
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        plt.close()
        buffer.seek(0)
        
        # Convert to PIL Image
        result_image = Image.open(buffer)
        
        return result_image
        
    except Exception as e:
        print(f"Error creating detection proof: {e}")
        # Return simple side-by-side if Grad-CAM fails
        return create_side_by_side_comparison(original_image, original_image)
