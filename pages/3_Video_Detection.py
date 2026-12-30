import streamlit as st
import torch
import cv2
import numpy as np
from PIL import Image
import io
from datetime import datetime
import sys
import os
import tempfile

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.styles import apply_custom_css, create_result_badge, create_divider, create_metric_card
from utils.session_state import initialize_session_state, add_detection_to_history
from utils.report_generator import generate_video_report
from utils.model_utils import load_model, predict_image

# Page config
st.set_page_config(
    page_title="Video Detection - DeepFake Detector",
    page_icon="🎬",
    layout="wide"
)

# Apply custom styling
apply_custom_css()

# Initialize session state
initialize_session_state()

# Header
st.markdown("""
    <div style='text-align: center; padding: 2rem 0;'>
        <h1 style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                   font-size: 3rem; font-weight: 800; margin-bottom: 0.5rem;'>
            🎬 Video Detection
        </h1>
        <p style='color: #6c757d; font-size: 1.2rem;'>
            Upload a video to analyze for deepfake manipulation
        </p>
    </div>
""", unsafe_allow_html=True)

create_divider()

# Load model
@st.cache_resource
def get_model():
    try:
        model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "model", "best_model.pth")
        model = load_model(model_path)
        return model, None
    except Exception as e:
        return None, str(e)

model, error = get_model()

if error:
    st.error(f"⚠️ Error loading model: {error}")
    st.info("Please ensure the model file exists at `model/best_model.pth`")
    st.stop()

# Configuration
st.sidebar.markdown("""
    <div style='background: white; padding: 1.5rem; border-radius: 10px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h3 style='color: #2c3e50; margin-bottom: 1rem;'>⚙️ Detection Settings</h3>
    </div>
""", unsafe_allow_html=True)

frame_skip = st.sidebar.slider(
    "Frame Skip Rate",
    min_value=1,
    max_value=30,
    value=10,
    help="Analyze every Nth frame. Higher values = faster processing but less accuracy."
)

max_frames = st.sidebar.slider(
    "Maximum Frames to Analyze",
    min_value=10,
    max_value=100,
    value=50,
    help="Maximum number of frames to extract and analyze."
)

confidence_threshold = st.sidebar.slider(
    "Confidence Threshold (%)",
    min_value=50,
    max_value=100,
    value=70,
    help="Minimum confidence to classify as deepfake."
)

st.sidebar.markdown("<br>", unsafe_allow_html=True)
st.sidebar.info("💡 **Tip:** Lower frame skip and higher max frames increase accuracy but take longer to process.")

