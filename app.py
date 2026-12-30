"""
DeepFake Detection System - Main Application
Professional Multi-Page Dashboard for AI-Powered Media Analysis
"""

import streamlit as st
import torch
from pathlib import Path

# Import utilities
from utils.session_state import initialize_session_state, get_statistics
from components.styles import apply_custom_css, create_metric_card, create_divider
from src.model import create_model

# Configuration
MODEL_PATH = "model/best_model.pth"
DEVICE = torch.device('cpu')

# Page configuration
st.set_page_config(
    page_title="DeepFake Detection System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "DeepFake Detection System - AI-Powered Media Authenticity Analysis"
    }
)

# Apply custom styling
apply_custom_css()

# Initialize session state
initialize_session_state()


@st.cache_resource
def load_model():
    """Load the trained model checkpoint (cached)"""
    try:
        model = create_model(num_classes=2, pretrained=False, device=DEVICE)
        
        if not Path(MODEL_PATH).exists():
            return None, f"Model checkpoint not found at {MODEL_PATH}"
        
        checkpoint = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=False)
        
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        elif 'state_dict' in checkpoint:
            model.load_state_dict(checkpoint['state_dict'])
        else:
            model.load_state_dict(checkpoint)
        
        model.eval()
        st.session_state.model_loaded = True
        return model, None
    
    except Exception as e:
        return None, f"Error loading model: {str(e)}"


