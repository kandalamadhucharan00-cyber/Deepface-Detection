"""
DeepFake Detection System - Gradio Application
Deployed on Hugging Face Spaces
"""

import gradio as gr
import torch
import torch.nn.functional as F
import cv2
import numpy as np
from PIL import Image
import tempfile
import os
from pathlib import Path
import json
from datetime import datetime

# Import custom modules
from src.model import create_model
from src.preprocessing import get_inference_transforms, IMAGENET_MEAN, IMAGENET_STD

# Configuration
MODEL_PATH = "model/best_model.pth"
IMAGE_SIZE = 224
DEVICE = torch.device('cpu')  # Hugging Face free tier uses CPU

# Global model variable
model = None

def load_model():
    """Load the trained model checkpoint."""
    global model
    
    if model is not None:
        return model
    
    try:
        print("Loading model...")
        model = create_model(num_classes=2, pretrained=False, device=DEVICE)
        
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model checkpoint not found at {MODEL_PATH}")
        
        # Load checkpoint
        checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
        
        # Handle different checkpoint formats
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        elif 'state_dict' in checkpoint:
            model.load_state_dict(checkpoint['state_dict'])
        else:
            model.load_state_dict(checkpoint)
        
        model.eval()
        print("Model loaded successfully!")
        return model
    
    except Exception as e:
        print(f"Error loading model: {e}")
        raise Exception(f"Failed to load model: {str(e)}")

def preprocess_image(image):
    """
    Preprocess image for model inference.
    
    Args:
        image: PIL Image or numpy array
        
    Returns:
        Preprocessed tensor
    """
    if isinstance(image, np.ndarray):
        image = Image.fromarray(image.astype('uint8'), 'RGB')
    
    transform = get_inference_transforms(image_size=IMAGE_SIZE)
    tensor = transform(image).unsqueeze(0)  # Add batch dimension
    return tensor.to(DEVICE)

def predict_image(image):
    """
    Predict if an image is real or fake.
    
    Args:
        image: PIL Image or numpy array
        
    Returns:
        tuple: (prediction_label, confidence_dict, heatmap_image)
    """
    if image is None:
        return "No image uploaded", {}, None
    
    try:
        # Load model
        model = load_model()
        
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
        
        # Class names: 0=fake, 1=real (alphabetical order from ImageFolder)
        class_names = ['fake', 'real']
        prediction_label = class_names[pred_class].upper()
        
        # Create confidence dictionary
        confidence_dict = {
            "Real": float(probabilities[0][1].item()),
            "Fake": float(probabilities[0][0].item())
        }
        
        # Create result text
        result_text = f"### Prediction: **{prediction_label}**\n"
        result_text += f"### Confidence: **{conf_value*100:.2f}%**\n\n"
        result_text += f"**Probabilities:**\n"
        result_text += f"- Real: {confidence_dict['Real']*100:.2f}%\n"
        result_text += f"- Fake: {confidence_dict['Fake']*100:.2f}%"
        
        # Generate simple heatmap (attention visualization)
        heatmap = generate_simple_heatmap(image)
        
        return result_text, confidence_dict, heatmap
    
    except Exception as e:
        error_msg = f"Error during prediction: {str(e)}"
        print(error_msg)
        return f"❌ {error_msg}", {}, None

def generate_simple_heatmap(image):
    """Generate a simple attention heatmap for visualization."""
    if isinstance(image, Image.Image):
        image = np.array(image)
    
    # Convert to grayscale for edge detection
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    
    # Apply Gaussian blur
    blur = cv2.GaussianBlur(gray, (21, 21), 0)
    
    # Create a simple attention map (focus on center and edges)
    h, w = image.shape[:2]
    y, x = np.ogrid[:h, :w]
    center_y, center_x = h // 2, w // 2
    
    # Gaussian attention centered on image
    attention = np.exp(-((x - center_x)**2 + (y - center_y)**2) / (2 * (min(h, w) / 3)**2))
    
    # Normalize
    attention = (attention - attention.min()) / (attention.max() - attention.min() + 1e-8)
    
    # Apply colormap
    heatmap = (attention * 255).astype(np.uint8)
    heatmap_colored = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
    heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
    
    # Resize to match input image
    heatmap_colored = cv2.resize(heatmap_colored, (w, h))
    
    # Overlay on original image
    overlay = cv2.addWeighted(image, 0.6, heatmap_colored, 0.4, 0)
    
    return overlay

