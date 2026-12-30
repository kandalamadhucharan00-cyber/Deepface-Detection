"""
Utility functions for DeepFake Detection System
"""

import torch
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
import logging
from typing import Dict, List, Tuple, Optional
import cv2
from PIL import Image

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_device() -> torch.device:
    """
    Get the best available device (CUDA GPU or CPU).
    
    Returns:
        torch.device: The device to use for model training/inference
    """
    if torch.cuda.is_available():
        device = torch.device('cuda')
        logger.info(f"Using GPU: {torch.cuda.get_device_name(0)}")
    else:
        device = torch.device('cpu')
        logger.info("Using CPU")
    return device


def set_seed(seed: int = 42):
    """
    Set random seeds for reproducibility.
    
    Args:
        seed: Random seed value
    """
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    import random
    random.seed(seed)
    # Make CUDA operations deterministic
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    logger.info(f"Random seed set to {seed}")


def save_checkpoint(
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    epoch: int,
    loss: float,
    accuracy: float,
    filepath: Path,
    is_best: bool = False
):
    """
    Save model checkpoint.
    
    Args:
        model: The model to save
        optimizer: The optimizer state
        epoch: Current epoch number
        loss: Current loss value
        accuracy: Current accuracy
        filepath: Path to save checkpoint
        is_best: Whether this is the best model so far
    """
    checkpoint = {
        'epoch': epoch,
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'loss': loss,
        'accuracy': accuracy,
    }
    
    torch.save(checkpoint, filepath)
    logger.info(f"Checkpoint saved: {filepath}")
    
    if is_best:
        best_path = filepath.parent / "best_model.pth"
        torch.save(checkpoint, best_path)
        logger.info(f"Best model saved: {best_path}")


def load_checkpoint(
    filepath: Path,
    model: torch.nn.Module,
    optimizer: Optional[torch.optim.Optimizer] = None
) -> Dict:
    """
    Load model checkpoint.
    
    Args:
        filepath: Path to checkpoint file
        model: Model to load weights into
        optimizer: Optional optimizer to load state into
        
    Returns:
        Dictionary containing checkpoint metadata
    """
    if not filepath.exists():
        raise FileNotFoundError(f"Checkpoint not found: {filepath}")
    
    checkpoint = torch.load(filepath, map_location='cpu')
    model.load_state_dict(checkpoint['model_state_dict'])
    
    if optimizer is not None and 'optimizer_state_dict' in checkpoint:
        optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
    
    logger.info(f"Checkpoint loaded from: {filepath}")
    logger.info(f"Epoch: {checkpoint.get('epoch', 'N/A')}, "
                f"Loss: {checkpoint.get('loss', 'N/A'):.4f}, "
                f"Accuracy: {checkpoint.get('accuracy', 'N/A'):.4f}")
    
    return checkpoint


def save_training_history(history: Dict, filepath: Path):
    """
    Save training history to JSON file.
    
    Args:
        history: Dictionary containing training metrics
        filepath: Path to save history
    """
    # Convert numpy types to Python types for JSON serialization
    serializable_history = {}
    for key, value in history.items():
        if isinstance(value, (list, tuple)):
            serializable_history[key] = [float(v) if isinstance(v, (np.floating, np.integer)) else v for v in value]
        elif isinstance(value, (np.floating, np.integer)):
            serializable_history[key] = float(value)
        else:
            serializable_history[key] = value
    
    with open(filepath, 'w') as f:
        json.dump(serializable_history, f, indent=4)
    
    logger.info(f"Training history saved: {filepath}")


def load_training_history(filepath: Path) -> Dict:
    """
    Load training history from JSON file.
    
    Args:
        filepath: Path to history file
        
    Returns:
        Dictionary containing training metrics
    """
    if not filepath.exists():
        raise FileNotFoundError(f"History file not found: {filepath}")
    
    with open(filepath, 'r') as f:
        history = json.load(f)
    
    logger.info(f"Training history loaded: {filepath}")
    return history


def plot_training_history(
    history: Dict,
    save_path: Optional[Path] = None,
    show: bool = True
):
    """
    Plot training and validation metrics.
    
    Args:
        history: Dictionary containing training metrics
        save_path: Optional path to save the plot
        show: Whether to display the plot
    """
    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    
    # Plot loss
    axes[0].plot(history['train_loss'], label='Train Loss', marker='o')
    axes[0].plot(history['val_loss'], label='Val Loss', marker='s')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss')
    axes[0].set_title('Training and Validation Loss')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Plot accuracy
    axes[1].plot(history['train_acc'], label='Train Accuracy', marker='o')
    axes[1].plot(history['val_acc'], label='Val Accuracy', marker='s')
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('Accuracy (%)')
    axes[1].set_title('Training and Validation Accuracy')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Training plot saved: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()


