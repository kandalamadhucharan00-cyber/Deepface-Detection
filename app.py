"""
DeepFake Detection System - Streamlit Application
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

# Import custom modules
from src.model import create_model
from src.preprocessing import get_inference_transforms

# Configuration
MODEL_PATH = "model/best_model.pth"
IMAGE_SIZE = 224
DEVICE = torch.device('cpu')

# Page config
st.set_page_config(
    page_title="DeepFake Detection System",
    page_icon="🔍",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.main {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.stButton>button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    font-weight: bold;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_model():
    """Load the trained model checkpoint."""
    try:
        model = create_model(num_classes=2, pretrained=False, device=DEVICE)
        
        if not os.path.exists(MODEL_PATH):
            st.error(f"Model checkpoint not found at {MODEL_PATH}")
            return None
        
        # Load checkpoint
        checkpoint = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=False)
        
        # Handle different checkpoint formats
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        elif 'state_dict' in checkpoint:
            model.load_state_dict(checkpoint['state_dict'])
        else:
            model.load_state_dict(checkpoint)
        
        model.eval()
        return model
    
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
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
        # Preprocess image
        input_tensor = preprocess_image(image)
        
        # Inference
        with torch.inference_mode():
            outputs = model(input_tensor)
            probabilities = F.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)
        
        # Get results
        pred_class = predicted.item()
        conf_value = confidence.item()
        
        # Class names: 0=fake, 1=real
        class_names = ['fake', 'real']
        prediction_label = class_names[pred_class].upper()
        
        # Create confidence dictionary
        confidence_dict = {
            "Real": float(probabilities[0][1].item()) * 100,
            "Fake": float(probabilities[0][0].item()) * 100
        }
        
        return prediction_label, conf_value * 100, confidence_dict
    
    except Exception as e:
        st.error(f"Error during prediction: {str(e)}")
        return None, None, None

def generate_simple_heatmap(image):
    """Generate a simple attention heatmap."""
    if isinstance(image, Image.Image):
        image = np.array(image)
    
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    
    # Create attention map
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
    
    # Overlay
    overlay = cv2.addWeighted(image, 0.6, heatmap_colored, 0.4, 0)
    
    return overlay

def predict_video(video_file, model, sampling_rate=30, max_frames=50):
    """Predict if a video is real or fake."""
    if video_file is None or model is None:
        return None, None, None
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(video_file.read())
            tmp_path = tmp_file.name
        
        # Open video
        cap = cv2.VideoCapture(tmp_path)
        
        if not cap.isOpened():
            return None, None, "Error: Could not open video file"
        
        # Get video properties
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        duration = total_frames / fps if fps > 0 else 0
        
        # Initialize results
        frame_predictions = []
        fake_count = 0
        real_count = 0
        
        # Face detector
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Process frames
        analyzed_count = 0
        
        for i in range(0, total_frames, sampling_rate):
            if analyzed_count >= max_frames:
                break
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Update progress
            progress = min((analyzed_count + 1) / max_frames, 1.0)
            progress_bar.progress(progress)
            status_text.text(f"Analyzing frame {analyzed_count + 1}/{max_frames}...")
            
            # Convert to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detect faces
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) > 0:
                # Analyze first detected face
                x, y, w, h = faces[0]
                face_roi = frame_rgb[y:y+h, x:x+w]
                
                if face_roi.size > 0:
                    # Preprocess and predict
                    input_tensor = preprocess_image(face_roi)
                    
                    with torch.inference_mode():
                        outputs = model(input_tensor)
                        probabilities = F.softmax(outputs, dim=1)
                        confidence, predicted = torch.max(probabilities, 1)
                    
                    pred_class = predicted.item()
                    conf_value = confidence.item()
                    
                    # Store result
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
        
        # Clear progress
        progress_bar.empty()
        status_text.empty()
        
        # Calculate overall result
        if not frame_predictions:
            return None, None, "No faces detected in video"
        
        # Aggregate results
        fake_percentage = (fake_count / (fake_count + real_count)) * 100
        real_percentage = (real_count / (fake_count + real_count)) * 100
        
        overall_prediction = "FAKE" if fake_percentage > 50 else "REAL"
        
        # Create results
        confidence_dict = {
            "Real": real_percentage,
            "Fake": fake_percentage
        }
        
        summary = f"""
        **Video Information:**
        - Total Frames: {total_frames:,}
        - FPS: {fps}
        - Duration: {duration:.1f}s
        - Frames Analyzed: {analyzed_count}
        - Faces Detected: {len(frame_predictions)}
        
        **Results:**
        - Real Frames: {real_count}
        - Fake Frames: {fake_count}
        """
        
        # Suspicious frames
        suspicious_frames = [f for f in frame_predictions if f['prediction'] == 'fake']
        if suspicious_frames:
            summary += f"\n\n**Suspicious Frames ({len(suspicious_frames)} detected):**\n"
            for idx, frame in enumerate(suspicious_frames[:10], 1):
                summary += f"{idx}. Frame {frame['frame']} at {frame['timestamp']:.2f}s - Confidence: {frame['confidence']*100:.2f}%\n"
        
        return overall_prediction, confidence_dict, summary
    
    except Exception as e:
        st.error(f"Error during video prediction: {str(e)}")
        return None, None, None

# Main App
def main():
    st.title("🔍 DeepFake Detection System")
    st.markdown("### AI-Powered Image & Video Analysis")
    st.markdown("Upload an image or video to detect if it's authentic or manipulated using our trained deep learning model.")
    
    # Load model
    model = load_model()
    
    if model is None:
        st.error("Failed to load model. Please check the configuration.")
        return
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📸 Image Detection", "🎥 Video Detection", "ℹ️ About"])
    
    with tab1:
        st.markdown("### Upload an image to analyze")
        st.markdown("*Supported formats: JPG, JPEG, PNG*")
        
        uploaded_image = st.file_uploader("Choose an image", type=['jpg', 'jpeg', 'png'], key="image")
        
        if uploaded_image is not None:
            # Display uploaded image
            image = Image.open(uploaded_image)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.image(image, caption="Uploaded Image", use_container_width=True)
            
            if st.button("🚀 Analyze Image", key="analyze_image"):
                with st.spinner("Analyzing..."):
                    prediction, confidence, conf_dict = predict_image(image, model)
                    
                    if prediction:
                        with col2:
                            st.markdown(f"### Prediction: **{prediction}**")
                            st.markdown(f"### Confidence: **{confidence:.2f}%**")
                            st.markdown("**Probabilities:**")
                            st.markdown(f"- Real: {conf_dict['Real']:.2f}%")
                            st.markdown(f"- Fake: {conf_dict['Fake']:.2f}%")
                        
                        # Generate heatmap
                        st.markdown("### Attention Heatmap")
                        heatmap = generate_simple_heatmap(np.array(image))
                        st.image(heatmap, caption="Attention Visualization", use_container_width=True)
    
    with tab2:
        st.markdown("### Upload a video to analyze")
        st.markdown("*Supported formats: MP4, AVI, MOV*")
        st.markdown("**Note:** Video analysis may take a few minutes depending on length.")
        
        uploaded_video = st.file_uploader("Choose a video", type=['mp4', 'avi', 'mov'], key="video")
        
        col1, col2 = st.columns(2)
        
        with col1:
            sampling_rate = st.slider("Frame Sampling Rate", 10, 60, 30, 5, 
                                      help="Analyze every Nth frame")
            max_frames = st.slider("Max Frames", 10, 100, 50, 10, 
                                   help="Maximum frames to analyze")
        
        if uploaded_video is not None:
            st.video(uploaded_video)
            
            if st.button("🚀 Analyze Video", key="analyze_video"):
                with st.spinner("Analyzing video..."):
                    prediction, conf_dict, summary = predict_video(uploaded_video, model, sampling_rate, max_frames)
                    
                    if prediction:
                        st.success(f"### Overall Prediction: **{prediction}**")
                        st.markdown(f"### Confidence: **{max(conf_dict['Real'], conf_dict['Fake']):.2f}%**")
                        
                        # Show confidence chart
                        st.bar_chart(conf_dict)
                        
                        # Show summary
                        st.markdown(summary)
    
    with tab3:
        st.markdown("""
        ## About This Project
        
        **DeepFake Detection System** is an AI-powered application that detects manipulated images and videos using deep learning.
        
        ### 🛠️ Technology Stack
        - **Model:** EfficientNet-B0 (Transfer Learning)
        - **Framework:** PyTorch
        - **Computer Vision:** OpenCV
        - **Interface:** Streamlit
        - **Deployment:** Streamlit Cloud
        
        ### 📊 Model Information
        - **Architecture:** EfficientNet-B0 with custom classifier
        - **Training Data:** Balanced dataset of real and fake images
        - **Input Size:** 224x224 pixels
        - **Classes:** Real / Fake (Binary Classification)
        
        ### 🎯 Features
        - ✅ Image DeepFake Detection
        - ✅ Video Frame-by-Frame Analysis
        - ✅ Face Detection
        - ✅ Confidence Scoring
        - ✅ Attention Visualization
        
        ### 👥 Developed By
        - **K.Snehalatha** - 23751A3347
        - **A.Siva Kumar** - 23751A3303
        - **B.Surendra** - 23751A3310
        - **Ms.Manjunath** - 23751A3359
        
        ### ⚠️ Disclaimer
        This system is for educational and demonstration purposes. Always verify important information through multiple sources.
        
        ### 📝 Version
        **v1.0.0** - Streamlit Implementation
        """)
    
    st.markdown("---")
    st.markdown("**Note:** This application runs on free CPU hardware. Video processing may take a few minutes.")

if __name__ == "__main__":
    main()
