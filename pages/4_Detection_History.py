import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.styles import apply_custom_css, create_divider, create_metric_card
from utils.session_state import initialize_session_state, get_detection_history, clear_detection_history, filter_history

# Page config
st.set_page_config(
    page_title="Detection History - DeepFake Detector",
    page_icon="📋",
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
            📋 Detection History
        </h1>
        <p style='color: #6c757d; font-size: 1.2rem;'>
            View and manage your deepfake detection history
        </p>
    </div>
""", unsafe_allow_html=True)

create_divider()

# Get history
history = get_detection_history()

if len(history) == 0:
    st.markdown("""
        <div style='background: white; padding: 4rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;
                    text-align: center;'>
            <h2 style='color: #6c757d; margin-bottom: 1rem;'>📭 No Detection History</h2>
            <p style='color: #95a5a6; font-size: 1.1rem;'>
                You haven't performed any detections yet.
            </p>
            <p style='color: #95a5a6; font-size: 1.1rem;'>
                Start by analyzing images or videos!
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("🖼️ Image Detection", use_container_width=True):
            st.switch_page("pages/2_Image_Detection.py")
    with col2:
        if st.button("🎬 Video Detection", use_container_width=True):
            st.switch_page("pages/3_Video_Detection.py")
    with col3:
        if st.button("🏠 Dashboard", use_container_width=True):
            st.switch_page("app.py")
else:
    # Summary statistics
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>📊 Summary Statistics</h2>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_detections = len(history)
    deepfake_count = sum(1 for h in history if h['result'] == 'DEEPFAKE')
    real_count = total_detections - deepfake_count
    avg_confidence = sum(h['confidence'] for h in history) / total_detections
    
    with col1:
        create_metric_card("📊 Total Detections", str(total_detections), "primary")
    with col2:
        create_metric_card("🎭 Deepfakes Found", str(deepfake_count), "danger")
    with col3:
        create_metric_card("✅ Real Media", str(real_count), "success")
    with col4:
        create_metric_card("🎯 Avg Confidence", f"{avg_confidence:.1f}%", "primary")
    
    # Filters
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🔍 Filters</h2>
        </div>
    """, unsafe_allow_html=True)
    
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        detection_type_filter = st.selectbox(
            "Detection Type",
            options=["All", "Image", "Video"],
            index=0
        )
    
    with col_b:
        result_filter = st.selectbox(
            "Result",
            options=["All", "DEEPFAKE", "REAL"],
            index=0
        )
    
    with col_c:
        min_confidence = st.slider(
            "Minimum Confidence (%)",
            min_value=0,
            max_value=100,
            value=0,
            step=5
        )
    
    # Apply filters
    filtered_history = filter_history(
        detection_type=None if detection_type_filter == "All" else detection_type_filter,
        result=None if result_filter == "All" else result_filter,
        min_confidence=min_confidence
    )
    
    # Display filtered count
    if len(filtered_history) < len(history):
        st.info(f"ℹ️ Showing {len(filtered_history)} of {len(history)} detections")
    
    # Detection history table
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>📜 Detection Records</h2>
        </div>
    """, unsafe_allow_html=True)
    
    if len(filtered_history) == 0:
        st.warning("⚠️ No detections match the current filters.")
    else:
        # Convert to DataFrame for better display
        df = pd.DataFrame(filtered_history)
        
        # Format the dataframe
        df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        df['confidence'] = df['confidence'].apply(lambda x: f"{x:.2f}%")
        
        # Rename columns for display
        df_display = df.rename(columns={
            'timestamp': 'Timestamp',
            'detection_type': 'Type',
            'filename': 'File Name',
            'result': 'Result',
            'confidence': 'Confidence'
        })
        
        # Style the dataframe
        def highlight_result(row):
            if row['Result'] == 'DEEPFAKE':
                return ['background-color: #fee'] * len(row)
            else:
                return ['background-color: #efe'] * len(row)
        
        # Display with custom styling
        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            height=400
        )
        
        # Download options
        st.markdown("<br>", unsafe_allow_html=True)
        col_x, col_y, col_z = st.columns([2, 1, 1])
        
        with col_x:
            st.markdown("""
                <div style='background: #f8f9fa; padding: 1rem; border-radius: 10px; 
                            border-left: 4px solid #667eea;'>
                    <p style='color: #2c3e50; margin: 0;'>
                        💡 <strong>Tip:</strong> Export your history to CSV for further analysis
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        with col_y:
            # Convert to CSV
            csv = df_display.to_csv(index=False)
            st.download_button(
                label="📥 Export to CSV",
                data=csv,
                file_name=f"detection_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col_z:
            if st.button("🗑️ Clear History", use_container_width=True, type="primary"):
                clear_detection_history()
                st.success("✅ History cleared successfully!")
                st.rerun()
    
    # Recent detections highlight
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>🕒 Recent Detections</h2>
        </div>
    """, unsafe_allow_html=True)
    
    # Show last 5 detections with detailed cards
    recent = history[-5:][::-1]  # Last 5, reversed (most recent first)
    
    for detection in recent:
        # Determine card color based on result
        if detection['result'] == 'DEEPFAKE':
            border_color = "#eb3349"
            bg_gradient = "linear-gradient(135deg, #fee 0%, #fdd 100%)"
            icon = "🚨"
        else:
            border_color = "#11998e"
            bg_gradient = "linear-gradient(135deg, #efe 0%, #dfd 100%)"
            icon = "✅"
        
        st.markdown(f"""
            <div style='background: {bg_gradient}; padding: 1.5rem; border-radius: 10px; 
                        border-left: 4px solid {border_color}; margin-bottom: 1rem;'>
                <div style='display: flex; justify-content: space-between; align-items: center;'>
                    <div>
                        <h4 style='color: #2c3e50; margin: 0 0 0.5rem 0;'>
                            {icon} {detection['detection_type']} Detection
                        </h4>
                        <p style='color: #6c757d; margin: 0.25rem 0;'>
                            <strong>File:</strong> {detection['filename']}
                        </p>
                        <p style='color: #6c757d; margin: 0.25rem 0;'>
                            <strong>Result:</strong> {detection['result']} 
                            <span style='color: #95a5a6;'>({detection['confidence']:.2f}% confidence)</span>
                        </p>
                        <p style='color: #95a5a6; margin: 0.25rem 0; font-size: 0.9rem;'>
                            {detection['timestamp']}
                        </p>
                    </div>
                    <div style='text-align: center; padding: 0 1rem;'>
                        <div style='font-size: 2rem; font-weight: 800; 
                                    color: {border_color};'>
                            {detection['confidence']:.1f}%
                        </div>
                        <div style='font-size: 0.8rem; color: #6c757d;'>
                            Confidence
                        </div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    # Statistics by type
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>📈 Breakdown by Type</h2>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    image_detections = [h for h in history if h['detection_type'] == 'Image']
    video_detections = [h for h in history if h['detection_type'] == 'Video']
    
    with col1:
        st.markdown("""
            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 2rem; border-radius: 15px; color: white;'>
                <h3 style='color: white; margin-bottom: 1rem;'>🖼️ Image Detections</h3>
            </div>
        """, unsafe_allow_html=True)
        
        if len(image_detections) > 0:
            img_deepfakes = sum(1 for h in image_detections if h['result'] == 'DEEPFAKE')
            img_real = len(image_detections) - img_deepfakes
            img_avg_conf = sum(h['confidence'] for h in image_detections) / len(image_detections)
            
            st.metric("Total", len(image_detections))
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Deepfakes", img_deepfakes)
            with col_b:
                st.metric("Real", img_real)
            st.metric("Avg Confidence", f"{img_avg_conf:.2f}%")
        else:
            st.info("No image detections yet")
    
    with col2:
        st.markdown("""
            <div style='background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                        padding: 2rem; border-radius: 15px; color: white;'>
                <h3 style='color: white; margin-bottom: 1rem;'>🎬 Video Detections</h3>
            </div>
        """, unsafe_allow_html=True)
        
        if len(video_detections) > 0:
            vid_deepfakes = sum(1 for h in video_detections if h['result'] == 'DEEPFAKE')
            vid_real = len(video_detections) - vid_deepfakes
            vid_avg_conf = sum(h['confidence'] for h in video_detections) / len(video_detections)
            
            st.metric("Total", len(video_detections))
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Deepfakes", vid_deepfakes)
            with col_b:
                st.metric("Real", vid_real)
            st.metric("Avg Confidence", f"{vid_avg_conf:.2f}%")
        else:
            st.info("No video detections yet")

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
    <div style='text-align: center; color: #95a5a6; padding: 2rem 0; border-top: 1px solid #e1e8ed;'>
        <p>DeepFake Detection System | History is stored in session state and will be cleared on browser refresh</p>
    </div>
""", unsafe_allow_html=True)