def main():
    """Main Dashboard Page"""
    
    # Header
    st.markdown("""
    <div class="app-header">
        <h1>🔍 DEEPFAKE DETECTION SYSTEM</h1>
        <p>AI-Powered Image and Video Authenticity Analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load model
    model, error = load_model()
    
    if error:
        st.error(f"⚠️ {error}")
        st.warning("The application requires a trained model to function. Please ensure the model checkpoint is available.")
        st.stop()
    else:
        st.success("✅ AI Model Loaded Successfully")
    
    # Welcome Section
    st.markdown("## Welcome to the DeepFake Detection Dashboard")
    
    st.markdown("""
    <div class="info-box">
        <p style='margin: 0; font-size: 1.1rem; color: #e1e8ed;'>
            This professional AI-powered system uses deep learning to detect manipulated images and videos. 
            Upload your media files to analyze their authenticity with state-of-the-art computer vision technology.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(create_divider(), unsafe_allow_html=True)
    
    # Statistics Section
    stats = get_statistics()
    
    st.markdown("### 📊 Detection Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(
            create_metric_card(stats['total_detections'], "Total Analyses", "🔍"),
            unsafe_allow_html=True
        )
    
    with col2:
        st.markdown(
            create_metric_card(stats['image_count'], "Images Analyzed", "📸"),
            unsafe_allow_html=True
        )
    
    with col3:
        st.markdown(
            create_metric_card(stats['video_count'], "Videos Analyzed", "🎥"),
            unsafe_allow_html=True
        )
    
    with col4:
        fake_percentage = (stats['deepfake_count'] / stats['total_detections'] * 100) if stats['total_detections'] > 0 else 0
        st.markdown(
            create_metric_card(f"{fake_percentage:.1f}%", "Fake Detected", "⚠️"),
            unsafe_allow_html=True
        )
    
    st.markdown(create_divider(), unsafe_allow_html=True)
    
    # Detection Distribution
    if stats['total_detections'] > 0:
        st.markdown("### 📈 Detection Distribution")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Real vs Fake Chart
            import pandas as pd
            chart_data = pd.DataFrame({
                'Category': ['REAL', 'FAKE'],
                'Count': [stats['real_count'], stats['deepfake_count']]
            })
            st.bar_chart(chart_data.set_index('Category'))
        
        with col2:
            # Image vs Video Chart
            media_data = pd.DataFrame({
                'Type': ['Images', 'Videos'],
                'Count': [stats['image_count'], stats['video_count']]
            })
            st.bar_chart(media_data.set_index('Type'))
        
        st.markdown(create_divider(), unsafe_allow_html=True)
    
    # Quick Actions
    st.markdown("### 🚀 Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card" style="text-align: center;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📸</div>
            <h3 style="color: #e1e8ed;">Image Detection</h3>
            <p style="color: #8899a6; margin: 1rem 0;">Analyze images for deepfake manipulation</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Analyze Image", key="nav_image", use_container_width=True):
            st.switch_page("pages/2_Image_Detection.py")
    
    with col2:
        st.markdown("""
        <div class="metric-card" style="text-align: center;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🎥</div>
            <h3 style="color: #e1e8ed;">Video Detection</h3>
            <p style="color: #8899a6; margin: 1rem 0;">Analyze videos frame-by-frame</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Analyze Video", key="nav_video", use_container_width=True):
            st.switch_page("pages/3_Video_Detection.py")
    
    with col3:
        st.markdown("""
        <div class="metric-card" style="text-align: center;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📜</div>
            <h3 style="color: #e1e8ed;">Detection History</h3>
            <p style="color: #8899a6; margin: 1rem 0;">View past analysis results</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("View History", key="nav_history", use_container_width=True):
            st.switch_page("pages/4_Detection_History.py")
    
    st.markdown(create_divider(), unsafe_allow_html=True)
    
    # Model Information
    st.markdown("### 🤖 AI Model Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="info-box">
            <h4 style="color: #667eea; margin-top: 0;">Model Architecture</h4>
            <p style="margin: 0; color: #e1e8ed;"><b>Base Model:</b> EfficientNet-B0</p>
            <p style="margin: 0; color: #e1e8ed;"><b>Framework:</b> PyTorch 2.0.1</p>
            <p style="margin: 0; color: #e1e8ed;"><b>Input Size:</b> 224 × 224 pixels</p>
            <p style="margin: 0; color: #e1e8ed;"><b>Output:</b> Binary Classification (Real/Fake)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="info-box">
            <h4 style="color: #667eea; margin-top: 0;">Deployment Information</h4>
            <p style="margin: 0; color: #e1e8ed;"><b>Inference Device:</b> CPU</p>
            <p style="margin: 0; color: #e1e8ed;"><b>Optimization:</b> torch.inference_mode()</p>
            <p style="margin: 0; color: #e1e8ed;"><b>Face Detection:</b> Haar Cascades (OpenCV)</p>
            <p style="margin: 0; color: #e1e8ed;"><b>Platform:</b> Streamlit Community Cloud</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown(create_divider(), unsafe_allow_html=True)
    
    # Recent Activity
    if stats['total_detections'] > 0:
        st.markdown("### 🕐 Recent Detection Activity")
        
        from utils.session_state import get_detection_history
        history = get_detection_history()
        
        if history:
            # Show last 5 detections
            recent = history[-5:][::-1]  # Last 5, reversed
            
            for record in recent:
                prediction_color = "#38ef7d" if record['prediction'] == "REAL" else "#f45c43"
                icon = "✅" if record['prediction'] == "REAL" else "⚠️"
                
                st.markdown(f"""
                <div class="metric-card" style="margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <p style="margin: 0; color: #8899a6; font-size: 0.9rem;">{record['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}</p>
                            <p style="margin: 0.5rem 0 0 0; color: #e1e8ed; font-size: 1.1rem; font-weight: 600;">{record['filename']}</p>
                        </div>
                        <div style="text-align: right;">
                            <p style="margin: 0; color: {prediction_color}; font-size: 1.2rem; font-weight: 700;">{icon} {record['prediction']}</p>
                            <p style="margin: 0.5rem 0 0 0; color: #8899a6; font-size: 0.9rem;">{record['confidence']:.2f}% confidence</p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No recent activity. Start by analyzing an image or video!")
    else:
        st.markdown("""
        <div class="info-box">
            <h4 style="color: #667eea; margin-top: 0;">👋 Get Started</h4>
            <p style="margin: 0; color: #e1e8ed;">
                You haven't analyzed any media yet. Use the quick action buttons above to start detecting deepfakes!
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Footer
    st.markdown(create_divider(), unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align: center; color: #8899a6; padding: 2rem 0;'>
        <p style='margin: 0; font-size: 0.9rem;'>© 2024 DeepFake Detection System | AI-Powered Media Analysis</p>
        <p style='margin: 0.5rem 0 0 0; font-size: 0.85rem;'>Built with PyTorch, EfficientNet-B0, OpenCV & Streamlit</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
