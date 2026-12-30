import streamlit as st
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.styles import apply_custom_css, create_divider, create_developer_card

# Page config
st.set_page_config(
    page_title="About Project - DeepFake Detector",
    page_icon="ℹ️",
    layout="wide"
)

# Apply custom styling
apply_custom_css()

# Header
st.markdown("""
    <div style='text-align: center; padding: 2rem 0;'>
        <h1 style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                   font-size: 3rem; font-weight: 800; margin-bottom: 0.5rem;'>
            ℹ️ About This Project
        </h1>
        <p style='color: #6c757d; font-size: 1.2rem;'>
            Advanced AI-Powered DeepFake Detection System
        </p>
    </div>
""", unsafe_allow_html=True)

create_divider()

# Project Overview
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🎯 Project Overview</h2>
        <p style='color: #6c757d; font-size: 1.1rem; line-height: 1.8;'>
            This DeepFake Detection System is a state-of-the-art application designed to identify 
            manipulated media content using advanced deep learning techniques. With the rise of 
            deepfake technology, our system provides a reliable solution to verify the authenticity 
            of images and videos, helping to combat misinformation and protect digital content integrity.
        </p>
        <br>
        <p style='color: #6c757d; font-size: 1.1rem; line-height: 1.8;'>
            The system leverages <strong>EfficientNet-B0</strong> architecture, known for its optimal 
            balance between accuracy and computational efficiency, to analyze visual content and detect 
            signs of manipulation with high confidence.
        </p>
    </div>
""", unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Key Features
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>✨ Key Features</h2>
    </div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 15px; color: white; margin-bottom: 1rem;'>
            <h3 style='color: white; margin-bottom: 1rem;'>🖼️ Image Detection</h3>
            <ul style='color: white; line-height: 2;'>
                <li>Upload and analyze images (JPG, PNG)</li>
                <li>Real-time deepfake detection</li>
                <li>Confidence scoring</li>
                <li>Detailed probability breakdown</li>
                <li>Professional PDF reports</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
        <div style='background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                    padding: 2rem; border-radius: 15px; color: white; margin-bottom: 1rem;'>
            <h3 style='color: white; margin-bottom: 1rem;'>📋 Detection History</h3>
            <ul style='color: white; line-height: 2;'>
                <li>Session-based history tracking</li>
                <li>Filter and search capabilities</li>
                <li>Export to CSV</li>
                <li>Detailed detection records</li>
                <li>Quick statistics overview</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%); 
                    padding: 2rem; border-radius: 15px; color: white; margin-bottom: 1rem;'>
            <h3 style='color: white; margin-bottom: 1rem;'>🎬 Video Detection</h3>
            <ul style='color: white; line-height: 2;'>
                <li>Video file support (MP4, AVI, MOV)</li>
                <li>Frame-by-frame analysis</li>
                <li>Configurable detection settings</li>
                <li>Aggregate results with statistics</li>
                <li>Sample frame visualization</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
        <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    padding: 2rem; border-radius: 15px; color: white; margin-bottom: 1rem;'>
            <h3 style='color: white; margin-bottom: 1rem;'>📈 Performance Analytics</h3>
            <ul style='color: white; line-height: 2;'>
                <li>Interactive charts and graphs</li>
                <li>Statistical analysis</li>
                <li>Trend detection</li>
                <li>Confidence distribution</li>
                <li>AI-powered insights</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Technical Stack
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🛠️ Technology Stack</h2>
    </div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3, gap="large")

with col1:
    st.markdown("""
        <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid #667eea; height: 100%;'>
            <h4 style='color: #2c3e50; margin-bottom: 1rem;'>🤖 Deep Learning</h4>
            <ul style='color: #6c757d; line-height: 2;'>
                <li><strong>PyTorch</strong> 2.0.1</li>
                <li><strong>TorchVision</strong> 0.15.2</li>
                <li><strong>EfficientNet-B0</strong></li>
                <li>Transfer Learning</li>
                <li>Fine-tuned Model</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid #11998e; height: 100%;'>
            <h4 style='color: #2c3e50; margin-bottom: 1rem;'>💻 Development</h4>
            <ul style='color: #6c757d; line-height: 2;'>
                <li><strong>Streamlit</strong> 1.31.0</li>
                <li><strong>Python</strong> 3.x</li>
                <li><strong>OpenCV</strong> 4.8.1</li>
                <li><strong>Pandas</strong> 2.0.3</li>
                <li><strong>NumPy</strong> 1.24.4</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid #eb3349; height: 100%;'>
            <h4 style='color: #2c3e50; margin-bottom: 1rem;'>📊 Visualization</h4>
            <ul style='color: #6c757d; line-height: 2;'>
                <li><strong>Matplotlib</strong> 3.7.4</li>
                <li><strong>ReportLab</strong> 4.0.7</li>
                <li>Custom CSS Styling</li>
                <li>Interactive Charts</li>
                <li>PDF Generation</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# How It Works
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🔬 How It Works</h2>
    </div>
