import streamlit as st
import torch
from PIL import Image
import io
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.styles import apply_custom_css, create_result_badge, create_divider, create_metric_card
from utils.session_state import initialize_session_state, add_detection_to_history
from utils.report_generator import generate_image_report
from utils.model_utils import load_model, predict_image

# Page config
st.set_page_config(
    page_title="Image Detection - DeepFake Detector",
    page_icon="🖼️",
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
            🖼️ Image Detection
        </h1>
        <p style='color: #6c757d; font-size: 1.2rem;'>
            Upload an image to analyze for deepfake manipulation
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

# Main content
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>📤 Upload Image</h2>
        </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose an image file",
        type=['jpg', 'jpeg', 'png'],
        help="Supported formats: JPG, JPEG, PNG"
    )
    
    if uploaded_file:
        # Display uploaded image
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
            <div style='background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                <h3 style='color: #2c3e50; margin-bottom: 1rem;'>Uploaded Image</h3>
            </div>
        """, unsafe_allow_html=True)
        
        image = Image.open(uploaded_file)
        st.image(image, use_container_width=True)
        
        # Image details
        st.markdown("<br>", unsafe_allow_html=True)
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("📐 Width", f"{image.width}px")
        with col_b:
            st.metric("📏 Height", f"{image.height}px")
        with col_c:
            st.metric("🎨 Format", image.format or "Unknown")

with col2:
    if uploaded_file:
        st.markdown("""
            <div style='background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🔍 Analysis Results</h2>
            </div>
        """, unsafe_allow_html=True)
        
        with st.spinner("🔄 Analyzing image..."):
            try:
                # Perform prediction
                result = predict_image(model, image)
                
                prediction = result['prediction']
                confidence = result['confidence']
                probabilities = result['probabilities']
                
                # Determine if image is fake or real
                is_fake = prediction == 1
                label = "DEEPFAKE" if is_fake else "REAL"
                
                # Display result badge
                st.markdown("<br>", unsafe_allow_html=True)
                create_result_badge(label, confidence)
                
                # Confidence metrics
                st.markdown("<br><br>", unsafe_allow_html=True)
                col_x, col_y = st.columns(2)
                
                with col_x:
                    create_metric_card(
                        "🎭 Fake Probability",
                        f"{probabilities[1]:.1f}%",
                        "danger" if probabilities[1] > 50 else "success"
                    )
                
                with col_y:
                    create_metric_card(
                        "✅ Real Probability",
                        f"{probabilities[0]:.1f}%",
                        "success" if probabilities[0] > 50 else "danger"
                    )
                
                # Analysis details
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("""
                    <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                                border-left: 4px solid #667eea; margin-top: 1rem;'>
                        <h4 style='color: #2c3e50; margin-bottom: 1rem;'>📊 Analysis Details</h4>
                    </div>
                """, unsafe_allow_html=True)
                
                st.write(f"**Prediction:** {label}")
                st.write(f"**Confidence:** {confidence:.2f}%")
                st.write(f"**Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                st.write(f"**File Name:** {uploaded_file.name}")
                st.write(f"**File Size:** {len(uploaded_file.getvalue()) / 1024:.2f} KB")
                
                # Confidence interpretation
                st.markdown("<br>", unsafe_allow_html=True)
                if confidence >= 90:
                    st.success("✅ **Very High Confidence** - The model is extremely confident in this prediction.")
                elif confidence >= 75:
                    st.info("ℹ️ **High Confidence** - The model is quite confident in this prediction.")
                elif confidence >= 60:
                    st.warning("⚠️ **Moderate Confidence** - The prediction may require additional verification.")
                else:
                    st.warning("⚠️ **Low Confidence** - The model is uncertain. Manual review recommended.")
                
                # Grad-CAM Visualization - Show which parts are manipulated
                if is_fake:
                    st.markdown("<br><br>", unsafe_allow_html=True)
                    st.markdown("""
                        <div style='background: white; padding: 2rem; border-radius: 15px; 
                                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                            <h3 style='color: #2c3e50; margin-bottom: 1rem;'>🔬 Manipulation Detection Map</h3>
                            <p style='color: #6c757d; margin-bottom: 1rem;'>
                                Red/yellow areas show regions the AI identified as potentially manipulated
                            </p>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    with st.spinner("Generating detection proof visualization..."):
                        try:
                            from utils.visualization import create_detection_proof_image
                            from src.preprocessing import preprocess_image
                            
                            # Get preprocessed tensor
                            image_tensor = preprocess_image(image)
                            
                            # Generate visualization
                            proof_image = create_detection_proof_image(
                                image, model, image_tensor, prediction, confidence
                            )
                            
                            st.image(proof_image, use_container_width=True, 
                                    caption="Left: Original | Right: AI Detection Heatmap (Red = Manipulated Areas)")
                            
                            st.info("💡 **How to interpret:** Brighter red/yellow areas indicate regions where the AI detected manipulation patterns. This visualization uses Grad-CAM technology to show model attention.")
                            
                        except Exception as viz_error:
                            st.warning(f"⚠️ Could not generate visualization: {str(viz_error)}")
                else:
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.info("✅ **Image appears authentic** - No manipulation patterns detected by the AI model.")
                
                # Generate PDF Report
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("""
                    <div style='background: white; padding: 2rem; border-radius: 15px; 
                                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                        <h3 style='color: #2c3e50; margin-bottom: 1rem;'>📄 Download Report</h3>
                    </div>
                """, unsafe_allow_html=True)
                
                # Prepare image bytes for PDF
                img_byte_arr = io.BytesIO()
                image.save(img_byte_arr, format='PNG')
                img_byte_arr.seek(0)
                
                # Generate PDF
                pdf_buffer = generate_image_report(
                    image_data=img_byte_arr.getvalue(),
                    prediction=label,
                    confidence=confidence,
                    probabilities=probabilities,
                    filename=uploaded_file.name,
                    file_size=len(uploaded_file.getvalue()) / 1024,
                    image_dimensions=(image.width, image.height)
                )
                
                st.download_button(
                    label="📥 Download PDF Report",
                    data=pdf_buffer,
                    file_name=f"deepfake_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                
                # Add to history
                add_detection_to_history(
                    detection_type="Image",
                    filename=uploaded_file.name,
                    result=label,
                    confidence=confidence
                )
                
                st.success("✅ Detection added to history!")
                
            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")
                st.exception(e)
    else:
        st.markdown("""
            <div style='background: white; padding: 3rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;
                        text-align: center; margin-top: 2rem;'>
                <h2 style='color: #6c757d; margin-bottom: 1rem;'>👆 Upload an image to begin</h2>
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
        <h3 style='color: white; margin-bottom: 1rem;'>ℹ️ How It Works</h3>
        <ol style='color: white; line-height: 2;'>
            <li><strong>Upload:</strong> Select an image file (JPG, JPEG, or PNG)</li>
            <li><strong>Processing:</strong> The image is preprocessed and analyzed by our EfficientNet-B0 model</li>
            <li><strong>Analysis:</strong> The model outputs a prediction with confidence scores</li>
            <li><strong>Results:</strong> View detailed results and download a comprehensive PDF report</li>
            <li><strong>History:</strong> All detections are automatically saved to your session history</li>
        </ol>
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
