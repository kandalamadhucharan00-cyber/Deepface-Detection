"""
DeepFake Detection System - Streamlit Web Application
"""

import streamlit as st
import torch
import numpy as np
import cv2
from PIL import Image
from pathlib import Path
import json
import sys
import time
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import io

# Add src to path
sys.path.append(str(Path(__file__).parent))

# Page configuration
st.set_page_config(
    page_title="DeepFake Detection System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #FF4B4B;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #FAFAFA;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #262730;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .real-badge {
        background-color: #00C851;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        font-size: 1.5rem;
    }
    .fake-badge {
        background-color: #FF4444;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        font-size: 1.5rem;
    }
    .unknown-badge {
        background-color: #FFBB33;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        font-size: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Project paths
PROJECT_ROOT = Path(__file__).parent
CHECKPOINT_PATH = PROJECT_ROOT / "checkpoints" / "best_model.pth"
RESULTS_PATH = PROJECT_ROOT / "training_results"
CLASS_NAMES = ['fake', 'real']  # Alphabetical order as used by ImageFolder


@st.cache_resource
def load_predictor():
    """Load the image predictor model."""
    if not CHECKPOINT_PATH.exists():
        return None
    
    try:
        device = get_device()
        predictor = ImagePredictor(
            checkpoint_path=CHECKPOINT_PATH,
            class_names=CLASS_NAMES,
            device=device
        )
        return predictor
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None


@st.cache_resource
def load_evaluation_results():
    """Load model evaluation results."""
    results_file = RESULTS_PATH / "evaluation_results.json"
    
    if not results_file.exists():
        return None
    
    try:
        with open(results_file, 'r') as f:
            return json.load(f)
    except Exception:
        return None


@st.cache_resource
def load_training_history():
    """Load training history."""
    history_file = RESULTS_PATH / "training_history.json"
    
    if not history_file.exists():
        return None
    
    try:
        with open(history_file, 'r') as f:
            return json.load(f)
    except Exception:
        return None


def home_page():
    """Home dashboard page."""
    st.markdown('<div class="main-header">🔍 DEEPFAKE DETECTION SYSTEM</div>', unsafe_allow_html=True)
    
    st.markdown("""
    ### Welcome to the AI-Powered DeepFake Detection System
    
    This application uses advanced deep learning to detect manipulated images and videos.
    Our system is built on EfficientNet-B0 architecture and provides explainable AI through Grad-CAM visualizations.
    """)
    
    # System status
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("🤖 Model Status", "Ready" if CHECKPOINT_PATH.exists() else "Not Trained")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        device = get_device()
        st.metric("⚙️ Device", str(device).upper())
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        eval_results = load_evaluation_results()
        accuracy = f"{eval_results['overall']['accuracy']:.2f}%" if eval_results else "N/A"
        st.metric("📊 Model Accuracy", accuracy)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Features
    st.markdown("### 🌟 Key Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### 📸 Image Detection
        - Upload any face image
        - Real-time deepfake classification
        - Confidence scores and probabilities
        - Grad-CAM heatmap visualization
        - Downloadable prediction reports
        """)
        
        st.markdown("""
        #### 🎥 Video Detection
        - Support for MP4, MOV, AVI formats
        - Frame-by-frame analysis
        - Face detection and tracking
        - Suspicious timestamp identification
        - Comprehensive analysis reports
        """)
    
    with col2:
        st.markdown("""
        #### 🔬 Explainable AI
        - Grad-CAM attention visualization
        - Understand model decision-making
        - Identify manipulated regions
        - Transparent and interpretable results
        """)
        
        st.markdown("""
        #### 📈 Performance Metrics
        - Detailed accuracy metrics
        - Confusion matrix visualization
        - Per-class performance analysis
        - Training history and curves
        """)
    
    # Dataset information
    st.markdown("### 📊 Dataset Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Image Dataset (8020 Split)**
        - Total: 10,000 images
        - Training: 8,000 (4,000 Real + 4,000 Fake)
        - Validation: 1,000 (500 Real + 500 Fake)
        - Testing: 1,000 (500 Real + 500 Fake)
        - Balanced classes
        """)
    
    with col2:
        st.markdown("""
        **Video Dataset**
        - Total: 400 videos
        - Real videos: 77 (19.25%)
        - Fake videos: 323 (80.75%)
        - Used for validation
        """)
    
    # Quick start guide
    st.markdown("### 🚀 Quick Start")
    st.markdown("""
    1. Navigate to **📸 Image Detection** to analyze images
    2. Navigate to **🎥 Video Detection** to analyze videos
    3. View **📈 Model Performance** for detailed metrics
    4. Check **ℹ️ About** for more information
    """)
    
    # Warning/Disclaimer
    st.warning("""
    ⚠️ **Important Notice**: This system is designed for educational and research purposes.
    While it achieves high accuracy on the test dataset, deepfake detection is an evolving field.
    Always verify critical information through multiple sources and human judgment.
    """)


def image_detection_page():
    """Image detection page."""
    st.markdown('<div class="main-header">📸 Image DeepFake Detection</div>', unsafe_allow_html=True)
    
    # Load predictor
    predictor = load_predictor()
    
    if predictor is None:
        st.error("⚠️ Model not found. Please train the model first.")
        st.info("""
        **Training Instructions:**
        1. Run the training script: `python scripts/train_image_model.py`
        2. Or use the Google Colab notebook for GPU training
        3. The trained model will be saved to `checkpoints/best_model.pth`
        """)
        return
    
    st.markdown("### Upload an Image")
    uploaded_file = st.file_uploader(
        "Choose an image file (JPG, JPEG, PNG)",
        type=['jpg', 'jpeg', 'png'],
        help="Upload a face image to detect if it's real or fake"
    )
    
    if uploaded_file is not None:
        # Display uploaded image
        image = Image.open(uploaded_file).convert('RGB')
        image_array = np.array(image)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Original Image")
            st.image(image, use_column_width=True)
        
        # Predict
        with st.spinner("🔍 Analyzing image..."):
            try:
                result = predictor.predict(image_array)
                
                # Display result
                with col2:
                    st.markdown("### Analysis Result")
                    
                    prediction = result['prediction'].upper()
                    confidence = result['confidence']
                    is_fake = result['is_fake']
                    
                    # Result badge
                    if is_fake:
                        st.markdown(f'<div class="fake-badge">🚨 FAKE</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="real-badge">✅ REAL</div>', unsafe_allow_html=True)
                    
                    st.markdown(f"### Confidence: {confidence:.2f}%")
                    
                    # Probabilities
                    st.markdown("### Class Probabilities")
                    for class_name, prob in result['probabilities'].items():
                        st.progress(prob / 100.0, text=f"{class_name.upper()}: {prob:.2f}%")
                
                # Grad-CAM Visualization
                st.markdown("### 🔬 Grad-CAM Explanation")
                st.markdown("*Heatmap showing which regions influenced the model's decision*")
                
                with st.spinner("Generating Grad-CAM..."):
                    try:
                        # Prepare image for Grad-CAM
                        from src.preprocessing import preprocess_image_from_array
                        image_tensor = preprocess_image_from_array(image_array).unsqueeze(0)
                        
                        # Create Grad-CAM
                        gradcam = GradCAM(predictor.get_model())
                        heatmap, overlaid = gradcam.generate_cam_for_image(
                            image_tensor,
                            image_array,
                            target_class=None,
                            alpha=0.4
                        )
                        
                        # Display Grad-CAM
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.markdown("**Original**")
                            st.image(image_array, use_column_width=True)
                        
                        with col2:
                            st.markdown("**Attention Heatmap**")
                            st.image(heatmap, use_column_width=True)
                        
                        with col3:
                            st.markdown("**Overlay**")
                            st.image(overlaid, use_column_width=True)
                        
                        st.info("""
                        **How to interpret Grad-CAM:**
                        - Red/warm colors: Regions that strongly influenced the prediction
                        - Blue/cool colors: Regions with minimal influence
                        - This helps understand what the model is focusing on
                        """)
                        
                    except Exception as e:
                        st.warning(f"Could not generate Grad-CAM: {e}")
                
                # Download report
                st.markdown("### 📥 Download Report")
                report = {
                    'prediction': prediction,
                    'confidence': confidence,
                    'is_fake': is_fake,
                    'probabilities': result['probabilities']
                }
                
                st.download_button(
                    label="Download JSON Report",
                    data=json.dumps(report, indent=4),
                    file_name="deepfake_detection_report.json",
                    mime="application/json"
                )
                
            except Exception as e:
                st.error(f"❌ Error during prediction: {e}")
    
    else:
        st.info("👆 Please upload an image to begin analysis")


def video_detection_page():
    """Video detection page."""
    st.markdown('<div class="main-header">🎥 Video DeepFake Detection</div>', unsafe_allow_html=True)
    
    # Load predictor
    predictor = load_predictor()
    
    if predictor is None:
        st.error("⚠️ Model not found. Please train the model first.")
        return
    
    st.markdown("### Upload a Video")
    uploaded_file = st.file_uploader(
        "Choose a video file (MP4, MOV, AVI)",
        type=['mp4', 'mov', 'avi'],
        help="Upload a video to detect deepfakes"
    )
    
    # Processing parameters
    with st.expander("⚙️ Advanced Settings"):
        sampling_rate = st.slider(
            "Frame Sampling Rate",
            min_value=10,
            max_value=60,
            value=30,
            help="Extract one frame every N frames (lower = more frames analyzed)"
        )
        
        max_frames = st.number_input(
            "Maximum Frames to Analyze",
            min_value=10,
            max_value=500,
            value=100,
            help="Limit the number of frames to process"
        )
    
    if uploaded_file is not None:
        # Save uploaded video temporarily
        temp_path = PROJECT_ROOT / "temp_video.mp4"
        with open(temp_path, 'wb') as f:
            f.write(uploaded_file.read())
        
        try:
            # Process video
            with st.spinner("🔍 Processing video... This may take a while."):
                processor = VideoProcessor(predictor, sampling_rate=sampling_rate)
                
                # Progress bar
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                result = processor.process_video(
                    temp_path,
                    max_frames=max_frames,
                    aggregate_method='majority'
                )
                
                progress_bar.progress(100)
                status_text.text("✅ Video processing complete!")
            
            # Display results
            st.markdown("## 📊 Analysis Results")
            
            # Overall prediction
            col1, col2, col3 = st.columns(3)
            
            with col1:
                prediction = result['overall_prediction']
                if prediction == "FAKE":
                    st.markdown('<div class="fake-badge">🚨 FAKE</div>', unsafe_allow_html=True)
                elif prediction == "REAL":
                    st.markdown('<div class="real-badge">✅ REAL</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="unknown-badge">❓ UNKNOWN</div>', unsafe_allow_html=True)
            
            with col2:
                confidence = result['overall_confidence']
                st.metric("Confidence", f"{confidence:.2f}%")
            
            with col3:
                frames_analyzed = result['statistics']['frames_with_faces']
                st.metric("Frames Analyzed", frames_analyzed)
            
            # Statistics
            st.markdown("### 📈 Processing Statistics")
            stats = result['statistics']
            
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Frames Processed", stats['total_frames_processed'])
            col2.metric("Frames with Faces", stats['frames_with_faces'])
            col3.metric("Total Faces Detected", stats['total_faces_detected'])
            col4.metric("Suspicious Frames", stats['suspicious_frame_count'])
            
            # Suspicious timestamps
            if result['suspicious_timestamps']:
                st.markdown("### ⚠️ Suspicious Timestamps")
                st.markdown("*Frames with high deepfake probability*")
                
                suspicious_df = pd.DataFrame(result['suspicious_timestamps'])
                suspicious_df['timestamp'] = suspicious_df['timestamp'].apply(lambda x: f"{x:.2f}s")
                suspicious_df['fake_probability'] = suspicious_df['fake_probability'].apply(lambda x: f"{x:.2f}%")
                
                st.dataframe(suspicious_df, use_container_width=True)
            
            # Frame-by-frame results
            with st.expander("📊 Detailed Frame Analysis"):
                frame_data = []
                for frame_result in result['frame_results']:
                    if frame_result['faces_detected'] > 0:
                        frame_data.append({
                            'Frame': frame_result['frame_number'],
                            'Timestamp (s)': f"{frame_result['timestamp']:.2f}",
                            'Faces': frame_result['faces_detected'],
                            'Fake Probability (%)': f"{frame_result['fake_probability']:.2f}"
                        })
                
                if frame_data:
                    df = pd.DataFrame(frame_data)
                    st.dataframe(df, use_container_width=True)
            
            # Download report
            st.markdown("### 📥 Download Report")
            report_data = {
                'video_info': result['video_info'],
                'overall_prediction': result['overall_prediction'],
                'overall_confidence': result['overall_confidence'],
                'statistics': result['statistics'],
                'suspicious_timestamps': result['suspicious_timestamps']
            }
            
            st.download_button(
                label="Download JSON Report",
                data=json.dumps(report_data, indent=4),
                file_name="video_deepfake_report.json",
                mime="application/json"
            )
            
        except Exception as e:
            st.error(f"❌ Error processing video: {e}")
        
        finally:
            # Clean up temp file
            if temp_path.exists():
                temp_path.unlink()
    
    else:
        st.info("👆 Please upload a video to begin analysis")
        st.warning("""
        **Note:** Video processing can be slow, especially on CPU.
        Consider using a smaller sampling rate or max_frames for faster results.
        """)


def model_performance_page():
    """Model performance metrics page."""
    st.markdown('<div class="main-header">📈 Model Performance</div>', unsafe_allow_html=True)
    
    eval_results = load_evaluation_results()
    training_history = load_training_history()
    
    if eval_results is None and training_history is None:
        st.warning("⚠️ No evaluation results or training history found.")
        st.info("""
        **To generate results:**
        1. Train the model: `python scripts/train_image_model.py`
        2. Evaluate the model: `python scripts/evaluate_image_model.py`
        """)
        return
    
    # Overall Metrics
    if eval_results:
        st.markdown("## 🎯 Overall Performance")
        
        col1, col2, col3, col4 = st.columns(4)
        
        metrics = eval_results['overall']
        col1.metric("Accuracy", f"{metrics['accuracy']:.2f}%")
        col2.metric("Precision", f"{metrics['precision']:.2f}%")
        col3.metric("Recall", f"{metrics['recall']:.2f}%")
        col4.metric("F1-Score", f"{metrics['f1_score']:.2f}%")
        
        # Per-class metrics
        st.markdown("## 📊 Per-Class Performance")
        
        per_class_data = []
        for class_name, class_metrics in eval_results['per_class'].items():
            per_class_data.append({
                'Class': class_name.upper(),
                'Precision (%)': f"{class_metrics['precision']:.2f}",
                'Recall (%)': f"{class_metrics['recall']:.2f}",
                'F1-Score (%)': f"{class_metrics['f1_score']:.2f}"
            })
        
        df = pd.DataFrame(per_class_data)
        st.table(df)
        
        # Confusion Matrix
        st.markdown("## 🔢 Confusion Matrix")
        
        cm = np.array(eval_results['confusion_matrix'])
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(
            cm,
            annot=True,
            fmt='d',
            cmap='Blues',
            xticklabels=['FAKE', 'REAL'],
            yticklabels=['FAKE', 'REAL'],
            ax=ax
        )
        ax.set_xlabel('Predicted Label')
        ax.set_ylabel('True Label')
        ax.set_title('Confusion Matrix')
        st.pyplot(fig)
        plt.close()
    
    # Training History
    if training_history:
        st.markdown("## 📉 Training History")
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))
        
        # Loss plot
        ax1.plot(training_history['train_loss'], label='Train Loss', marker='o')
        ax1.plot(training_history['val_loss'], label='Val Loss', marker='s')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.set_title('Training and Validation Loss')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Accuracy plot
        ax2.plot(training_history['train_acc'], label='Train Accuracy', marker='o')
        ax2.plot(training_history['val_acc'], label='Val Accuracy', marker='s')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy (%)')
        ax2.set_title('Training and Validation Accuracy')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
        
        # Best epoch info
        best_epoch = np.argmax(training_history['val_acc']) + 1
        best_acc = max(training_history['val_acc'])
        st.info(f"🏆 Best validation accuracy: **{best_acc:.2f}%** at epoch **{best_epoch}**")