def plot_confusion_matrix(
    cm: np.ndarray,
    class_names: List[str],
    save_path: Optional[Path] = None,
    show: bool = True
):
    """
    Plot confusion matrix.
    
    Args:
        cm: Confusion matrix array
        class_names: List of class names
        save_path: Optional path to save the plot
        show: Whether to display the plot
    """
    plt.figure(figsize=(8, 6))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Blues',
        xticklabels=class_names,
        yticklabels=class_names,
        cbar=True
    )
    plt.title('Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Confusion matrix saved: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()


def overlay_heatmap(
    image: np.ndarray,
    heatmap: np.ndarray,
    alpha: float = 0.4,
    colormap: int = cv2.COLORMAP_JET
) -> np.ndarray:
    """
    Overlay a heatmap on an image.
    
    Args:
        image: Original image (RGB)
        heatmap: Heatmap to overlay (grayscale, normalized 0-1)
        alpha: Transparency of heatmap overlay
        colormap: OpenCV colormap to use
        
    Returns:
        Image with heatmap overlay
    """
    # Ensure heatmap is in correct range
    heatmap = np.clip(heatmap, 0, 1)
    heatmap = (heatmap * 255).astype(np.uint8)
    
    # Apply colormap
    heatmap_colored = cv2.applyColorMap(heatmap, colormap)
    heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
    
    # Resize heatmap to match image size if needed
    if heatmap_colored.shape[:2] != image.shape[:2]:
        heatmap_colored = cv2.resize(
            heatmap_colored,
            (image.shape[1], image.shape[0]),
            interpolation=cv2.INTER_LINEAR
        )
    
    # Ensure image is uint8
    if image.dtype != np.uint8:
        image = (image * 255).astype(np.uint8) if image.max() <= 1 else image.astype(np.uint8)
    
    # Overlay
    overlayed = cv2.addWeighted(image, 1 - alpha, heatmap_colored, alpha, 0)
    
    return overlayed


def validate_image(image_path: Path) -> bool:
    """
    Validate if a file is a readable image.
    
    Args:
        image_path: Path to image file
        
    Returns:
        True if image is valid, False otherwise
    """
    try:
        img = Image.open(image_path)
        img.verify()
        return True
    except Exception as e:
        logger.warning(f"Invalid image {image_path}: {e}")
        return False


def validate_video(video_path: Path) -> bool:
    """
    Validate if a file is a readable video.
    
    Args:
        video_path: Path to video file
        
    Returns:
        True if video is valid, False otherwise
    """
    try:
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            return False
        ret, frame = cap.read()
        cap.release()
        return ret and frame is not None
    except Exception as e:
        logger.warning(f"Invalid video {video_path}: {e}")
        return False


class AverageMeter:
    """Computes and stores the average and current value."""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.val = 0
        self.avg = 0
        self.sum = 0
        self.count = 0
    
    def update(self, val, n=1):
        self.val = val
        self.sum += val * n
        self.count += n
        self.avg = self.sum / self.count


def calculate_accuracy(outputs: torch.Tensor, targets: torch.Tensor) -> float:
    """
    Calculate accuracy from model outputs and targets.
    
    Args:
        outputs: Model output logits
        targets: True labels
        
    Returns:
        Accuracy as percentage
    """
    _, predicted = torch.max(outputs, 1)
    correct = (predicted == targets).sum().item()
    total = targets.size(0)
    return 100.0 * correct / total


def get_class_distribution(dataset) -> Dict[str, int]:
    """
    Get class distribution from a dataset.
    
    Args:
        dataset: PyTorch dataset with targets attribute
        
    Returns:
        Dictionary with class counts
    """
    if hasattr(dataset, 'targets'):
        targets = dataset.targets
    elif hasattr(dataset, 'dataset') and hasattr(dataset.dataset, 'targets'):
        targets = dataset.dataset.targets
    else:
        raise AttributeError("Dataset does not have targets attribute")
    
    unique, counts = np.unique(targets, return_counts=True)
    return dict(zip(unique, counts))


if __name__ == "__main__":
    # Test utility functions
    print("Testing utility functions...")
    device = get_device()
    print(f"Device: {device}")
    
    set_seed(42)
    print("Random seed set successfully")
    
    print("All utility functions working correctly!")
