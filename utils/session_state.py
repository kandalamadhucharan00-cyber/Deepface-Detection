"""
Session State Management for DeepFake Detection System
"""

import streamlit as st
from datetime import datetime
from typing import Dict, List, Any


def initialize_session_state():
    """Initialize all session state variables"""
    
    # Detection history
    if 'detection_history' not in st.session_state:
        st.session_state.detection_history = []
    
    # Statistics
    if 'total_images_analyzed' not in st.session_state:
        st.session_state.total_images_analyzed = 0
    
    if 'total_videos_analyzed' not in st.session_state:
        st.session_state.total_videos_analyzed = 0
    
    if 'total_real_detections' not in st.session_state:
        st.session_state.total_real_detections = 0
    
    if 'total_fake_detections' not in st.session_state:
        st.session_state.total_fake_detections = 0
    
    # Current detection results
    if 'current_image_result' not in st.session_state:
        st.session_state.current_image_result = None
    
    if 'current_video_result' not in st.session_state:
        st.session_state.current_video_result = None
    
    # Model loaded status
    if 'model_loaded' not in st.session_state:
        st.session_state.model_loaded = False


def add_detection_to_history(
    filename: str,
    file_type: str,
    prediction: str,
    confidence: float,
    processing_time: float,
    additional_data: Dict[str, Any] = None
):
    """Add a detection result to history"""
    
    detection_id = len(st.session_state.detection_history) + 1
    
    record = {
        'id': detection_id,
        'filename': filename,
        'type': file_type,
        'prediction': prediction,
        'confidence': confidence,
        'timestamp': datetime.now(),
        'processing_time': processing_time
    }
    
    if additional_data:
        record.update(additional_data)
    
    st.session_state.detection_history.append(record)
    
    # Update statistics
    if file_type.lower() == 'image':
        st.session_state.total_images_analyzed += 1
    elif file_type.lower() == 'video':
        st.session_state.total_videos_analyzed += 1
    
    if prediction == 'REAL':
        st.session_state.total_real_detections += 1
    elif prediction == 'FAKE':
        st.session_state.total_fake_detections += 1


def get_detection_history() -> List[Dict]:
    """Get all detection history"""
    return st.session_state.detection_history


def clear_detection_history():
    """Clear all detection history and reset statistics"""
    st.session_state.detection_history = []
    st.session_state.total_images_analyzed = 0
    st.session_state.total_videos_analyzed = 0
    st.session_state.total_real_detections = 0
    st.session_state.total_fake_detections = 0


def get_statistics() -> Dict[str, int]:
    """Get current statistics"""
    return {
        'total_images': st.session_state.total_images_analyzed,
        'total_videos': st.session_state.total_videos_analyzed,
        'total_real': st.session_state.total_real_detections,
        'total_fake': st.session_state.total_fake_detections,
        'total_detections': st.session_state.total_images_analyzed + st.session_state.total_videos_analyzed
    }


def filter_history(file_type: str = None, prediction: str = None) -> List[Dict]:
    """Filter detection history"""
    history = st.session_state.detection_history
    
    if file_type:
        history = [h for h in history if h['type'].lower() == file_type.lower()]
    
    if prediction:
        history = [h for h in history if h['prediction'] == prediction]
    
    return history
