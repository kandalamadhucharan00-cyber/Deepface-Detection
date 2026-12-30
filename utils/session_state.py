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
    filename: str = None,
    file_type: str = None,
    detection_type: str = None,
    prediction: str = None,
    result: str = None,
    confidence: float = 0.0,
    processing_time: float = 0.0,
    additional_data: Dict[str, Any] = None,
    **kwargs
):
    """
    Add a detection result to history
    Supports multiple parameter naming conventions for compatibility
    """
    
    # Handle alternative parameter names
    if detection_type and not file_type:
        file_type = detection_type
    if result and not prediction:
        prediction = result
    
    # Validate required fields
    if not filename:
        filename = "Unknown"
    if not file_type:
        file_type = "Unknown"
    if not prediction:
        prediction = "Unknown"
    
    detection_id = len(st.session_state.detection_history) + 1
    
    record = {
        'id': detection_id,
        'filename': filename,
        'detection_type': file_type,
        'result': prediction,
        'confidence': confidence,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'processing_time': processing_time
    }
    
    if additional_data:
        record.update(additional_data)
    
    # Add any extra kwargs
    record.update(kwargs)
    
    st.session_state.detection_history.append(record)
    
    # Update statistics
    if file_type.lower() == 'image':
        st.session_state.total_images_analyzed += 1
    elif file_type.lower() == 'video':
        st.session_state.total_videos_analyzed += 1
    
    if prediction.upper() == 'REAL':
        st.session_state.total_real_detections += 1
    elif prediction.upper() == 'FAKE' or prediction.upper() == 'DEEPFAKE':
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
    total_detections = st.session_state.total_images_analyzed + st.session_state.total_videos_analyzed
    
    return {
        'total_detections': total_detections,
        'image_count': st.session_state.total_images_analyzed,
        'video_count': st.session_state.total_videos_analyzed,
        'deepfake_count': st.session_state.total_fake_detections,
        'real_count': st.session_state.total_real_detections,
        'avg_confidence': 0.0 if total_detections == 0 else sum(h['confidence'] for h in st.session_state.detection_history) / total_detections
    }


def filter_history(detection_type: str = None, result: str = None, min_confidence: float = 0.0) -> List[Dict]:
    """
    Filter detection history
    
    Args:
        detection_type: Filter by type (Image, Video) or None for all
        result: Filter by result (REAL, DEEPFAKE) or None for all
        min_confidence: Minimum confidence threshold
    
    Returns:
        Filtered history list
    """
    history = st.session_state.detection_history.copy()
    
    if detection_type:
        history = [h for h in history if h.get('detection_type', '').lower() == detection_type.lower()]
    
    if result:
        history = [h for h in history if h.get('result', '').upper() == result.upper()]
    
    if min_confidence > 0:
        history = [h for h in history if h.get('confidence', 0) >= min_confidence]
    
    return history
