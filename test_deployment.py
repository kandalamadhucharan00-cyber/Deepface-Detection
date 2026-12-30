"""
Quick deployment test script
Tests all imports and model loading
"""

import sys
print("Python version:", sys.version)

print("\n=== Testing Imports ===")

try:
    import streamlit as st
    print("✓ streamlit imported successfully")
except Exception as e:
    print(f"✗ streamlit import failed: {e}")

try:
    import torch
    print(f"✓ torch imported successfully (version: {torch.__version__})")
except Exception as e:
    print(f"✗ torch import failed: {e}")

try:
    import torchvision
    print(f"✓ torchvision imported successfully (version: {torchvision.__version__})")
except Exception as e:
    print(f"✗ torchvision import failed: {e}")

try:
    import cv2
    print(f"✓ cv2 (OpenCV) imported successfully (version: {cv2.__version__})")
except Exception as e:
    print(f"✗ cv2 import failed: {e}")

try:
    from PIL import Image
    import PIL
    print(f"✓ PIL imported successfully (version: {PIL.__version__})")
except Exception as e:
    print(f"✗ PIL import failed: {e}")

try:
    import numpy as np
    print(f"✓ numpy imported successfully (version: {np.__version__})")
except Exception as e:
    print(f"✗ numpy import failed: {e}")

print("\n=== Testing Project Modules ===")

try:
    from src.model import create_model
    print("✓ src.model.create_model imported successfully")
except Exception as e:
    print(f"✗ src.model import failed: {e}")

try:
    from src.preprocessing import get_inference_transforms
    print("✓ src.preprocessing.get_inference_transforms imported successfully")
except Exception as e:
    print(f"✗ src.preprocessing import failed: {e}")

print("\n=== Testing Model Loading ===")

try:
    import os
    MODEL_PATH = "model/best_model.pth"
    
    if not os.path.exists(MODEL_PATH):
        print(f"✗ Model file not found at {MODEL_PATH}")
    else:
        print(f"✓ Model file exists at {MODEL_PATH}")
        
        # Try to load model
        model = create_model(num_classes=2, pretrained=False, device=torch.device('cpu'))
        print("✓ Model created successfully")
        
        checkpoint = torch.load(MODEL_PATH, map_location=torch.device('cpu'), weights_only=False)
        print("✓ Checkpoint loaded successfully")
        
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        elif 'state_dict' in checkpoint:
            model.load_state_dict(checkpoint['state_dict'])
        else:
            model.load_state_dict(checkpoint)
        
        print("✓ Model weights loaded successfully")
        model.eval()
        print("✓ Model set to eval mode")
        
        # Test forward pass
        dummy_input = torch.randn(1, 3, 224, 224)
        with torch.inference_mode():
            output = model(dummy_input)
        print(f"✓ Forward pass successful, output shape: {output.shape}")
        
except Exception as e:
    print(f"✗ Model loading failed: {e}")
    import traceback
    traceback.print_exc()

print("\n=== Testing OpenCV Functionality ===")

try:
    # Test face cascade
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    if face_cascade.empty():
        print("✗ Face cascade failed to load")
    else:
        print("✓ Face cascade loaded successfully")
except Exception as e:
    print(f"✗ Face cascade failed: {e}")

print("\n=== All Tests Complete ===")
print("If all tests passed, the application is ready for deployment!")
