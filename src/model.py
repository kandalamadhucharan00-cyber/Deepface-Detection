"""
DeepFake Detection Model Architecture
Using EfficientNet-B0 as the base model
"""

import torch
import torch.nn as nn
from torchvision import models
import logging
from typing import Tuple

logger = logging.getLogger(__name__)


class DeepFakeDetector(nn.Module):
    """
    DeepFake Detection model based on EfficientNet-B0.
    Binary classification: Real (0) or Fake (1)
    """
    
    def __init__(self, num_classes: int = 2, pretrained: bool = True, dropout: float = 0.3):
        """
        Initialize the DeepFake Detector model.
        
        Args:
            num_classes: Number of output classes (default: 2 for Real/Fake)
            pretrained: Whether to use ImageNet pretrained weights
            dropout: Dropout rate for regularization
        """
        super(DeepFakeDetector, self).__init__()
        
        # Load EfficientNet-B0 as the base model
        if pretrained:
            self.base_model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
            logger.info("Loaded EfficientNet-B0 with ImageNet pretrained weights")
        else:
            self.base_model = models.efficientnet_b0(weights=None)
            logger.info("Loaded EfficientNet-B0 without pretrained weights")
        
        # Get the number of features from the last layer
        num_features = self.base_model.classifier[1].in_features
        
        # Replace the classifier
        self.base_model.classifier = nn.Sequential(
            nn.Dropout(p=dropout, inplace=True),
            nn.Linear(num_features, num_classes)
        )
        
        self.num_classes = num_classes
        logger.info(f"Model initialized with {num_classes} output classes")
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through the model.
        
        Args:
            x: Input tensor of shape (batch_size, 3, height, width)
            
        Returns:
            Output logits of shape (batch_size, num_classes)
        """
        return self.base_model(x)
    
    def get_features(self, x: torch.Tensor) -> torch.Tensor:
        """
        Extract features from the model (before classification layer).
        
        Args:
            x: Input tensor of shape (batch_size, 3, height, width)
            
        Returns:
            Feature tensor
        """
        # Forward through all layers except the classifier
        return self.base_model.features(x)
    
    def freeze_base(self):
        """Freeze the base model parameters (for fine-tuning)."""
        for param in self.base_model.features.parameters():
            param.requires_grad = False
        logger.info("Base model frozen")
    
    def unfreeze_base(self):
        """Unfreeze the base model parameters."""
        for param in self.base_model.features.parameters():
            param.requires_grad = True
        logger.info("Base model unfrozen")
    
    def count_parameters(self) -> Tuple[int, int]:
        """
        Count trainable and total parameters.
        
        Returns:
            Tuple of (trainable_params, total_params)
        """
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        total = sum(p.numel() for p in self.parameters())
        return trainable, total


def create_model(
    num_classes: int = 2,
    pretrained: bool = True,
    dropout: float = 0.3,
    device: torch.device = None
) -> DeepFakeDetector:
    """
    Create and initialize a DeepFake detection model.
    
    Args:
        num_classes: Number of output classes
        pretrained: Whether to use pretrained weights
        dropout: Dropout rate
        device: Device to move model to
        
    Returns:
        Initialized model
    """
    model = DeepFakeDetector(
        num_classes=num_classes,
        pretrained=pretrained,
        dropout=dropout
    )
    
    if device is not None:
        model = model.to(device)
        logger.info(f"Model moved to {device}")
    
    trainable, total = model.count_parameters()
    logger.info(f"Model parameters: {trainable:,} trainable / {total:,} total")
    
    return model


if __name__ == "__main__":
    # Test model creation
    print("Testing DeepFake Detector model...")
    
    # Create model
    model = create_model(num_classes=2, pretrained=False)
    
    # Test forward pass
    dummy_input = torch.randn(2, 3, 224, 224)
    output = model(dummy_input)
    
    print(f"Input shape: {dummy_input.shape}")
    print(f"Output shape: {output.shape}")
    
    # Test feature extraction
    features = model.get_features(dummy_input)
    print(f"Features shape: {features.shape}")
    
    # Count parameters
    trainable, total = model.count_parameters()
    print(f"Trainable parameters: {trainable:,}")
    print(f"Total parameters: {total:,}")
    
    # Test freeze/unfreeze
    model.freeze_base()
    trainable_frozen, _ = model.count_parameters()
    print(f"Trainable parameters after freezing: {trainable_frozen:,}")
    
    model.unfreeze_base()
    trainable_unfrozen, _ = model.count_parameters()
    print(f"Trainable parameters after unfreezing: {trainable_unfrozen:,}")
    
    print("\nModel working correctly!")
