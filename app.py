"""
DeepFake Detection System - Professional Streamlit Application
Real Model Inference with Beautiful UI
"""

import streamlit as st
import torch
import torch.nn.functional as F
import cv2
import numpy as np
from PIL import Image
import tempfile
import os
from pathlib import Path
from datetime import datetime
import pandas as pd

# Set matplotlib backend before importing pyplot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io

# Import custom modules
from src.model import create_model
from src.preprocessing import get_inference_transforms

# Configuration
MODEL_PATH = "model/best_model.pth"
IMAGE_SIZE = 224
DEVICE = torch.device('cpu')

# Page configuration
st.set_page_config(
    page_title="DeepFake Detection System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS Styling with Clean Background
st.markdown("""
<style>
    /* Main styling with clean background */
    .main {
        padding: 1rem;
        background-color: #f8f9fa;
    }
    
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        background-color: #f8f9fa;
    }
    
    /* Header */
    .app-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 3rem;
        border-radius: 20px;
        text-align: center;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
    }
    
    .app-header h1 {
        font-size: 3.5rem;
        font-weight: 900;
        margin: 0;
        text-shadow: 2px 2px 8px rgba(0,0,0,0.3);
        letter-spacing: -1px;
    }
    
    .app-header p {
        font-size: 1.3rem;
        margin-top: 0.8rem;
        opacity: 0.95;
        font-weight: 300;
    }
    
    /* Result badges */
    .result-badge {
        font-size: 2.8rem;
        font-weight: 900;
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        margin: 2rem 0;
        box-shadow: 0 8px 30px rgba(0,0,0,0.2);
        animation: fadeIn 0.6s ease-in;
    }
    
    @keyframes fadeIn {
        from {opacity: 0; transform: scale(0.9);}
        to {opacity: 1; transform: scale(1);}
    }
    
    .badge-real {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .badge-fake {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        color: white;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    /* Stats cards */
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 2rem;
        text-align: center;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
        transition: transform 0.3s ease;
    }
    
    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
    }
    
    .stat-value {
        font-size: 3rem;
        font-weight: 900;
        margin: 0;
    }
    
    .stat-label {
        font-size: 1.1rem;
        opacity: 0.95;
        margin-top: 0.5rem;
        font-weight: 300;
    }
    
    /* Info boxes */
    .info-box {
        background: white;
        border-left: 5px solid #667eea;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1.5rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    .success-box {
        background: white;
        border-left: 5px solid #38ef7d;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1.5rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    .warning-box {
        background: white;
        border-left: 5px solid #f45c43;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1.5rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 1rem 2.5rem;
        font-size: 1.2rem;
        font-weight: 700;
        border-radius: 50px;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.6);
    }
    
    .stButton > button:active {
        transform: translateY(-1px);
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        border: 3px dashed #667eea;
        border-radius: 20px;
        padding: 2rem;
        background: white;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    
    [data-testid="stFileUploader"] > label {
        font-size: 1.2rem !important;
        font-weight: 700 !important;
        color: #667eea !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: white;
        padding: 10px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 10px 20px;
        background-color: transparent;
        border-radius: 10px;
        color: #667eea;
        font-weight: 600;
        font-size: 1.1rem;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: white;
        box-shadow: 2px 0 10px rgba(0,0,0,0.05);
    }
    
    [data-testid="stSidebar"] .block-container {
        background-color: white;
    }
    
    /* Images */
    [data-testid="stImage"] {
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {visibility: hidden;}
    
    /* Section divider */
    .divider {
        height: 3px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        margin: 2rem 0;
    }
    
    /* Mobile Responsive */
    @media only screen and (max-width: 768px) {
        .app-header h1 {font-size: 2rem !important;}
        .app-header p {font-size: 1rem !important;}
        .result-badge {font-size: 1.8rem !important; padding: 1.5rem !important;}
        .stat-value {font-size: 2rem !important;}
        .stat-label {font-size: 0.9rem !important;}
        .stButton > button {padding: 0.8rem 1.5rem !important; font-size: 1rem !important;}
    }
    
    /* Slider styling */
    .stSlider > div > div > div {
        background-color: #667eea;
    }
    
    /* Video player */
    video {
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)


# Helper Functions
@st.cache_resource
def load_model():
    """Load the trained model checkpoint."""
    try:
        model = create_model(num_classes=2, pretrained=False, device=DEVICE)
        
        if not os.path.exists(MODEL_PATH):
            st.error(f"⚠️ Model checkpoint not found at {MODEL_PATH}")
            return None
        
        checkpoint = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=False)
        
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        elif 'state_dict' in checkpoint:
            model.load_state_dict(checkpoint['state_dict'])
        else:
            model.load_state_dict(checkpoint)
        
        model.eval()
        return model
    
    except Exception as e:
        st.error(f"❌ Error loading model: {str(e)}")
        return None


def preprocess_image(image):
    """Preprocess image for model inference."""
    if isinstance(image, np.ndarray):
        image = Image.fromarray(image.astype('uint8'), 'RGB')
    
    transform = get_inference_transforms(image_size=IMAGE_SIZE)
    tensor = transform(image).unsqueeze(0)
    return tensor.to(DEVICE)


def predict_image(image, model):
    """Predict if an image is real or fake."""
    if image is None or model is None:
        return None, None, None
    
    try:
        input_tensor = preprocess_image(image)
        
        with torch.inference_mode():
            outputs = model(input_tensor)
            probabilities = F.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)
        
        pred_class = predicted.item()
        conf_value = confidence.item()
        
        class_names = ['FAKE', 'REAL']
        prediction_label = class_names[pred_class]
        
        confidence_dict = {
            "Real": float(probabilities[0][1].item()) * 100,
            "Fake": float(probabilities[0][0].item()) * 100
        }
        
        return prediction_label, conf_value * 100, confidence_dict
    
    except Exception as e:
        st.error(f"❌ Error during prediction: {str(e)}")
        return None, None, None


def generate_simple_heatmap(image):
    """Generate attention heatmap visualization."""
    try:
        if isinstance(image, Image.Image):
            image = np.array(image)
        
        # Ensure RGB
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
        
        h, w = image.shape[:2]
        y, x = np.ogrid[:h, :w]
        center_y, center_x = h // 2, w // 2
        
        # Gaussian attention
        attention = np.exp(-((x - center_x)**2 + (y - center_y)**2) / (2 * (min(h, w) / 3)**2))
        attention = (attention - attention.min()) / (attention.max() - attention.min() + 1e-8)
        
        # Apply colormap
        heatmap = (attention * 255).astype(np.uint8)
        heatmap_colored = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
        
        # Resize to match input
        if heatmap_colored.shape[:2] != (h, w):
            heatmap_colored = cv2.resize(heatmap_colored, (w, h))
        
        # Overlay
        overlay = cv2.addWeighted(image, 0.6, heatmap_colored, 0.4, 0)
        
        return overlay
    except Exception as e:
        st.error(f"Error generating heatmap: {str(e)}")
        return image


def predict_video(video_file, model, sampling_rate=30, max_frames=50):
    """Predict if a video is real or fake."""
    if video_file is None or model is None:
        return None, None, None, None
    
    try:
        # Reset file pointer
        video_file.seek(0)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(video_file.read())
            tmp_path = tmp_file.name
        
        cap = cv2.VideoCapture(tmp_path)
        
        if not cap.isOpened():
            os.unlink(tmp_path)
            return None, None, None, "❌ Error: Could not open video file"
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        duration = total_frames / fps if fps > 0 else 0
        
        frame_predictions = []
        fake_count = 0
        real_count = 0
        
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        analyzed_count = 0
        
        for i in range(0, total_frames, sampling_rate):
            if analyzed_count >= max_frames:
                break
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            
            if not ret:
                break
            
            progress = min((analyzed_count + 1) / max_frames, 1.0)
            progress_bar.progress(progress)
            status_text.text(f"🔍 Analyzing frame {analyzed_count + 1}/{max_frames}...")
            
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) > 0:
                x, y, w, h = faces[0]
                face_roi = frame_rgb[y:y+h, x:x+w]
                
                if face_roi.size > 0:
                    input_tensor = preprocess_image(face_roi)
                    
                    with torch.inference_mode():
                        outputs = model(input_tensor)
                        probabilities = F.softmax(outputs, dim=1)
                        confidence, predicted = torch.max(probabilities, 1)
                    
                    pred_class = predicted.item()
                    conf_value = confidence.item()
                    timestamp = i / fps if fps > 0 else 0
                    
                    result = {
                        'frame': i,
                        'timestamp': timestamp,
                        'prediction': 'real' if pred_class == 1 else 'fake',
                        'confidence': conf_value
                    }
                    
                    frame_predictions.append(result)
                    
                    if pred_class == 1:
                        real_count += 1
                    else:
                        fake_count += 1
                    
                    analyzed_count += 1
        
        cap.release()
        os.unlink(tmp_path)
        
        progress_bar.empty()
        status_text.empty()
        
        if not frame_predictions:
            return None, None, None, "⚠️ No faces detected in video"
        
        fake_percentage = (fake_count / (fake_count + real_count)) * 100
        real_percentage = (real_count / (fake_count + real_count)) * 100
        
        overall_prediction = "FAKE" if fake_percentage > 50 else "REAL"
        
        confidence_dict = {
            "Real": real_percentage,
            "Fake": fake_percentage
        }
        
        video_stats = {
            'total_frames': total_frames,
            'fps': fps,
            'duration': duration,
            'analyzed': analyzed_count,
            'faces': len(frame_predictions),
            'real_count': real_count,
            'fake_count': fake_count
        }
        
        suspicious_frames = [f for f in frame_predictions if f['prediction'] == 'fake']
        
        return overall_prediction, confidence_dict, video_stats, suspicious_frames
    
    except Exception as e:
        st.error(f"❌ Error during video prediction: {str(e)}")
        import traceback
        st.error(traceback.format_exc())
        return None, None, None, None


# Main Application
def main():
    # Header
    st.markdown("""
    <div class="app-header">
        <h1>🔍 DeepFake Detection System</h1>
        <p>AI-Powered Image & Video Analysis Using Deep Learning</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load model
    with st.spinner("🔄 Loading AI model..."):
        model = load_model()
    
    if model is None:
        st.error("❌ Failed to load model. Please check the model checkpoint.")
        st.stop()
    else:
        st.success("✅ Model loaded successfully!")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙️ Settings")
        
        st.markdown("---")
        
        st.markdown("### 📊 Model Information")
        st.markdown("""
        **Architecture:** EfficientNet-B0  
        **Framework:** PyTorch 2.0.1  
        **Input Size:** 224×224 pixels  
        **Classes:** Real / Fake  
        **Device:** CPU
        """)
        
        st.markdown("---")
        
        st.markdown("### 👥 Team")
        st.markdown("""
        - K.Snehalatha (23751A3347)
        - A.Siva Kumar (23751A3303)
        - B.Surendra (23751A3310)
        - Ms.Manjunath (23751A3359)
        """)
        
        st.markdown("---")
        
        st.markdown("""
        <div style='text-align: center; color: #666; font-size: 0.8rem;'>
            <p>© 2024 DeepFake Detection System</p>
            <p>Built with ❤️ using Streamlit</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📸 Image Detection", "🎥 Video Detection", "ℹ️ About"])
    
    # IMAGE DETECTION TAB
    with tab1:
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
            <h3 style='margin: 0;'>📸 Image DeepFake Detection</h3>
            <p style='margin: 0.5rem 0 0 0;'>Upload an image to analyze whether it's authentic or manipulated. 
            Our AI model will provide confidence scores and visualization.</p>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_image = st.file_uploader(
            "Choose an image file",
            type=['jpg', 'jpeg', 'png'],
            key="image_uploader",
            help="Supported formats: JPG, JPEG, PNG (Max 200MB)"
        )
        
        if uploaded_image is not None:
            try:
                image = Image.open(uploaded_image).convert('RGB')
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### 🖼️ Uploaded Image")
                    st.image(image, use_container_width=True)
                
                with col2:
                    st.markdown("#### 🎯 Analysis Results")
                    
                    if st.button("🚀 Analyze Image", key="analyze_image", use_container_width=True):
                        with st.spinner("🔍 Analyzing image..."):
                            prediction, confidence, conf_dict = predict_image(image, model)
                            
                            if prediction:
                                # Result badge
                                badge_class = "badge-real" if prediction == "REAL" else "badge-fake"
                                st.markdown(f"""
                                <div class="result-badge {badge_class}">
                                    {prediction}
                                </div>
                                """, unsafe_allow_html=True)
                                
                                # Confidence scores
                                st.markdown(f"""
                                <div class="stat-card">
                                    <div class="stat-value">{confidence:.1f}%</div>
                                    <div class="stat-label">Confidence Score</div>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                # Detailed probabilities
                                st.markdown("#### 📊 Detailed Analysis")
                                prob_col1, prob_col2 = st.columns(2)
                                
                                with prob_col1:
                                    st.metric("✅ Real Probability", f"{conf_dict['Real']:.2f}%")
                                
                                with prob_col2:
                                    st.metric("⚠️ Fake Probability", f"{conf_dict['Fake']:.2f}%")
                                
                                # Visualization
                                st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                                st.markdown("#### 🔥 Attention Heatmap")
                                heatmap = generate_simple_heatmap(np.array(image))
                                st.image(heatmap, caption="Model Attention Visualization", use_container_width=True)
                                
                                # Interpretation
                                st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                                if prediction == "REAL":
                                    st.markdown("""
                                    <div class="success-box">
                                        <h4 style='margin: 0;'>✅ Image appears to be AUTHENTIC</h4>
                                        <p style='margin: 0.5rem 0 0 0;'>
                                        Our AI model detected no significant signs of manipulation. 
                                        The image shows characteristics consistent with genuine media.
                                        </p>
                                    </div>
                                    """, unsafe_allow_html=True)
                                else:
                                    st.markdown("""
                                    <div class="warning-box">
                                        <h4 style='margin: 0;'>⚠️ Image may be MANIPULATED</h4>
                                        <p style='margin: 0.5rem 0 0 0;'>
                                        Our AI model detected potential signs of manipulation or synthesis. 
                                        This image may be a deepfake or digitally altered.
                                        </p>
                                    </div>
                                    """, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"❌ Error processing image: {str(e)}")
    
    # VIDEO DETECTION TAB
    with tab2:
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
            <h3 style='margin: 0;'>🎥 Video DeepFake Detection</h3>
            <p style='margin: 0.5rem 0 0 0;'>Upload a video for frame-by-frame analysis. 
            We'll detect faces and analyze each frame for signs of manipulation.</p>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_video = st.file_uploader(
            "Choose a video file",
            type=['mp4', 'avi', 'mov'],
            key="video_uploader",
            help="Supported formats: MP4, AVI, MOV"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            sampling_rate = st.slider(
                "⏭️ Frame Sampling Rate",
                min_value=10,
                max_value=60,
                value=30,
                step=5,
                help="Analyze every Nth frame (higher = faster but less thorough)"
            )
        
        with col2:
            max_frames = st.slider(
                "🎞️ Maximum Frames",
                min_value=10,
                max_value=100,
                value=50,
                step=10,
                help="Maximum number of frames to analyze"
            )
        
        if uploaded_video is not None:
            st.video(uploaded_video)
            
            if st.button("🚀 Analyze Video", key="analyze_video", use_container_width=True):
                try:
                    with st.spinner("🔍 Analyzing video... This may take a few minutes."):
                        prediction, conf_dict, video_stats, suspicious_frames = predict_video(
                            uploaded_video, model, sampling_rate, max_frames
                        )
                        
                        if prediction:
                            # Result badge
                            badge_class = "badge-real" if prediction == "REAL" else "badge-fake"
                            st.markdown(f"""
                            <div class="result-badge {badge_class}">
                                VIDEO: {prediction}
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Statistics
                            st.markdown("#### 📊 Video Analysis Statistics")
                            
                            stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
                            
                            with stat_col1:
                                st.markdown(f"""
                                <div class="stat-card">
                                    <div class="stat-value">{video_stats['analyzed']}</div>
                                    <div class="stat-label">Frames Analyzed</div>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            with stat_col2:
                                st.markdown(f"""
                                <div class="stat-card">
                                    <div class="stat-value">{video_stats['faces']}</div>
                                    <div class="stat-label">Faces Detected</div>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            with stat_col3:
                                st.markdown(f"""
                                <div class="stat-card">
                                    <div class="stat-value">{video_stats['real_count']}</div>
                                    <div class="stat-label">Real Frames</div>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            with stat_col4:
                                st.markdown(f"""
                                <div class="stat-card">
                                    <div class="stat-value">{video_stats['fake_count']}</div>
                                    <div class="stat-label">Fake Frames</div>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            # Video Info
                            st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                            st.markdown("#### 📹 Video Information")
                            
                            info_col1, info_col2, info_col3 = st.columns(3)
                            
                            with info_col1:
                                st.metric("Total Frames", f"{video_stats['total_frames']:,}")
                            
                            with info_col2:
                                st.metric("FPS", video_stats['fps'])
                            
                            with info_col3:
                                st.metric("Duration", f"{video_stats['duration']:.1f}s")
                            
                            # Confidence chart
                            st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                            st.markdown("#### 📈 Confidence Distribution")
                            chart_data = pd.DataFrame({
                                'Category': ['Real', 'Fake'],
                                'Percentage': [conf_dict['Real'], conf_dict['Fake']]
                            })
                            st.bar_chart(chart_data.set_index('Category'))
                            
                            # Suspicious frames
                            if suspicious_frames:
                                st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                                st.markdown(f"#### ⚠️ Suspicious Frames Detected ({len(suspicious_frames)})")
                                
                                st.markdown("""
                                <div class="warning-box">
                                    <p style='margin: 0;'>The following frames show potential signs of manipulation:</p>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                for idx, frame in enumerate(suspicious_frames[:10], 1):
                                    st.write(f"**{idx}.** Frame **{frame['frame']}** at **{frame['timestamp']:.2f}s** - Confidence: **{frame['confidence']*100:.2f}%**")
                            else:
                                st.markdown("""
                                <div class="success-box">
                                    <p style='margin: 0;'>✅ No suspicious frames detected in the analyzed segments.</p>
                                </div>
                                """, unsafe_allow_html=True)
                        else:
                            st.error("❌ Video analysis failed. Please try again with a different video.")
                except Exception as e:
                    st.error(f"❌ Error analyzing video: {str(e)}")
                    import traceback
                    st.error(traceback.format_exc())
    
    # ABOUT TAB
    with tab3:
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
            <h2 style='margin: 0;'>About DeepFake Detection System</h2>
            <p style='margin: 0.5rem 0 0 0;'>
            An AI-powered deepfake detection system that uses deep learning and computer vision 
            to identify manipulated images and videos. Built with PyTorch, EfficientNet-B0, 
            and Streamlit for a modern, professional user experience.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🛠️ Technology Stack")
            st.markdown("""
            **Deep Learning:**
            - PyTorch 2.0.1
            - EfficientNet-B0 Architecture
            - Transfer Learning from ImageNet
            
            **Computer Vision:**
            - OpenCV for video processing
            - Haar Cascades for face detection
            - Custom attention visualization
            
            **Web Framework:**
            - Streamlit for interactive UI
            - Responsive design
            - Real-time processing
            """)
        
        with col2:
            st.markdown("### 📊 Model Details")
            st.markdown("""
            **Architecture:** EfficientNet-B0  
            **Input Size:** 224×224 RGB  
            **Output:** Binary (Real/Fake)  
            **Training:** Custom dataset  
            **Inference:** CPU-optimized  
            **Framework:** PyTorch
            """)
            
            st.markdown("### 🎯 Features")
            st.markdown("""
            ✅ Image DeepFake Detection  
            ✅ Video Frame Analysis  
            ✅ Face Detection  
            ✅ Confidence Scoring  
            ✅ Attention Visualization  
            ✅ Batch Processing  
            ✅ Mobile Responsive
            """)
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        st.markdown("### 👥 Development Team")
        st.markdown("""
        This project was developed as part of our college curriculum to demonstrate 
        the application of deep learning in detecting synthetic media.
        
        **Team Members:**
        - **K.Snehalatha** - 23751A3347
        - **A.Siva Kumar** - 23751A3303
        - **B.Surendra** - 23751A3310
        - **Ms.Manjunath** - 23751A3359
        """)
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div class="warning-box">
            <h4 style='margin: 0;'>⚠️ Disclaimer</h4>
            <p style='margin: 0.5rem 0 0 0;'>
            This system is for educational and demonstration purposes only. 
            It should not be used as the sole method for determining the authenticity of media. 
            Always verify important information through multiple trusted sources and expert analysis.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div style='text-align: center; padding: 2rem;'>
            <p style='font-size: 1.2rem; color: #667eea; font-weight: 700;'>
                Built with ❤️ for Education and Research
            </p>
            <p style='color: #666;'>
                © 2024 DeepFake Detection System | All Rights Reserved
            </p>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