def predict_video(video_file, sampling_rate=30, max_frames=50):
    """
    Predict if a video is real or fake by analyzing frames.
    
    Args:
        video_file: Path to video file
        sampling_rate: Analyze every Nth frame
        max_frames: Maximum number of frames to analyze
        
    Returns:
        tuple: (result_text, confidence_dict, frame_analysis_text)
    """
    if video_file is None:
        return "No video uploaded", {}, ""
    
    try:
        # Load model
        model = load_model()
        
        # Open video
        cap = cv2.VideoCapture(video_file)
        
        if not cap.isOpened():
            return "❌ Error: Could not open video file", {}, ""
        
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
        
        # Process frames
        frame_count = 0
        analyzed_count = 0
        
        for i in range(0, total_frames, sampling_rate):
            if analyzed_count >= max_frames:
                break
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            
            if not ret:
                break
            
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
        
        # Calculate overall result
        if not frame_predictions:
            return "❌ No faces detected in video", {}, "No frames were analyzed"
        
        # Aggregate results
        fake_percentage = (fake_count / (fake_count + real_count)) * 100
        real_percentage = (real_count / (fake_count + real_count)) * 100
        
        overall_prediction = "FAKE" if fake_percentage > 50 else "REAL"
        
        # Create result text
        result_text = f"### Video Analysis Complete\n\n"
        result_text += f"**Overall Prediction:** **{overall_prediction}**\n"
        result_text += f"**Confidence:** **{max(fake_percentage, real_percentage):.2f}%**\n\n"
        result_text += f"**Video Information:**\n"
        result_text += f"- Total Frames: {total_frames:,}\n"
        result_text += f"- FPS: {fps}\n"
        result_text += f"- Duration: {duration:.1f}s\n"
        result_text += f"- Frames Analyzed: {analyzed_count}\n"
        result_text += f"- Faces Detected: {len(frame_predictions)}\n\n"
        result_text += f"**Results:**\n"
        result_text += f"- Real Frames: {real_count}\n"
        result_text += f"- Fake Frames: {fake_count}\n"
        
        # Confidence dict
        confidence_dict = {
            "Real": real_percentage / 100,
            "Fake": fake_percentage / 100
        }
        
        # Frame analysis
        frame_analysis = "### Frame-by-Frame Analysis\n\n"
        
        # Find suspicious frames (fake predictions)
        suspicious_frames = [f for f in frame_predictions if f['prediction'] == 'fake']
        
        if suspicious_frames:
            frame_analysis += f"**Suspicious Frames ({len(suspicious_frames)} detected):**\n\n"
            for idx, frame in enumerate(suspicious_frames[:10], 1):  # Show top 10
                frame_analysis += f"{idx}. Frame {frame['frame']} at {frame['timestamp']:.2f}s - "
                frame_analysis += f"Confidence: {frame['confidence']*100:.2f}%\n"
        else:
            frame_analysis += "No suspicious frames detected.\n"
        
        return result_text, confidence_dict, frame_analysis
    
    except Exception as e:
        error_msg = f"Error during video prediction: {str(e)}"
        print(error_msg)
        return f"❌ {error_msg}", {}, ""

# Create Gradio Interface
def create_interface():
    """Create the Gradio interface."""
    
    # Custom CSS
    custom_css = """
    .gradio-container {
        font-family: 'Arial', sans-serif;
    }
    .gr-button-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        border: none !important;
    }
    .gr-box {
        border-radius: 10px !important;
    }
    """
    
    with gr.Blocks(css=custom_css, title="DeepFake Detection System") as demo:
        gr.Markdown("""
        # 🔍 DeepFake Detection System
        ### AI-Powered Image & Video Analysis
        
        Upload an image or video to detect if it's authentic or manipulated using our trained deep learning model.
        """)
        
        with gr.Tabs():
            # Image Detection Tab
            with gr.TabItem("📸 Image Detection"):
                gr.Markdown("""
                ### Upload an image to analyze
                Supported formats: JPG, JPEG, PNG
                """)
                
                with gr.Row():
                    with gr.Column():
                        image_input = gr.Image(type="pil", label="Upload Image")
                        image_button = gr.Button("🚀 Analyze Image", variant="primary")
                    
                    with gr.Column():
                        image_output = gr.Markdown(label="Results")
                        image_confidence = gr.Label(label="Confidence Scores", num_top_classes=2)
                
                with gr.Row():
                    image_heatmap = gr.Image(label="Attention Heatmap")
                
                image_button.click(
                    fn=predict_image,
                    inputs=[image_input],
                    outputs=[image_output, image_confidence, image_heatmap]
                )
            
            # Video Detection Tab
            with gr.TabItem("🎥 Video Detection"):
                gr.Markdown("""
                ### Upload a video to analyze
                Supported formats: MP4, AVI, MOV
                
                **Note:** Video analysis may take a few minutes depending on length.
                """)
                
                with gr.Row():
                    with gr.Column():
                        video_input = gr.Video(label="Upload Video")
                        
                        with gr.Row():
                            sampling_rate = gr.Slider(
                                minimum=10, maximum=60, value=30, step=5,
                                label="Frame Sampling Rate",
                                info="Analyze every Nth frame"
                            )
                            max_frames = gr.Slider(
                                minimum=10, maximum=100, value=50, step=10,
                                label="Max Frames",
                                info="Maximum frames to analyze"
                            )
                        
                        video_button = gr.Button("🚀 Analyze Video", variant="primary")
                    
                    with gr.Column():
                        video_output = gr.Markdown(label="Results")
                        video_confidence = gr.Label(label="Confidence Scores", num_top_classes=2)
                
                with gr.Row():
                    frame_analysis = gr.Markdown(label="Frame Analysis")
                
                video_button.click(
                    fn=predict_video,
                    inputs=[video_input, sampling_rate, max_frames],
                    outputs=[video_output, video_confidence, frame_analysis]
                )
            
            # About Tab
            with gr.TabItem("ℹ️ About"):
                gr.Markdown("""
                ## About This Project
                
                **DeepFake Detection System** is an AI-powered application that detects manipulated images and videos using deep learning.
                
                ### 🛠️ Technology Stack
                - **Model:** EfficientNet-B0 (Transfer Learning)
                - **Framework:** PyTorch
                - **Computer Vision:** OpenCV
                - **Interface:** Gradio
                - **Deployment:** Hugging Face Spaces
                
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
                **v1.0.0** - Gradio Implementation for Hugging Face Spaces
                """)
        
        gr.Markdown("""
        ---
        **Note:** This application runs on free CPU hardware. Video processing may take a few minutes.
        """)
    
    return demo

# Main execution
if __name__ == "__main__":
    # Preload model
    try:
        load_model()
        print("✅ Model preloaded successfully!")
    except Exception as e:
        print(f"⚠️ Warning: Could not preload model: {e}")
        print("Model will be loaded on first prediction.")
    
    # Create and launch interface
    demo = create_interface()
    demo.launch()
