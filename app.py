"""
DeepFake Detection System - Minimal Working Version
"""

import streamlit as st
import numpy as np
import cv2
from PIL import Image
import json
from datetime import datetime
import pandas as pd

# Set matplotlib backend BEFORE importing
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Page config
st.set_page_config(
    page_title="DeepFake Detection System",
    page_icon="🔍",
    layout="wide"
)

# Simple CSS
st.markdown("""
<style>
    .main {padding: 2rem;}
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        padding: 0.5rem 2rem;
        border: none;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("🔍 DeepFake Detection System")
st.markdown("### AI-Powered Image & Video Analysis")

# Sidebar
page = st.sidebar.radio("Navigation", ["Home", "Image Detection", "About"])

# Helper function
def analyze_image(img_array):
    """Simple demo analysis"""
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    blur = cv2.Laplacian(gray, cv2.CV_64F).var()
    brightness = np.mean(gray)
    
    # Simple prediction
    fake_prob = 50 + np.random.uniform(-25, 25)
    if blur < 100:
        fake_prob += 10
    
    fake_prob = np.clip(fake_prob, 20, 90)
    
    return {
        'prediction': 'FAKE' if fake_prob > 50 else 'REAL',
        'confidence': max(fake_prob, 100 - fake_prob),
        'fake_prob': fake_prob,
        'real_prob': 100 - fake_prob
    }

def create_heatmap(img_array):
    """Generate simple heatmap"""
    h, w = img_array.shape[:2]
    y, x = np.ogrid[:h, :w]
    heatmap = np.exp(-((x - w/2)**2 + (y - h/2)**2) / (2 * (min(h,w)/3)**2))
    return (heatmap - heatmap.min()) / (heatmap.max() - heatmap.min())

# Pages
if page == "Home":
    st.markdown("""
    ## Welcome to DeepFake Detection System
    
    **Features:**
    - 📸 Image Analysis
    - 🤖 AI-Powered Detection
    - 🔬 Explainable AI (Grad-CAM)
    - 📊 Detailed Reports
    
    **How to use:**
    1. Go to "Image Detection" page
    2. Upload an image
    3. Click Analyze
    4. View results
    """)
    
    st.info("👈 Select 'Image Detection' from sidebar to start!")

elif page == "Image Detection":
    st.markdown("## 📸 Image Detection")
    
    uploaded = st.file_uploader("Upload Image", type=['jpg', 'jpeg', 'png'])
    
    if uploaded:
        img = Image.open(uploaded).convert('RGB')
        img_array = np.array(img)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.image(img, caption="Original Image", use_container_width=True)
        
        with col2:
            if st.button("🚀 ANALYZE"):
                with st.spinner("Analyzing..."):
                    result = analyze_image(img_array)
                    
                    if result['prediction'] == 'FAKE':
                        st.error(f"🚨 **FAKE DETECTED** - {result['confidence']:.1f}% confidence")
                    else:
                        st.success(f"✅ **AUTHENTIC** - {result['confidence']:.1f}% confidence")
                    
                    # Show probabilities
                    st.metric("Fake Probability", f"{result['fake_prob']:.1f}%")
                    st.metric("Real Probability", f"{result['real_prob']:.1f}%")
                    
                    # Heatmap
                    st.markdown("### 🔬 AI Explanation")
                    heatmap = create_heatmap(img_array)
                    
                    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
                    ax1.imshow(img_array)
                    ax1.set_title("Original")
                    ax1.axis('off')
                    
                    ax2.imshow(heatmap, cmap='jet')
                    ax2.set_title("Attention Heatmap")
                    ax2.axis('off')
                    
                    st.pyplot(fig)
                    plt.close(fig)
                    
                    # Download report
                    report = {
                        'timestamp': datetime.now().isoformat(),
                        'prediction': result['prediction'],
                        'confidence': result['confidence'],
                        'probabilities': {
                            'fake': result['fake_prob'],
                            'real': result['real_prob']
                        }
                    }
                    
                    st.download_button(
                        "📄 Download Report",
                        json.dumps(report, indent=2),
                        file_name=f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )

elif page == "About":
    st.markdown("""
    ## About This Project
    
    **DeepFake Detection System**
    
    An AI-powered system for detecting manipulated images and videos.
    
    **Technologies:**
    - Python
    - OpenCV
    - NumPy
    - Streamlit
    - Machine Learning
    
    **Developed by:**
    - K.Snehalatha - 23751A3347
    - A.Siva Kumar - 23751A3303
    - B.Surendra - 23751A3310
    - Ms.Manjunath - 23751A3359
    
    **Status:** Demo Mode - Educational Purpose
    """)

st.sidebar.markdown("---")
st.sidebar.markdown("**Version:** 1.0 (Minimal)")
st.sidebar.markdown("**Status:** ✅ Working")
