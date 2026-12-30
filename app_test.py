"""
Minimal test to identify the error
"""
import streamlit as st

st.title("🔍 DeepFake Detection System - Test")

try:
    import numpy as np
    st.success("✅ NumPy imported successfully")
    st.write(f"NumPy version: {np.__version__}")
except Exception as e:
    st.error(f"❌ NumPy error: {e}")

try:
    import cv2
    st.success("✅ OpenCV imported successfully")
    st.write(f"OpenCV version: {cv2.__version__}")
except Exception as e:
    st.error(f"❌ OpenCV error: {e}")

try:
    import matplotlib.pyplot as plt
    st.success("✅ Matplotlib imported successfully")
except Exception as e:
    st.error(f"❌ Matplotlib error: {e}")

try:
    import pandas as pd
    st.success("✅ Pandas imported successfully")
    st.write(f"Pandas version: {pd.__version__}")
except Exception as e:
    st.error(f"❌ Pandas error: {e}")

try:
    from PIL import Image
    st.success("✅ PIL/Pillow imported successfully")
except Exception as e:
    st.error(f"❌ PIL error: {e}")

st.write("✅ All basic imports working!")
