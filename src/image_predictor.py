"""
Image prediction module for DeepFake Detection
"""

import torch
import torch.nn as nn
import numpy as np
from pathlib import Path
from PIL import Image
import logging
from typing import Dict, Tuple, Union

from .model import create_model
from .preprocessing import get_inference_transforms, preprocess_image_from_path, preprocess_image_from_array
from .utils import load_checkpoint

logger = logging.getLogger(__name__)


class ImagePredictor:
    """
    Predictor class for DeepFake detection on images.
    """
    
    def __init__(
        self,
        checkpoint_path: Union[str, Path],
        class_names: list = None,
        device: torch.device = None
    ):
        """
        Initialize the ImagePredictor.
        
        Args:
            checkpoint_path: Path to model checkpoint
            class_names: List of class names (default: ['fake', 'real'])
            device: Device to run inference on
        """
        self.checkpoint_path = Path(checkpoint_path)
        
        if not self.checkpoint_path.exists():
            raise FileNotFoundError(f"Checkpoint not found: {self.checkpoint_path}")
        
        # Set default class names if not provided
        if class_names is None:
            class_names = ['fake', 'real']  # Default alphabetical order
        self.class_names = class_names
        self.num_classes = len(class_names)
        
        # Set device
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = device
        
        # Load model
        self.model = self._load_model()
        self.model.eval()
        
        # Get transforms
        self.transform = get_inference_transforms()
        
        logger.info(f"ImagePredictor initialized on {self.device}")
        logger.info(f"Classes: {self.class_names}")
    
    def _load_model(self) -> nn.Module:
        """Load the model from checkpoint."""
        model = create_model(
            num_classes=self.num_classes,
            pretrained=False,
            device=self.device
        )
        
        load_checkpoint(self.checkpoint_path, model)
        
        return model
    
    def predict(
        self,
        image_input: Union[str, Path, np.ndarray, Image.Image]
    ) -> Dict[str, Union[str, float, Dict[str, float]]]:
        """
        Predict whether an image is real or fake.
        
        Args:
            image_input: Can be:
                - Path to image file (str or Path)
                - NumPy array (H, W, C) in RGB format
                - PIL Image
        
        Returns:
            Dictionary containing:
                - 'prediction': Predicted class name
                - 'confidence': Confidence score (0-100%)
                - 'probabilities': Dictionary of class probabilities
                - 'is_fake': Boolean indicating if image is fake
        """
        # Preprocess image
        if isinstance(image_input, (str, Path)):
            image_tensor = preprocess_image_from_path(Path(image_input), self.transform)
        elif isinstance(image_input, np.ndarray):
            image_tensor = preprocess_image_from_array(image_input, self.transform)
        elif isinstance(image_input, Image.Image):
            image_array = np.array(image_input.convert('RGB'))
            image_tensor = preprocess_image_from_array(image_array, self.transform)
        else:
            raise TypeError(f"Unsupported image input type: {type(image_input)}")
        
        # Add batch dimension
        image_tensor = image_tensor.unsqueeze(0).to(self.device)
        
        # Predict
        with torch.no_grad():
            outputs = self.model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)
        
        # Convert to numpy
        predicted_idx = predicted.item()
        confidence_score = confidence.item() * 100
        probs = probabilities.squeeze().cpu().numpy()
        
        # Create probability dictionary
        prob_dict = {
            class_name: float(prob * 100)
            for class_name, prob in zip(self.class_names, probs)
        }
        
        # Determine prediction
        predicted_class = self.class_names[predicted_idx]
        is_fake = predicted_class.lower() == 'fake'
        
        result = {
            'prediction': predicted_class,
            'confidence': float(confidence_score),
            'probabilities': prob_dict,
            'is_fake': is_fake
        }
        
        return result
    
    def predict_batch(
        self,
        image_inputs: list
    ) -> list:
        """
        Predict on a batch of images.
        
        Args:
            image_inputs: List of image inputs (paths, arrays, or PIL Images)
        
        Returns:
            List of prediction dictionaries
        """
        results = []
        for image_input in image_inputs:
            result = self.predict(image_input)
            results.append(result)
        return results
    
    def get_model(self) -> nn.Module:
        """Get the underlying model."""
        return self.model


def predict_image(
    image_path: Union[str, Path],
    checkpoint_path: Union[str, Path],
    class_names: list = None,
    device: torch.device = None
) -> Dict:
    """
    Convenience function to predict a single image.
    
    Args:
        image_path: Path to image file
        checkpoint_path: Path to model checkpoint
        class_names: List of class names
        device: Device to run inference on
    
    Returns:
        Prediction dictionary
    """
    predictor = ImagePredictor(checkpoint_path, class_names, device)
    return predictor.predict(image_path)


if __name__ == "__main__":
    # Test the predictor
    print("ImagePredictor module loaded successfully!")
    print("To test prediction, provide a checkpoint path and image path.")