def about_page():
    """About page with project information."""
    st.markdown('<div class="main-header">ℹ️ About This Project</div>', unsafe_allow_html=True)
    
    st.markdown("""
    ## 🎯 Project Overview
    
    This DeepFake Detection System is an AI-powered application designed to identify manipulated
    images and videos. It uses deep learning and computer vision techniques to analyze media
    and determine authenticity.
    
    ## 🏗️ Architecture
    
    ### Model
    - **Base Architecture:** EfficientNet-B0
    - **Pre-training:** ImageNet weights
    - **Task:** Binary classification (Real vs Fake)
    - **Input Size:** 224x224 RGB images
    - **Framework:** PyTorch
    
    ### Components
    1. **Image Classifier:** EfficientNet-B0 fine-tuned on deepfake dataset
    2. **Face Detector:** OpenCV Haar Cascade / DNN-based detection
    3. **Frame Extractor:** Temporal sampling from video streams
    4. **Video Aggregator:** Frame-level prediction fusion
    5. **Grad-CAM:** Explainability through attention visualization
    
    ## 🛠️ Technologies Used
    
    **Deep Learning & ML:**
    - PyTorch & Torchvision
    - Scikit-learn
    - NumPy
    
    **Computer Vision:**
    - OpenCV
    - Pillow
    
    **Web Application:**
    - Streamlit
    - Pandas
    - Matplotlib & Seaborn
    
    ## 📊 Dataset
    
    **Image Dataset:**
    - 10,000 total images (5,000 Real + 5,000 Fake)
    - 80/10/10 train/validation/test split
    - Balanced classes
    - Various manipulation techniques represented
    
    **Video Dataset:**
    - 400 videos
    - 77 Real + 323 Fake
    - Used for validation and testing
    
    ## 🔬 How It Works
    
    ### Image Detection
    1. Upload image → Preprocessing
    2. Feed through EfficientNet-B0 model
    3. Get prediction probabilities
    4. Generate Grad-CAM heatmap
    5. Display results with explanation
    
    ### Video Detection
    1. Upload video → Extract frames at sampling rate
    2. Detect faces in each frame
    3. Classify each detected face
    4. Aggregate frame-level predictions
    5. Identify suspicious timestamps
    6. Generate comprehensive report
    
    ### Explainability (Grad-CAM)
    Grad-CAM highlights which regions of the image influenced the model's decision,
    making the AI transparent and interpretable.
    
    ## ⚠️ Limitations
    
    - **Domain Shift:** Performance may vary on unseen manipulation techniques
    - **Video Quality:** Low-quality videos may affect face detection
    - **Computational Cost:** Video processing is resource-intensive
    - **Adversarial Attacks:** Sophisticated manipulations may evade detection
    - **No Audio Analysis:** Currently analyzes visual content only
    
    ## 🔒 Responsible Use
    
    This system is designed for:
    - ✅ Educational purposes
    - ✅ Research and development
    - ✅ Media verification assistance
    - ✅ Awareness and training
    
    **NOT** intended for:
    - ❌ Sole source of truth in legal proceedings
    - ❌ Automated censorship without human review
    - ❌ Harassment or defamation
    
    **Always verify critical information through multiple sources and human judgment.**
    
    ## 👨‍💻 Development
    
    This project was developed as part of an AI/ML college project demonstrating:
    - Deep learning for computer vision
    - Transfer learning and fine-tuning
    - Model explainability techniques
    - Full-stack ML application development
    - Deployment best practices
    
    ## 📚 References
    
    - EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks
    - Grad-CAM: Visual Explanations from Deep Networks
    - FaceForensics++: Learning to Detect Manipulated Facial Images
    - DeepFake Detection Challenge (DFDC)
    
    ## 📧 Contact & Support
    
    For questions, issues, or contributions, please refer to the project repository.
    
    ---
    
    **Version:** 1.0.0  
    **Last Updated:** 2024
    """)


# Main application
def main():
    # Sidebar navigation
    st.sidebar.title("🔍 Navigation")
    
    page = st.sidebar.radio(
        "Go to",
        ["🏠 Home", "📸 Image Detection", "🎥 Video Detection", "📈 Model Performance", "ℹ️ About"],
        label_visibility="collapsed"
    )
    
    # Page routing
    if page == "🏠 Home":
        home_page()
    elif page == "📸 Image Detection":
        image_detection_page()
    elif page == "🎥 Video Detection":
        video_detection_page()
    elif page == "📈 Model Performance":
        model_performance_page()
    elif page == "ℹ️ About":
        about_page()
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style="text-align: center; color: #888;">
        <p>DeepFake Detection System v1.0</p>
        <p>Built with ❤️ using Streamlit</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
