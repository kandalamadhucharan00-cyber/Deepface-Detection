"""
Utility modules for the DeepFake Detection System
"""

from .session_state import (
    initialize_session_state,
    add_detection_to_history,
    get_detection_history,
    clear_detection_history,
    get_statistics,
    filter_history
)

from .report_generator import (
    generate_image_report,
    generate_video_report
)

from .model_utils import (
    load_model,
    predict_image,
    predict_batch
)

from .visualization import (
    generate_gradcam_visualization,
    create_detection_proof_image,
    generate_attention_map
)

__all__ = [
    'initialize_session_state',
    'add_detection_to_history',
    'get_detection_history',
    'clear_detection_history',
    'get_statistics',
    'filter_history',
    'generate_image_report',
    'generate_video_report',
    'load_model',
    'predict_image',
    'predict_batch',
    'generate_gradcam_visualization',
    'create_detection_proof_image',
    'generate_attention_map'
]

__version__ = "2.0.0"
