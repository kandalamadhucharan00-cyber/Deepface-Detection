"""
Model utility functions for loading and prediction
"""

import torch
import torch.nn.functional as F
from pathlib import Path
from PIL import Image
import numpy as np
from typing import Dict, Any

from src.model import create_model
from src.preprocessing import preprocess_image


def load_model(model_path: str, device: torch.device = None) -> torch.nn.Module:
    """
    Load the trained DeepFake detection model.
    
    Args:
        model_path: Path to the model checkpoint
        device: Device to load model on (default: CPU)
    
    Returns:
        Loaded model in evaluation mode
    
    Raises:
        FileNotFoundError: If model checkpoint doesn't exist
        Exception: If model loading fails
    """
    if device is None:
        device = torch.device('cpu')
    
    # Check if model exists
    if not Path(model_path).exists():
        raise FileNotFoundError(f"Model checkpoint not found at {model_path}")
    
    # Create model architecture
    model = create_model(num_classes=2, pretrained=False, device=device)
    
    # Load checkpoint
    checkpoint = torch.load(model_path, map_location=device, weights_only=False)
    
    # Load state dict (handle different checkpoint formats)
    if 'model_state_dict' in checkpoint:
        model.load_state_dict(checkpoint['model_state_dict'])
    elif 'state_dict' in checkpoint:
        model.load_state_dict(checkpoint['state_dict'])
    else:
        model.load_state_dict(checkpoint)
    
    # Set to evaluation mode
    model.eval()
    
    return model


def predict_image(model: torch.nn.Module, image: Image.Image, device: torch.device = None) -> Dict[str, Any]:
    """
    Predict if an image is real or deepfake.
    
    Args:
        model: Trained DeepFake detection model
        image: PIL Image to analyze
        device: Device to run inference on
    
    Returns:
        Dictionary containing:
            - prediction: 0 (real) or 1 (fake)
            - confidence: Confidence score (0-100)
            - probabilities: [real_prob, fake_prob] in percentage
    """
    if device is None:
        device = torch.device('cpu')
    
    # Preprocess image
    image_tensor = preprocess_image(image)
    image_tensor = image_tensor.unsqueeze(0).to(device)  # Add batch dimension
    
    # Inference
    with torch.no_grad():
        outputs = model(image_tensor)
        probabilities = F.softmax(outputs, dim=1)
        confidence, prediction = torch.max(probabilities, 1)
    
    # Convert to percentages
    probs_np = probabilities.cpu().numpy()[0] * 100
    confidence_pct = confidence.item() * 100
    prediction_class = prediction.item()
    
    return {
        'prediction': prediction_class,
        'confidence': confidence_pct,
        'probabilities': probs_np.tolist()
    }


def predict_batch(model: torch.nn.Module, images: list, device: torch.device = None) -> list:
    """
    Predict multiple images in batch.
    
    Args:
        model: Trained DeepFake detection model
        images: List of PIL Images
        device: Device to run inference on
    
    Returns:
        List of prediction dictionaries
    """
    if device is None:
        device = torch.device('cpu')
    
    results = []
    
    # Process images in batches
    batch_size = 32
    for i in range(0, len(images), batch_size):
        batch_images = images[i:i + batch_size]
        
        # Preprocess batch
        batch_tensors = []
        for img in batch_images:
            tensor = preprocess_image(img)
            batch_tensors.append(tensor)
        
        batch_tensor = torch.stack(batch_tensors).to(device)
        
        # Inference
        with torch.no_grad():
            outputs = model(batch_tensor)
            probabilities = F.softmax(outputs, dim=1)
            confidences, predictions = torch.max(probabilities, 1)
        
        # Convert results
        probs_np = probabilities.cpu().numpy() * 100
        confidences_np = confidences.cpu().numpy() * 100
        predictions_np = predictions.cpu().numpy()
        
        for j in range(len(batch_images)):
            results.append({
                'prediction': int(predictions_np[j]),
                'confidence': float(confidences_np[j]),
                'probabilities': probs_np[j].tolist()
            })
    
    return results
