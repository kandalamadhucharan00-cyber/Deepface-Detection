"""
Quick verification script to check if the project is set up correctly.
"""

import sys
from pathlib import Path

print("="*60)
print("DeepFake Detection System - Setup Verification")
print("="*60)

success_count = 0
total_tests = 0

def test(description, func):
    """Run a test and report results."""
    global success_count, total_tests
    total_tests += 1
    try:
        print(f"\n{total_tests}. {description}...", end=" ")
        func()
        print("✅")
        success_count += 1
        return True
    except Exception as e:
        print(f"❌\n   Error: {e}")
        return False


# Test 1: Check Python version
def check_python():
    version = sys.version_info
    assert version.major == 3 and version.minor >= 8, f"Python 3.8+ required, found {version.major}.{version.minor}"
    print(f"(Python {version.major}.{version.minor}.{version.micro})", end=" ")

test("Check Python version", check_python)


# Test 2: Import core dependencies
def check_dependencies():
    import torch
    import torchvision
    import cv2
    import numpy as np
    import PIL
    import streamlit
    import pandas
    import matplotlib
    import sklearn
    
    print(f"(PyTorch {torch.__version__}, OpenCV {cv2.__version__}, NumPy {np.__version__})", end=" ")

test("Import core dependencies", check_dependencies)


# Test 3: Check dataset
def check_dataset():
    data_dir = Path("datasets/images/8020")
    assert data_dir.exists(), f"Dataset not found: {data_dir}"
    
    train_dir = data_dir / "train"
    assert train_dir.exists(), "Training directory not found"
    
    real_dir = train_dir / "real"
    fake_dir = train_dir / "fake"
    
    real_count = len(list(real_dir.glob("*"))) if real_dir.exists() else 0
    fake_count = len(list(fake_dir.glob("*"))) if fake_dir.exists() else 0
    
    assert real_count > 0, "No real images found"
    assert fake_count > 0, "No fake images found"
    
    print(f"({real_count} real, {fake_count} fake)", end=" ")

test("Check image dataset", check_dataset)


# Test 4: Import src modules
def check_src_modules():
    sys.path.insert(0, str(Path.cwd()))
    from src import utils, preprocessing
    print("(utils, preprocessing)", end=" ")

test("Import src modules", check_src_modules)


# Test 5: Check project structure
def check_structure():
    required_dirs = [
        "src",
        "scripts",
        "notebooks",
        "checkpoints",
        "training_results",
        ".streamlit"
    ]
    
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        assert dir_path.exists(), f"Missing directory: {dir_name}"
    
    required_files = [
        "app.py",
        "requirements.txt",
        "README.md",
        ".gitignore"
    ]
    
    for file_name in required_files:
        file_path = Path(file_name)
        assert file_path.exists(), f"Missing file: {file_name}"
    
    print("(all directories and files present)", end=" ")

test("Check project structure", check_structure)


# Test 6: Check Streamlit config
def check_streamlit_config():
    config_path = Path(".streamlit/config.toml")
    assert config_path.exists(), "Streamlit config not found"
    print("(config.toml)", end=" ")

test("Check Streamlit configuration", check_streamlit_config)


# Test 7: Verify OpenCV-NumPy compatibility
def check_opencv_numpy():
    import cv2
    import numpy as np
    
    # This was the issue: numpy 2.x not compatible with opencv
    # We're using numpy 1.26.4
    test_array = np.zeros((100, 100, 3), dtype=np.uint8)
    cv2.cvtColor(test_array, cv2.COLOR_BGR2RGB)
    
    np_version = tuple(map(int, np.__version__.split('.')[:2]))
    cv_version = cv2.__version__
    
    print(f"(NumPy {np.__version__} compatible with OpenCV {cv_version})", end=" ")

test("Verify OpenCV-NumPy compatibility", check_opencv_numpy)


# Summary
print("\n" + "="*60)
print(f"Results: {success_count}/{total_tests} tests passed")
print("="*60)

if success_count == total_tests:
    print("\n🎉 SUCCESS! Project is correctly set up.")
    print("\nNext steps:")
    print("1. Train the model: python scripts/train_image_model.py")
    print("2. Or use Google Colab notebook for GPU training")
    print("3. After training, run: streamlit run app.py")
else:
    print("\n⚠️ Some tests failed. Please resolve the issues above.")
    sys.exit(1)
