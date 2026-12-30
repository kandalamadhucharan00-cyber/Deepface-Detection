"""
Test script to verify model loading and inference
"""

import torch
import sys
from pathlib import Path

print("=" * 60)
print("DeepFake Detection - Model Test")
print("=" * 60)

# Test imports
print("\n1. Testing imports...")
try:
    from src.model import create_model
    from src.preprocessing import get_inference_transforms
    print("✅ All imports successful")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

# Test model creation
print("\n2. Testing model creation...")
try:
    model = create_model(num_classes=2, pretrained=False)
    print(f"✅ Model created successfully")
    trainable, total = model.count_parameters()
    print(f"   Parameters: {trainable:,} trainable / {total:,} total")
except Exception as e:
    print(f"❌ Model creation error: {e}")
    sys.exit(1)

# Test model loading from checkpoint
print("\n3. Testing checkpoint loading...")
MODEL_PATH = "model/best_model.pth"

try:
    if not Path(MODEL_PATH).exists():
        print(f"❌ Model checkpoint not found at {MODEL_PATH}")
        sys.exit(1)
    
    checkpoint = torch.load(MODEL_PATH, map_location='cpu')
    
    # Print checkpoint structure
    if isinstance(checkpoint, dict):
        print(f"   Checkpoint keys: {list(checkpoint.keys())}")
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        elif 'state_dict' in checkpoint:
            model.load_state_dict(checkpoint['state_dict'])
        else:
            model.load_state_dict(checkpoint)
    else:
        model.load_state_dict(checkpoint)
    
    model.eval()
    print("✅ Checkpoint loaded successfully")
    
except Exception as e:
    print(f"❌ Checkpoint loading error: {e}")
    sys.exit(1)

# Test inference
print("\n4. Testing inference...")
try:
    dummy_input = torch.randn(1, 3, 224, 224)
    
    with torch.inference_mode():
        output = model(dummy_input)
        probabilities = torch.nn.functional.softmax(output, dim=1)
    
    print(f"✅ Inference successful")
    print(f"   Input shape: {dummy_input.shape}")
    print(f"   Output shape: {output.shape}")
    print(f"   Probabilities: {probabilities[0].tolist()}")
    
except Exception as e:
    print(f"❌ Inference error: {e}")
    sys.exit(1)

# Test preprocessing
print("\n5. Testing preprocessing...")
try:
    from PIL import Image
    import numpy as np
    
    # Create dummy image
    dummy_img = Image.fromarray(np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8))
    
    transform = get_inference_transforms(image_size=224)
    tensor = transform(dummy_img)
    
    print(f"✅ Preprocessing successful")
    print(f"   Transformed tensor shape: {tensor.shape}")
    print(f"   Tensor range: [{tensor.min():.3f}, {tensor.max():.3f}]")
    
except Exception as e:
    print(f"❌ Preprocessing error: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ All tests passed!")
print("=" * 60)
print("\n📝 Summary:")
print(f"   - Model loaded from: {MODEL_PATH}")
print(f"   - Model parameters: {total:,}")
print(f"   - Input size: 224x224")
print(f"   - Output classes: 2 (Real/Fake)")
print(f"   - Device: CPU")
print("\n🚀 Ready for deployment!")