# Main content
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>📤 Upload Video</h2>
        </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose a video file",
        type=['mp4', 'avi', 'mov', 'mkv'],
        help="Supported formats: MP4, AVI, MOV, MKV"
    )
    
    if uploaded_file:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
            <div style='background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                <h3 style='color: #2c3e50; margin-bottom: 1rem;'>📹 Video Preview</h3>
            </div>
        """, unsafe_allow_html=True)
        
        st.video(uploaded_file)
        
        # Video details
        st.markdown("<br>", unsafe_allow_html=True)
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("📁 File Name", uploaded_file.name)
        with col_b:
            st.metric("💾 File Size", f"{len(uploaded_file.getvalue()) / (1024*1024):.2f} MB")

with col2:
    if uploaded_file:
        st.markdown("""
            <div style='background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🔍 Analysis Results</h2>
            </div>
        """, unsafe_allow_html=True)
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            video_path = tmp_file.name
        
        try:
            # Extract frames
            with st.spinner("🔄 Extracting frames from video..."):
                cap = cv2.VideoCapture(video_path)
                
                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                fps = cap.get(cv2.CAP_PROP_FPS)
                duration = total_frames / fps if fps > 0 else 0
                
                frames = []
                frame_indices = []
                frame_count = 0
                
                while cap.isOpened() and len(frames) < max_frames:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    if frame_count % frame_skip == 0:
                        # Convert BGR to RGB
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        frames.append(frame_rgb)
                        frame_indices.append(frame_count)
                    
                    frame_count += 1
                
                cap.release()
            
            if len(frames) == 0:
                st.error("❌ No frames could be extracted from the video.")
                st.stop()
            
            # Analyze frames
            with st.spinner(f"🔄 Analyzing {len(frames)} frames..."):
                predictions = []
                confidences = []
                fake_probs = []
                real_probs = []
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for idx, frame in enumerate(frames):
                    # Convert to PIL Image
                    pil_image = Image.fromarray(frame)
                    
                    # Predict
                    result = predict_image(model, pil_image)
                    
                    predictions.append(result['prediction'])
                    confidences.append(result['confidence'])
                    fake_probs.append(result['probabilities'][1])
                    real_probs.append(result['probabilities'][0])
                    
                    # Update progress
                    progress = (idx + 1) / len(frames)
                    progress_bar.progress(progress)
                    status_text.text(f"Analyzing frame {idx + 1} of {len(frames)}...")
                
                progress_bar.empty()
                status_text.empty()
            
            # Calculate aggregate results
            avg_fake_prob = np.mean(fake_probs)
            avg_real_prob = np.mean(real_probs)
            avg_confidence = np.mean(confidences)
            
            fake_count = sum(1 for p in predictions if p == 1)
            real_count = len(predictions) - fake_count
            
            fake_percentage = (fake_count / len(predictions)) * 100
            
            # Determine final verdict
            if fake_percentage >= confidence_threshold:
                final_verdict = "DEEPFAKE"
            else:
                final_verdict = "REAL"
            
            # Display results
            st.markdown("<br>", unsafe_allow_html=True)
            create_result_badge(final_verdict, avg_confidence)
            
            # Metrics
            st.markdown("<br><br>", unsafe_allow_html=True)
            col_x, col_y = st.columns(2)
            
            with col_x:
                create_metric_card(
                    "🎭 Fake Detection Rate",
                    f"{fake_percentage:.1f}%",
                    "danger" if fake_percentage > 50 else "success"
                )
            
            with col_y:
                create_metric_card(
                    "✅ Real Detection Rate",
                    f"{100 - fake_percentage:.1f}%",
                    "success" if fake_percentage < 50 else "danger"
                )
            
            # Detailed statistics
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
                <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                            border-left: 4px solid #667eea; margin-top: 1rem;'>
                    <h4 style='color: #2c3e50; margin-bottom: 1rem;'>📊 Analysis Details</h4>
                </div>
            """, unsafe_allow_html=True)
            
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("📊 Total Frames", total_frames)
                st.metric("🔍 Analyzed Frames", len(frames))
            with col_b:
                st.metric("🎭 Fake Frames", fake_count)
                st.metric("✅ Real Frames", real_count)
            with col_c:
                st.metric("⏱️ Duration", f"{duration:.2f}s")
                st.metric("🎞️ FPS", f"{fps:.2f}")
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.write(f"**Average Fake Probability:** {avg_fake_prob:.2f}%")
            st.write(f"**Average Real Probability:** {avg_real_prob:.2f}%")
            st.write(f"**Average Confidence:** {avg_confidence:.2f}%")
            st.write(f"**Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Confidence interpretation
            st.markdown("<br>", unsafe_allow_html=True)
            if fake_percentage >= 80:
                st.error("🚨 **High Risk** - Strong indicators of deepfake manipulation detected.")
            elif fake_percentage >= 60:
                st.warning("⚠️ **Medium Risk** - Potential deepfake manipulation detected.")
            elif fake_percentage >= 40:
                st.info("ℹ️ **Uncertain** - Mixed signals. Manual review recommended.")
            else:
                st.success("✅ **Low Risk** - Video appears to be authentic.")
            
            # Sample frames visualization
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
                <div style='background: white; padding: 2rem; border-radius: 15px; 
                            box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                    <h3 style='color: #2c3e50; margin-bottom: 1rem;'>🖼️ Sample Analyzed Frames</h3>
                </div>
            """, unsafe_allow_html=True)
            
            # Show up to 6 sample frames
            sample_indices = np.linspace(0, len(frames)-1, min(6, len(frames)), dtype=int)
            cols = st.columns(3)
            
            for i, idx in enumerate(sample_indices):
                with cols[i % 3]:
                    frame_label = "FAKE" if predictions[idx] == 1 else "REAL"
                    frame_confidence = confidences[idx]
                    
                    st.image(
                        frames[idx],
                        caption=f"Frame {frame_indices[idx]}: {frame_label} ({frame_confidence:.1f}%)",
                        use_container_width=True
                    )
            
            # Generate PDF Report
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
                <div style='background: white; padding: 2rem; border-radius: 15px; 
                            box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                    <h3 style='color: #2c3e50; margin-bottom: 1rem;'>📄 Download Report</h3>
                </div>
            """, unsafe_allow_html=True)
            
            # Prepare sample frame for PDF (first frame)
            img_byte_arr = io.BytesIO()
            Image.fromarray(frames[0]).save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            # Generate PDF
            pdf_buffer = generate_video_report(
                sample_frame=img_byte_arr.getvalue(),
                prediction=final_verdict,
                avg_confidence=avg_confidence,
                fake_percentage=fake_percentage,
                total_frames=total_frames,
                analyzed_frames=len(frames),
                fake_frames=fake_count,
                real_frames=real_count,
                duration=duration,
                fps=fps,
                filename=uploaded_file.name,
                file_size=len(uploaded_file.getvalue()) / (1024*1024)
            )
            
            st.download_button(
                label="📥 Download PDF Report",
                data=pdf_buffer,
                file_name=f"deepfake_video_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
            
            # Add to history
            add_detection_to_history(
                detection_type="Video",
                filename=uploaded_file.name,
                result=final_verdict,
                confidence=avg_confidence
            )
            
            st.success("✅ Detection added to history!")
            
        except Exception as e:
            st.error(f"❌ Error during analysis: {str(e)}")
            st.exception(e)
        finally:
            # Clean up temporary file
            if os.path.exists(video_path):
                os.unlink(video_path)
    else:
        st.markdown("""
            <div style='background: white; padding: 3rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;
                        text-align: center; margin-top: 2rem;'>
                <h2 style='color: #6c757d; margin-bottom: 1rem;'>👆 Upload a video to begin</h2>
                <p style='color: #95a5a6; font-size: 1.1rem;'>
                    Your analysis results will appear here
                </p>
            </div>
        """, unsafe_allow_html=True)

# Information section
create_divider()

st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; border-radius: 15px; color: white; margin-top: 2rem;'>
        <h3 style='color: white; margin-bottom: 1rem;'>ℹ️ How Video Detection Works</h3>
        <ol style='color: white; line-height: 2;'>
            <li><strong>Upload:</strong> Select a video file (MP4, AVI, MOV, or MKV)</li>
            <li><strong>Frame Extraction:</strong> Key frames are extracted based on your settings</li>
            <li><strong>Face Detection:</strong> Each frame is analyzed independently</li>
            <li><strong>Aggregation:</strong> Results are combined to produce an overall verdict</li>
            <li><strong>Report:</strong> Download a comprehensive PDF report with detailed statistics</li>
        </ol>
        <br>
        <p style='color: white;'><strong>💡 Pro Tips:</strong></p>
        <ul style='color: white; line-height: 2;'>
            <li>For short videos (&lt;1 min), use frame skip = 5 and max frames = 100</li>
            <li>For long videos (&gt;5 min), use frame skip = 30 and max frames = 50</li>
            <li>Higher confidence threshold reduces false positives but may miss subtle fakes</li>
        </ul>
    </div>
""", unsafe_allow_html=True)

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
    <div style='text-align: center; color: #95a5a6; padding: 2rem 0; border-top: 1px solid #e1e8ed;'>
        <p><strong>DeepFake Detection System</strong> | Powered by EfficientNet-B0</p>
        <p style='font-size: 0.9rem; margin-top: 0.5rem;'>
            Developed by: K. Snehalatha (23751A3347), A. Siva Kumar (23751A3303), 
            B. Surendra (23751A3310), Ms. Manjunath (23751A3359)
        </p>
    </div>
""", unsafe_allow_html=True)
