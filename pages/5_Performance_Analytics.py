import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.styles import apply_custom_css, create_divider, create_metric_card
from utils.session_state import initialize_session_state, get_detection_history, get_statistics

# Page config
st.set_page_config(
    page_title="Performance Analytics - DeepFake Detector",
    page_icon="📈",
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
            📈 Performance Analytics
        </h1>
        <p style='color: #6c757d; font-size: 1.2rem;'>
            Visualize and analyze detection patterns and system performance
        </p>
    </div>
""", unsafe_allow_html=True)

create_divider()

# Get data
history = get_detection_history()
stats = get_statistics()

if len(history) == 0:
    st.markdown("""
        <div style='background: white; padding: 4rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;
                    text-align: center;'>
            <h2 style='color: #6c757d; margin-bottom: 1rem;'>📊 No Analytics Data</h2>
            <p style='color: #95a5a6; font-size: 1.1rem;'>
                Perform some detections to see analytics and insights.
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
    # Key metrics
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>📊 Key Performance Metrics</h2>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        create_metric_card("🔍 Total Scans", str(stats['total_detections']), "primary")
    with col2:
        create_metric_card("🎭 Deepfakes", str(stats['deepfake_count']), "danger")
    with col3:
        create_metric_card("✅ Real Media", str(stats['real_count']), "success")
    with col4:
        create_metric_card("🎯 Avg Confidence", f"{stats['avg_confidence']:.1f}%", "primary")
    with col5:
        detection_rate = (stats['deepfake_count'] / stats['total_detections'] * 100) if stats['total_detections'] > 0 else 0
        create_metric_card("⚠️ Fake Rate", f"{detection_rate:.1f}%", "warning")
    
    # Charts section
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Create DataFrame for analysis
    df = pd.DataFrame(history)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Row 1: Detection Distribution
    col1, col2 = st.columns(2, gap="large")
    
    with col1:
        st.markdown("""
            <div style='background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                <h3 style='color: #2c3e50; margin-bottom: 1rem;'>🥧 Detection Results Distribution</h3>
            </div>
        """, unsafe_allow_html=True)
        
        # Pie chart
        fig, ax = plt.subplots(figsize=(8, 6))
        
        result_counts = df['result'].value_counts()
        colors = ['#11998e', '#eb3349']  # Green for Real, Red for Fake
        
        # Create explode tuple matching the number of categories
        explode = tuple(0.05 for _ in range(len(result_counts)))
        
        ax.pie(
            result_counts.values,
            labels=result_counts.index,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors[:len(result_counts)],
            explode=explode,
            shadow=True,
            textprops={'fontsize': 12, 'weight': 'bold'}
        )
        ax.set_title('Detection Results Distribution', fontsize=14, weight='bold', pad=20)
        
        st.pyplot(fig)
        plt.close()
    
    with col2:
        st.markdown("""
            <div style='background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                <h3 style='color: #2c3e50; margin-bottom: 1rem;'>📊 Detection Type Breakdown</h3>
            </div>
        """, unsafe_allow_html=True)
        
        # Bar chart
        fig, ax = plt.subplots(figsize=(8, 6))
        
        type_counts = df['detection_type'].value_counts()
        colors_bar = ['#667eea', '#764ba2']
        
        bars = ax.bar(type_counts.index, type_counts.values, color=colors_bar, alpha=0.8, edgecolor='black')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=12, weight='bold')
        
        ax.set_xlabel('Detection Type', fontsize=12, weight='bold')
        ax.set_ylabel('Count', fontsize=12, weight='bold')
        ax.set_title('Detections by Type', fontsize=14, weight='bold', pad=20)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        
        st.pyplot(fig)
        plt.close()
    
    # Row 2: Confidence Analysis
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2, gap="large")
    
    with col1:
        st.markdown("""
            <div style='background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                <h3 style='color: #2c3e50; margin-bottom: 1rem;'>📈 Confidence Distribution</h3>
            </div>
        """, unsafe_allow_html=True)
        
        # Histogram
        fig, ax = plt.subplots(figsize=(8, 6))
        
        ax.hist(df['confidence'], bins=20, color='#667eea', alpha=0.7, edgecolor='black')
        ax.axvline(df['confidence'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["confidence"].mean():.1f}%')
        
        ax.set_xlabel('Confidence (%)', fontsize=12, weight='bold')
        ax.set_ylabel('Frequency', fontsize=12, weight='bold')
        ax.set_title('Confidence Score Distribution', fontsize=14, weight='bold', pad=20)
        ax.legend()
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        
        st.pyplot(fig)
        plt.close()
    
    with col2:
        st.markdown("""
            <div style='background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
                <h3 style='color: #2c3e50; margin-bottom: 1rem;'>🎯 Confidence by Result</h3>
            </div>
        """, unsafe_allow_html=True)
        
        # Box plot
        fig, ax = plt.subplots(figsize=(8, 6))
        
        deepfake_conf = df[df['result'] == 'DEEPFAKE']['confidence'].values
        real_conf = df[df['result'] == 'REAL']['confidence'].values
        
        box_data = [deepfake_conf, real_conf]
        positions = [1, 2]
        labels = ['DEEPFAKE', 'REAL']
        
        bp = ax.boxplot(box_data, positions=positions, labels=labels, patch_artist=True,
                       widths=0.6, showmeans=True,
                       boxprops=dict(facecolor='lightblue', alpha=0.7),
                       medianprops=dict(color='red', linewidth=2),
                       meanprops=dict(marker='D', markerfacecolor='green', markersize=8))
        
        ax.set_ylabel('Confidence (%)', fontsize=12, weight='bold')
        ax.set_title('Confidence Score by Detection Result', fontsize=14, weight='bold', pad=20)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        
        st.pyplot(fig)
        plt.close()
    
    # Row 3: Timeline Analysis
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h3 style='color: #2c3e50; margin-bottom: 1rem;'>📅 Detection Timeline</h3>
        </div>
    """, unsafe_allow_html=True)
    
    # Line chart showing detections over time
    fig, ax = plt.subplots(figsize=(14, 6))
    
    df_sorted = df.sort_values('timestamp')
    df_sorted['detection_number'] = range(1, len(df_sorted) + 1)
    
    # Plot confidence over time
    ax.plot(df_sorted['detection_number'], df_sorted['confidence'], 
           marker='o', linestyle='-', linewidth=2, markersize=6, color='#667eea', label='Confidence')
    
    # Color code by result
    deepfakes = df_sorted[df_sorted['result'] == 'DEEPFAKE']
    reals = df_sorted[df_sorted['result'] == 'REAL']
    
    ax.scatter(deepfakes['detection_number'], deepfakes['confidence'], 
              color='red', s=100, alpha=0.6, label='Deepfake', zorder=5)
    ax.scatter(reals['detection_number'], reals['confidence'], 
              color='green', s=100, alpha=0.6, label='Real', zorder=5)
    
    ax.set_xlabel('Detection Number', fontsize=12, weight='bold')
    ax.set_ylabel('Confidence (%)', fontsize=12, weight='bold')
    ax.set_title('Detection Confidence Over Time', fontsize=14, weight='bold', pad=20)
    ax.legend()
    ax.grid(True, alpha=0.3, linestyle='--')
    
    st.pyplot(fig)
    plt.close()
    
    # Statistical Summary
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>📊 Statistical Summary</h2>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 2rem; border-radius: 15px; color: white;'>
                <h3 style='color: white; margin-bottom: 1rem;'>🎭 Deepfake Statistics</h3>
            </div>
        """, unsafe_allow_html=True)
        
        if len(deepfake_conf) > 0:
            st.metric("Count", len(deepfake_conf))
            st.metric("Avg Confidence", f"{np.mean(deepfake_conf):.2f}%")
            st.metric("Min Confidence", f"{np.min(deepfake_conf):.2f}%")
            st.metric("Max Confidence", f"{np.max(deepfake_conf):.2f}%")
            st.metric("Std Deviation", f"{np.std(deepfake_conf):.2f}%")
        else:
            st.info("No deepfake detections")
    
    with col2:
        st.markdown("""
            <div style='background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                        padding: 2rem; border-radius: 15px; color: white;'>
                <h3 style='color: white; margin-bottom: 1rem;'>✅ Real Media Statistics</h3>
            </div>
        """, unsafe_allow_html=True)
        
        if len(real_conf) > 0:
            st.metric("Count", len(real_conf))
            st.metric("Avg Confidence", f"{np.mean(real_conf):.2f}%")
            st.metric("Min Confidence", f"{np.min(real_conf):.2f}%")
            st.metric("Max Confidence", f"{np.max(real_conf):.2f}%")
            st.metric("Std Deviation", f"{np.std(real_conf):.2f}%")
        else:
            st.info("No real media detections")
    
    # Insights
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e1e8ed;'>
            <h2 style='color: #2c3e50; margin-bottom: 1.5rem;'>💡 Insights & Recommendations</h2>
        </div>
    """, unsafe_allow_html=True)
    
    # Generate insights
    insights = []
    
    if stats['avg_confidence'] >= 85:
        insights.append("✅ **High Model Confidence:** The model is performing with high confidence across detections.")
    elif stats['avg_confidence'] < 70:
        insights.append("⚠️ **Lower Confidence Detected:** Some detections have moderate confidence. Consider reviewing uncertain cases manually.")
    
    if detection_rate > 60:
        insights.append("🚨 **High Deepfake Rate:** More than 60% of analyzed media are detected as deepfakes.")
    elif detection_rate < 20:
        insights.append("✅ **Low Deepfake Rate:** Most analyzed media appears authentic.")
    
    if stats['image_count'] > stats['video_count'] * 3:
        insights.append("🖼️ **Image-Heavy Usage:** Most detections are image-based. Consider video analysis for comprehensive verification.")
    elif stats['video_count'] > stats['image_count'] * 2:
        insights.append("🎬 **Video-Focused Analysis:** Strong focus on video detection, which provides more comprehensive results.")
    
    if len(history) >= 20:
        recent_20 = history[-20:]
        recent_fake_rate = sum(1 for h in recent_20 if h['result'] == 'DEEPFAKE') / len(recent_20) * 100
        overall_fake_rate = detection_rate
        
        if recent_fake_rate > overall_fake_rate + 15:
            insights.append("📈 **Trend Alert:** Recent detections show increased deepfake rate compared to historical average.")
        elif recent_fake_rate < overall_fake_rate - 15:
            insights.append("📉 **Trend Alert:** Recent detections show decreased deepfake rate compared to historical average.")
    
    if not insights:
        insights.append("📊 **Balanced Performance:** Detection patterns are consistent and within normal ranges.")
    
    for insight in insights:
        st.markdown(f"""
            <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 10px; 
                        border-left: 4px solid #667eea; margin-bottom: 1rem;'>
                <p style='color: #2c3e50; margin: 0; font-size: 1.1rem;'>{insight}</p>
            </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
    <div style='text-align: center; color: #95a5a6; padding: 2rem 0; border-top: 1px solid #e1e8ed;'>
        <p>DeepFake Detection System | Analytics based on session data</p>
    </div>
""", unsafe_allow_html=True)
