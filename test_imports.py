#!/usr/bin/env python3
"""
Test script to verify all imports work correctly
"""

print("Testing imports...")

try:
    import streamlit as st
    print("✓ streamlit")
except ImportError as e:
    print(f"✗ streamlit: {e}")

try:
    import numpy as np
    print("✓ numpy")
except ImportError as e:
    print(f"✗ numpy: {e}")

try:
    import cv2
    print("✓ cv2 (opencv-python-headless)")
except ImportError as e:
    print(f"✗ cv2: {e}")

try:
    from PIL import Image
    print("✓ PIL (Pillow)")
except ImportError as e:
    print(f"✗ PIL: {e}")

try:
    from pathlib import Path
    print("✓ pathlib")
except ImportError as e:
    print(f"✗ pathlib: {e}")

try:
    import json
    print("✓ json")
except ImportError as e:
    print(f"✗ json: {e}")

try:
    from datetime import datetime
    print("✓ datetime")
except ImportError as e:
    print(f"✗ datetime: {e}")

try:
    import pandas as pd
    print("✓ pandas")
except ImportError as e:
    print(f"✗ pandas: {e}")

try:
    import matplotlib.pyplot as plt
    print("✓ matplotlib")
except ImportError as e:
    print(f"✗ matplotlib: {e}")

try:
    import io
    print("✓ io")
except ImportError as e:
    print(f"✗ io: {e}")

try:
    import tempfile
    print("✓ tempfile")
except ImportError as e:
    print(f"✗ tempfile: {e}")

try:
    import os
    print("✓ os")
except ImportError as e:
    print(f"✗ os: {e}")

try:
    import time
    print("✓ time")
except ImportError as e:
    print(f"✗ time: {e}")

try:
    import scipy
    print("✓ scipy")
except ImportError as e:
    print(f"✗ scipy: {e}")

try:
    import torch
    print("✓ torch")
    print(f"  PyTorch version: {torch.__version__}")
except ImportError as e:
    print(f"✗ torch: {e}")

try:
    import torchvision
    print("✓ torchvision")
    print(f"  TorchVision version: {torchvision.__version__}")
except ImportError as e:
    print(f"✗ torchvision: {e}")

print("\n✅ All imports test completed!")
