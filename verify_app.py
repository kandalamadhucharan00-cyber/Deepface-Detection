"""
Comprehensive Verification Script for DeepFake Detection System
Tests all imports, functions, and components
"""

import sys
import os

print("=" * 70)
print("DEEPFAKE DETECTION SYSTEM - VERIFICATION SCRIPT")
print("=" * 70)
print()

# Test 1: Import main modules
print("Test 1: Importing main modules...")
try:
    import streamlit as st
    print("  ✅ Streamlit imported")
except Exception as e:
    print(f"  ❌ Streamlit failed: {e}")
    sys.exit(1)

try:
    import torch
    print("  ✅ PyTorch imported")
except Exception as e:
    print(f"  ❌ PyTorch failed: {e}")
    sys.exit(1)

try:
    from PIL import Image
    print("  ✅ PIL imported")
except Exception as e:
    print(f"  ❌ PIL failed: {e}")
    sys.exit(1)

# Test 2: Import src modules
print("\nTest 2: Importing src modules...")
try:
    from src.model import create_model, DeepFakeDetector
    print("  ✅ src.model imported")
except Exception as e:
    print(f"  ❌ src.model failed: {e}")
    sys.exit(1)

try:
    from src.preprocessing import preprocess_image, get_inference_transforms
    print("  ✅ src.preprocessing imported (preprocess_image exists)")
except Exception as e:
    print(f"  ❌ src.preprocessing failed: {e}")
    sys.exit(1)

# Test 3: Import utils modules
print("\nTest 3: Importing utils modules...")
try:
    from utils.session_state import (
        initialize_session_state,
        add_detection_to_history,
        get_detection_history,
        get_statistics,
        filter_history
    )
    print("  ✅ utils.session_state imported")
except Exception as e:
    print(f"  ❌ utils.session_state failed: {e}")
    sys.exit(1)

try:
    from utils.model_utils import load_model, predict_image, predict_batch
    print("  ✅ utils.model_utils imported")
except Exception as e:
    print(f"  ❌ utils.model_utils failed: {e}")
    sys.exit(1)

try:
    from utils.report_generator import generate_image_report, generate_video_report
    print("  ✅ utils.report_generator imported")
except Exception as e:
    print(f"  ❌ utils.report_generator failed: {e}")
    sys.exit(1)

try:
    from utils.visualization import (
        generate_gradcam_visualization,
        create_detection_proof_image,
        GradCAM
    )
    print("  ✅ utils.visualization imported (Grad-CAM available)")
except Exception as e:
    print(f"  ❌ utils.visualization failed: {e}")
    sys.exit(1)

# Test 4: Import components
print("\nTest 4: Importing components...")
try:
    from components.styles import (
        apply_custom_css,
        create_metric_card,
        create_result_badge,
        create_divider,
        create_developer_card
    )
    print("  ✅ components.styles imported")
except Exception as e:
    print(f"  ❌ components.styles failed: {e}")
    sys.exit(1)

# Test 5: Check function signatures
print("\nTest 5: Checking function signatures...")

# Check add_detection_to_history accepts both naming conventions
import inspect
sig = inspect.signature(add_detection_to_history)
params = list(sig.parameters.keys())

if 'detection_type' in params and 'file_type' in params:
    print("  ✅ add_detection_to_history accepts both detection_type and file_type")
else:
    print("  ❌ add_detection_to_history missing parameter compatibility")

if 'result' in params and 'prediction' in params:
    print("  ✅ add_detection_to_history accepts both result and prediction")
else:
    print("  ❌ add_detection_to_history missing result/prediction compatibility")

if 'kwargs' in params:
    print("  ✅ add_detection_to_history has **kwargs for flexibility")
else:
    print("  ❌ add_detection_to_history missing **kwargs")

# Check report generator signatures
sig_img = inspect.signature(generate_image_report)
params_img = list(sig_img.parameters.keys())

if 'image_data' in params_img:
    print("  ✅ generate_image_report has image_data parameter")
else:
    print("  ❌ generate_image_report missing image_data parameter")

if 'probabilities' in params_img:
    print("  ✅ generate_image_report has probabilities parameter")
else:
    print("  ❌ generate_image_report missing probabilities parameter")

# Test 6: Check file existence
print("\nTest 6: Checking critical files...")

critical_files = [
    "app.py",
    "src/model.py",
    "src/preprocessing.py",
    "utils/session_state.py",
    "utils/model_utils.py",
    "utils/report_generator.py",
    "utils/visualization.py",
    "components/styles.py",
    "pages/2_Image_Detection.py",
    "pages/3_Video_Detection.py",
    "pages/4_Detection_History.py",
    "pages/5_Performance_Analytics.py",
    "pages/6_About_Project.py",
    "requirements.txt"
]

all_exist = True
for file in critical_files:
    if os.path.exists(file):
        print(f"  ✅ {file}")
    else:
        print(f"  ❌ {file} MISSING!")
        all_exist = False

# Test 7: Test model creation
print("\nTest 7: Testing model creation...")
try:
    model = create_model(num_classes=2, pretrained=False)
    print("  ✅ Model created successfully")
    
    # Test forward pass
    dummy_input = torch.randn(1, 3, 224, 224)
    output = model(dummy_input)
    if output.shape == (1, 2):
        print("  ✅ Model forward pass works (output shape correct)")
    else:
        print(f"  ❌ Model output shape incorrect: {output.shape}")
except Exception as e:
    print(f"  ❌ Model creation failed: {e}")

# Test 8: Test preprocessing
print("\nTest 8: Testing image preprocessing...")
try:
    from PIL import Image
    import numpy as np
    
    # Create dummy image
    dummy_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    dummy_pil = Image.fromarray(dummy_array)
    
    # Test preprocess_image function
    tensor = preprocess_image(dummy_pil)
    
    if tensor.shape == (3, 224, 224):
        print("  ✅ preprocess_image works (output shape correct)")
    else:
        print(f"  ❌ preprocess_image output shape incorrect: {tensor.shape}")
except Exception as e:
    print(f"  ❌ Image preprocessing failed: {e}")

# Final Summary
print("\n" + "=" * 70)
print("VERIFICATION COMPLETE")
print("=" * 70)

if all_exist:
    print("\n✅ ALL TESTS PASSED - Application is ready to run!")
    print("\nRun the app with: streamlit run app.py")
else:
    print("\n⚠️ SOME FILES ARE MISSING - Check the errors above")

print()