""", unsafe_allow_html=True)

st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; border-radius: 15px; color: white;'>
        <h3 style='color: white; margin-bottom: 1.5rem;'>Detection Pipeline</h3>
        <ol style='color: white; line-height: 2.5; font-size: 1.1rem;'>
            <li><strong>Input Processing:</strong> User uploads an image or video file through the web interface</li>
            <li><strong>Preprocessing:</strong> Media is preprocessed (resizing, normalization, augmentation) to match model requirements</li>
            <li><strong>Face Detection:</strong> For videos, frames are extracted and faces are detected for analysis</li>
            <li><strong>Model Inference:</strong> EfficientNet-B0 analyzes the visual features to detect manipulation patterns</li>
            <li><strong>Classification:</strong> The model outputs probabilities for "Real" and "Deepfake" classes</li>
            <li><strong>Post-Processing:</strong> Results are aggregated (for videos), confidence scores calculated</li>
            <li><strong>Visualization:</strong> Results are presented with detailed metrics and visual feedback</li>
            <li><strong>Report Generation:</strong> Professional PDF reports are generated with comprehensive analysis</li>
        </ol>
    </div>
""", unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Model Architecture
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🧠 Model Architecture</h2>
        <p style='color: #6c757d; font-size: 1.1rem; line-height: 1.8;'>
            <strong>EfficientNet-B0</strong> is a convolutional neural network architecture that scales 
            network depth, width, and resolution in a balanced way. It achieves state-of-the-art accuracy 
            while being significantly more efficient than previous models.
        </p>
        <br>
        <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;'>
            <div style='background: #f8f9fa; padding: 1rem; border-radius: 8px;'>
                <strong style='color: #2c3e50;'>📐 Architecture:</strong>
                <p style='color: #6c757d; margin-top: 0.5rem;'>EfficientNet-B0 (Baseline)</p>
            </div>
            <div style='background: #f8f9fa; padding: 1rem; border-radius: 8px;'>
                <strong style='color: #2c3e50;'>🎯 Classes:</strong>
                <p style='color: #6c757d; margin-top: 0.5rem;'>2 (Real, Deepfake)</p>
            </div>
            <div style='background: #f8f9fa; padding: 1rem; border-radius: 8px;'>
                <strong style='color: #2c3e50;'>📊 Parameters:</strong>
                <p style='color: #6c757d; margin-top: 0.5rem;'>~5.3M trainable</p>
            </div>
            <div style='background: #f8f9fa; padding: 1rem; border-radius: 8px;'>
                <strong style='color: #2c3e50;'>🖼️ Input Size:</strong>
                <p style='color: #6c757d; margin-top: 0.5rem;'>224x224 RGB</p>
            </div>
        </div>
    </div>
""", unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Development Team
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>👥 Development Team</h2>
        <p style='color: #6c757d; font-size: 1.1rem; line-height: 1.8; margin-bottom: 2rem;'>
            This project was developed by a dedicated team of students as part of their academic research 
            in artificial intelligence and cybersecurity.
        </p>
    </div>
""", unsafe_allow_html=True)

# Team members
col1, col2 = st.columns(2, gap="large")

with col1:
    create_developer_card("K. Snehalatha", "23751A3347", "Team Lead & ML Engineer")
    st.markdown("<br>", unsafe_allow_html=True)
    create_developer_card("A. Siva Kumar", "23751A3303", "Backend Developer")

with col2:
    create_developer_card("B. Surendra", "23751A3310", "UI/UX Developer")
    st.markdown("<br>", unsafe_allow_html=True)
    create_developer_card("Ms. Manjunath", "23751A3359", "Data Scientist")

