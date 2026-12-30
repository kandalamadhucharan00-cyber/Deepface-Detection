"""
Image preprocessing and data augmentation for DeepFake Detection
"""

import torch
import torchvision.transforms as transforms
from torchvision import datasets
from torch.utils.data import DataLoader, WeightedRandomSampler
from typing import Tuple, Optional
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


# Image normalization parameters (ImageNet stats for transfer learning)
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

# Standard input size for EfficientNet-B0
IMAGE_SIZE = 224


def get_train_transforms(image_size: int = IMAGE_SIZE) -> transforms.Compose:
    """
    Get training data augmentation transforms.
    
    Args:
        image_size: Target image size
        
    Returns:
        Composed transforms for training
    """
    return transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(degrees=15),
        transforms.ColorJitter(
            brightness=0.2,
            contrast=0.2,
            saturation=0.2,
            hue=0.1
        ),
        transforms.RandomAffine(
            degrees=0,
            translate=(0.1, 0.1),
            scale=(0.9, 1.1)
        ),
        transforms.ToTensor(),
        transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
    ])


def get_val_transforms(image_size: int = IMAGE_SIZE) -> transforms.Compose:
    """
    Get validation/test transforms (no augmentation).
    
    Args:
        image_size: Target image size
        
    Returns:
        Composed transforms for validation/testing
    """
    return transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
    ])


def get_inference_transforms(image_size: int = IMAGE_SIZE) -> transforms.Compose:
    """
    Get transforms for inference (same as validation).
    
    Args:
        image_size: Target image size
        
    Returns:
        Composed transforms for inference
    """
    return get_val_transforms(image_size)


def create_data_loaders(
    data_dir: Path,
    batch_size: int = 32,
    num_workers: int = 4,
    use_weighted_sampler: bool = False,
    image_size: int = IMAGE_SIZE
) -> Tuple[DataLoader, DataLoader, DataLoader]:
    """
    Create train, validation, and test data loaders.
    
    Args:
        data_dir: Path to dataset directory containing train/valid/test folders
        batch_size: Batch size for training
        num_workers: Number of worker processes for data loading
        use_weighted_sampler: Whether to use weighted sampling for class imbalance
        image_size: Target image size
        
    Returns:
        Tuple of (train_loader, val_loader, test_loader)
    """
    # Define transforms
    train_transforms = get_train_transforms(image_size)
    val_transforms = get_val_transforms(image_size)
    
    # Load datasets
    train_dataset = datasets.ImageFolder(
        root=data_dir / "train",
        transform=train_transforms
    )
    
    val_dataset = datasets.ImageFolder(
        root=data_dir / "valid",
        transform=val_transforms
    )
    
    test_dataset = datasets.ImageFolder(
        root=data_dir / "test",
        transform=val_transforms
    )
    
    logger.info(f"Train dataset: {len(train_dataset)} images")
    logger.info(f"Validation dataset: {len(val_dataset)} images")
    logger.info(f"Test dataset: {len(test_dataset)} images")
    logger.info(f"Classes: {train_dataset.classes}")
    logger.info(f"Class to index mapping: {train_dataset.class_to_idx}")
    
    # Create weighted sampler if requested
    sampler = None
    if use_weighted_sampler:
        targets = torch.tensor(train_dataset.targets)
        class_counts = torch.bincount(targets)
        class_weights = 1.0 / class_counts.float()
        sample_weights = class_weights[targets]
        
        sampler = WeightedRandomSampler(
            weights=sample_weights,
            num_samples=len(sample_weights),
            replacement=True
        )
        logger.info(f"Using weighted sampler with class weights: {class_weights.tolist()}")
    
    # Create data loaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        sampler=sampler,
        shuffle=(sampler is None),  # Don't shuffle if using sampler
        num_workers=num_workers,
        pin_memory=True
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )
    
    test_loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )
    
    return train_loader, val_loader, test_loader


