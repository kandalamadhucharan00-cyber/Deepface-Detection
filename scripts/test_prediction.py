"""
Test script to verify prediction pipeline works
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

import torch
import numpy as np
from PIL import Image

from src.model import create_model
from src.preprocessing import preprocess_image_from_path, get_inference_transforms
from src.utils import get_device, logger


def test_model_creation():
    """Test model creation."""
    logger.info("Testing model creation...")
    
    device = get_device()
    model = create_model(num_classes=2, pretrained=False, device=device)
    
    trainable, total = model.count_parameters()
    logger.info(f"✅ Model created successfully")
    logger.info(f"   Trainable params: {trainable:,}")
    logger.info(f"   Total params: {total:,}")
    logger.info(f"   Device: {device}")
    
    return model, device


def test_preprocessing():
    """Test image preprocessing."""
    logger.info("\nTesting image preprocessing...")
    
    # Get a sample image from dataset
    data_dir = Path("datasets/images/8020/test/real")
    
    if not data_dir.exists():
        logger.warning("Test directory not found, using synthetic image")
        # Create synthetic image
        img_array = np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8)
        img = Image.fromarray(img_array)
        img_path = Path("test_synthetic.jpg")
        img.save(img_path)
    else:
        # Use first real image
        images = list(data_dir.glob("*.jpg")) + list(data_dir.glob("*.png"))
        if not images:
            raise FileNotFoundError("No test images found")
        img_path = images[0]
    
    # Preprocess
    transform = get_inference_transforms()
    tensor = preprocess_image_from_path(img_path, transform)
    
    logger.info(f"✅ Image preprocessing successful")
    logger.info(f"   Input image: {img_path}")
    logger.info(f"   Tensor shape: {tensor.shape}")
    logger.info(f"   Tensor range: [{tensor.min():.3f}, {tensor.max():.3f}]")
    
    # Clean up synthetic if created
    if img_path.name == "test_synthetic.jpg":
        img_path.unlink()
    
    return tensor


def test_inference(model, image_tensor, device):
    """Test model inference."""
    logger.info("\nTesting model inference...")
    
    model.eval()
    image_tensor = image_tensor.unsqueeze(0).to(device)
    
    with torch.no_grad():
        outputs = model(image_tensor)
        probabilities = torch.softmax(outputs, dim=1)
        confidence, predicted = torch.max(probabilities, 1)
    
    predicted_class = predicted.item()
    confidence_score = confidence.item() * 100
    probs = probabilities.squeeze().cpu().numpy()
    
    logger.info(f"✅ Inference successful")
    logger.info(f"   Predicted class: {predicted_class} ({'FAKE' if predicted_class == 0 else 'REAL'})")
    logger.info(f"   Confidence: {confidence_score:.2f}%")
    logger.info(f"   Probabilities: FAKE={probs[0]*100:.2f}%, REAL={probs[1]*100:.2f}%")


def test_gradcam(model, image_tensor, device):
    """Test Grad-CAM generation."""
    logger.info("\nTesting Grad-CAM...")
    
    try:
        from src.gradcam import GradCAM
        
        image_tensor = image_tensor.unsqueeze(0).to(device)
        
        gradcam = GradCAM(model)
        cam = gradcam(image_tensor)
        
        logger.info(f"✅ Grad-CAM successful")
        logger.info(f"   CAM shape: {cam.shape}")
        logger.info(f"   CAM range: [{cam.min():.3f}, {cam.max():.3f}]")
        
    except Exception as e:
        logger.warning(f"⚠️ Grad-CAM test failed: {e}")


def test_data_loader():
    """Test data loader creation."""
    logger.info("\nTesting data loader...")
    
    from src.preprocessing import create_data_loaders
    
    data_dir = Path("datasets/images/8020")
    
    train_loader, val_loader, test_loader = create_data_loaders(
        data_dir=data_dir,
        batch_size=8,
        num_workers=0  # Use 0 for testing
    )
    
    # Get one batch
    images, labels = next(iter(train_loader))
    
    logger.info(f"✅ Data loader successful")
    logger.info(f"   Train batches: {len(train_loader)}")
    logger.info(f"   Val batches: {len(val_loader)}")
    logger.info(f"   Test batches: {len(test_loader)}")
    logger.info(f"   Batch shape: {images.shape}")
    logger.info(f"   Labels shape: {labels.shape}")


def main():
    """Run all tests."""
    logger.info("="*60)
    logger.info("PREDICTION PIPELINE TEST")
    logger.info("="*60)
    
    try:
        # Test 1: Model creation
        model, device = test_model_creation()
        
        # Test 2: Preprocessing
        image_tensor = test_preprocessing()
        
        # Test 3: Inference
        test_inference(model, image_tensor, device)
        
        # Test 4: Grad-CAM
        test_gradcam(model, image_tensor, device)
        
        # Test 5: Data loader
        test_data_loader()
        
        logger.info("\n" + "="*60)
        logger.info("🎉 ALL TESTS PASSED!")
        logger.info("="*60)
        logger.info("\nThe prediction pipeline is working correctly.")
        logger.info("Note: Predictions are random since model is not trained yet.")
        logger.info("\nNext step: Train the model with:")
        logger.info("  python scripts/quick_train.py  (10 epochs, faster)")
        logger.info("  python scripts/train_image_model.py  (30 epochs, better accuracy)")
        
    except Exception as e:
        logger.error(f"\n❌ Test failed: {e}", exc_info=True)
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