st.markdown("<br><br>", unsafe_allow_html=True)

# Use Cases
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🎯 Use Cases</h2>
    </div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("""
        <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid #667eea; margin-bottom: 1rem;'>
            <h4 style='color: #2c3e50; margin-bottom: 1rem;'>🗞️ Media Verification</h4>
            <p style='color: #6c757d; line-height: 1.8;'>
                News organizations and journalists can verify the authenticity of images and videos 
                before publication to prevent spreading misinformation.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
        <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid #11998e; margin-bottom: 1rem;'>
            <h4 style='color: #2c3e50; margin-bottom: 1rem;'>⚖️ Legal Evidence</h4>
            <p style='color: #6c757d; line-height: 1.8;'>
                Law enforcement and legal professionals can verify the authenticity of digital 
                evidence in investigations and court proceedings.
            </p>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid #eb3349; margin-bottom: 1rem;'>
            <h4 style='color: #2c3e50; margin-bottom: 1rem;'>🛡️ Social Media Protection</h4>
            <p style='color: #6c757d; line-height: 1.8;'>
                Social media platforms can use this technology to detect and flag manipulated 
                content to protect users from misinformation campaigns.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
        <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid #f093fb; margin-bottom: 1rem;'>
            <h4 style='color: #2c3e50; margin-bottom: 1rem;'>🎓 Educational Research</h4>
            <p style='color: #6c757d; line-height: 1.8;'>
                Researchers and educators can use this tool to study deepfake technology and 
                develop counter-measures and educational materials.
            </p>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Limitations
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>⚠️ Limitations & Disclaimers</h2>
        <div style='background: #fff3cd; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid #ffc107; margin-top: 1rem;'>
            <ul style='color: #856404; line-height: 2; font-size: 1.1rem;'>
                <li>No detection system is 100% accurate - always verify critical media through multiple sources</li>
                <li>Model performance may vary with different types of deepfake generation techniques</li>
                <li>Very high-quality deepfakes may be more challenging to detect</li>
                <li>Results should be used as one factor in a comprehensive verification process</li>
                <li>This system is for educational and research purposes</li>
                <li>Regular model updates are needed to stay current with evolving deepfake technology</li>
            </ul>
        </div>
    </div>
""", unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Future Enhancements
st.markdown("""
    <div style='background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
        <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🚀 Future Enhancements</h2>
    </div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 15px; color: white;'>
            <h4 style='color: white; margin-bottom: 1rem;'>🔮 Planned Features</h4>
            <ul style='color: white; line-height: 2;'>
                <li>Real-time webcam detection</li>
                <li>Batch processing capabilities</li>
                <li>API for integration</li>
                <li>Multi-language support</li>
                <li>Mobile application</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                    padding: 2rem; border-radius: 15px; color: white;'>
            <h4 style='color: white; margin-bottom: 1rem;'>🧪 Model Improvements</h4>
            <ul style='color: white; line-height: 2;'>
                <li>Larger training datasets</li>
                <li>Ensemble model approach</li>
                <li>Explainable AI features</li>
                <li>Audio deepfake detection</li>
                <li>Cross-platform compatibility</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Contact & Support
st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; border-radius: 15px; color: white; text-align: center;'>
        <h2 style='color: white; margin-bottom: 1rem;'>📧 Contact & Support</h2>
        <p style='color: white; font-size: 1.1rem; line-height: 1.8;'>
            For questions, feedback, or collaboration opportunities, please reach out to our team.
        </p>
        <br>
        <p style='color: white; font-size: 1.1rem;'>
            <strong>Project Repository:</strong> GitHub | 
            <strong>Documentation:</strong> Wiki | 
            <strong>Issues:</strong> GitHub Issues
        </p>
    </div>
""", unsafe_allow_html=True)

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
    <div style='text-align: center; color: #95a5a6; padding: 2rem 0; border-top: 1px solid #e1e8ed;'>
        <p style='font-size: 1.1rem; margin-bottom: 0.5rem;'>
            <strong>DeepFake Detection System</strong>
        </p>
        <p>Powered by EfficientNet-B0 | Built with ❤️ using Streamlit</p>
        <p style='font-size: 0.9rem; margin-top: 1rem;'>
            © 2024 DeepFake Detection Team | All Rights Reserved
        </p>
    </div>
""", unsafe_allow_html=True)