def denormalize_image(
    tensor: torch.Tensor,
    mean: list = IMAGENET_MEAN,
    std: list = IMAGENET_STD
) -> np.ndarray:
    """
    Denormalize a tensor image back to [0, 1] range.
    
    Args:
        tensor: Normalized image tensor (C, H, W)
        mean: Normalization mean values
        std: Normalization std values
        
    Returns:
        Denormalized image as numpy array (H, W, C)
    """
    # Clone to avoid modifying original
    tensor = tensor.clone()
    
    # Denormalize
    for t, m, s in zip(tensor, mean, std):
        t.mul_(s).add_(m)
    
    # Clip to valid range
    tensor = torch.clamp(tensor, 0, 1)
    
    # Convert to numpy and transpose to (H, W, C)
    image = tensor.cpu().numpy().transpose(1, 2, 0)
    
    return image


def preprocess_image(image, transform: Optional[transforms.Compose] = None) -> torch.Tensor:
    """
    Preprocess a PIL Image for inference.
    
    Args:
        image: PIL Image object
        transform: Optional transform to apply
        
    Returns:
        Preprocessed image tensor
    """
    from PIL import Image
    
    if transform is None:
        transform = get_inference_transforms()
    
    # Ensure it's a PIL Image
    if not isinstance(image, Image.Image):
        raise TypeError(f"Expected PIL Image, got {type(image)}")
    
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    tensor = transform(image)
    return tensor


def preprocess_image_from_path(
    image_path: Path,
    transform: Optional[transforms.Compose] = None
) -> torch.Tensor:
    """
    Load and preprocess an image from path.
    
    Args:
        image_path: Path to image file
        transform: Optional transform to apply
        
    Returns:
        Preprocessed image tensor
    """
    from PIL import Image
    
    if transform is None:
        transform = get_inference_transforms()
    
    image = Image.open(image_path).convert('RGB')
    tensor = transform(image)
    
    return tensor


def preprocess_image_from_array(
    image_array: np.ndarray,
    transform: Optional[transforms.Compose] = None
) -> torch.Tensor:
    """
    Preprocess an image from numpy array.
    
    Args:
        image_array: Image as numpy array (H, W, C) in RGB format
        transform: Optional transform to apply
        
    Returns:
        Preprocessed image tensor
    """
    from PIL import Image
    
    if transform is None:
        transform = get_inference_transforms()
    
    # Convert to PIL Image
    if image_array.dtype != np.uint8:
        image_array = (image_array * 255).astype(np.uint8)
    
    image = Image.fromarray(image_array)
    tensor = transform(image)
    
    return tensor


def get_class_names(data_dir: Path) -> list:
    """
    Get class names from dataset directory.
    
    Args:
        data_dir: Path to dataset directory
        
    Returns:
        List of class names (sorted alphabetically)
    """
    train_dir = data_dir / "train"
    if not train_dir.exists():
        raise FileNotFoundError(f"Training directory not found: {train_dir}")
    
    dataset = datasets.ImageFolder(root=train_dir)
    return dataset.classes


def get_class_to_idx(data_dir: Path) -> dict:
    """
    Get class to index mapping from dataset directory.
    
    Args:
        data_dir: Path to dataset directory
        
    Returns:
        Dictionary mapping class names to indices
    """
    train_dir = data_dir / "train"
    if not train_dir.exists():
        raise FileNotFoundError(f"Training directory not found: {train_dir}")
    
    dataset = datasets.ImageFolder(root=train_dir)
    return dataset.class_to_idx


if __name__ == "__main__":
    # Test preprocessing functions
    print("Testing preprocessing module...")
    
    # Test transforms
    train_transform = get_train_transforms()
    val_transform = get_val_transforms()
    print(f"Train transforms: {train_transform}")
    print(f"Validation transforms: {val_transform}")
    
    # Test with dummy data
    from PIL import Image
    import numpy as np
    
    dummy_image = np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8)
    dummy_pil = Image.fromarray(dummy_image)
    
    transformed = train_transform(dummy_pil)
    print(f"Transformed tensor shape: {transformed.shape}")
    print(f"Transformed tensor range: [{transformed.min():.3f}, {transformed.max():.3f}]")
    
    # Test denormalization
    denorm = denormalize_image(transformed)
    print(f"Denormalized shape: {denorm.shape}")
    print(f"Denormalized range: [{denorm.min():.3f}, {denorm.max():.3f}]")
    
    print("Preprocessing module working correctly!")
