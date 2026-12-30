"""
Complete video processing pipeline for DeepFake detection
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging
from collections import Counter

from .frame_extractor import FrameExtractor
from .face_detector import FaceDetector
from .image_predictor import ImagePredictor

logger = logging.getLogger(__name__)


class VideoProcessor:
    """
    Complete pipeline for video deepfake detection.
    Extracts frames, detects faces, and classifies them.
    """
    
    def __init__(
        self,
        image_predictor: ImagePredictor,
        sampling_rate: int = 30,
        face_detection_method: str = 'haar',
        face_confidence_threshold: float = 0.5,
        min_face_size: int = 50
    ):
        """
        Initialize video processor.
        
        Args:
            image_predictor: Trained image predictor
            sampling_rate: Extract one frame every N frames
            face_detection_method: Face detection method
            face_confidence_threshold: Confidence threshold for face detection
            min_face_size: Minimum face size to consider
        """
        self.predictor = image_predictor
        self.frame_extractor = FrameExtractor(sampling_rate=sampling_rate)
        self.face_detector = FaceDetector(
            method=face_detection_method,
            confidence_threshold=face_confidence_threshold
        )
        self.min_face_size = min_face_size
        
        logger.info("VideoProcessor initialized")
    
    def process_video(
        self,
        video_path: Path,
        max_frames: Optional[int] = None,
        aggregate_method: str = 'majority'
    ) -> Dict:
        """
        Process a complete video file for deepfake detection.
        
        Args:
            video_path: Path to video file
            max_frames: Maximum number of frames to process
            aggregate_method: How to aggregate predictions ('majority', 'average', or 'weighted')
        
        Returns:
            Dictionary containing:
                - video_info: Video metadata
                - overall_prediction: Final video classification
                - overall_confidence: Confidence score
                - frame_results: List of per-frame results
                - suspicious_timestamps: List of suspicious moments
                - statistics: Processing statistics
        """
        logger.info(f"Processing video: {video_path.name}")
        
        # Get video information
        video_info = self.frame_extractor.get_video_info(video_path)
        logger.info(f"Video info: {video_info['frame_count']} frames, "
                   f"{video_info['fps']:.2f} fps, {video_info['duration']:.2f}s")
        
        # Extract and process frames
        frame_results = []
        fake_scores = []
        processed_frames = 0
        frames_with_faces = 0
        total_faces_detected = 0
        
        for frame_num, frame in self.frame_extractor.extract_frames_generator(
            video_path, max_frames
        ):
            # Process this frame
            result = self._process_frame(frame, frame_num, video_info['fps'])
            frame_results.append(result)
            processed_frames += 1
            
            if result['faces_detected'] > 0:
                frames_with_faces += 1
                total_faces_detected += result['faces_detected']
                
                # Collect fake scores for aggregation
                fake_scores.append(result['fake_probability'])
        
        logger.info(f"Processed {processed_frames} frames, "
                   f"{frames_with_faces} frames with faces, "
                   f"{total_faces_detected} total faces detected")
        
        # Aggregate predictions
        if not fake_scores:
            # No faces detected in any frame
            logger.warning("No faces detected in video")
            overall_prediction = "UNKNOWN"
            overall_confidence = 0.0
            is_fake = None
        else:
            overall_prediction, overall_confidence, is_fake = self._aggregate_predictions(
                frame_results, fake_scores, aggregate_method
            )
        
        # Identify suspicious timestamps
        suspicious_timestamps = self._identify_suspicious_frames(
            frame_results, video_info['fps'], threshold=0.7
        )
        
        # Compile statistics
        statistics = {
            'total_frames_processed': processed_frames,
            'frames_with_faces': frames_with_faces,
            'total_faces_detected': total_faces_detected,
            'avg_faces_per_frame': total_faces_detected / frames_with_faces if frames_with_faces > 0 else 0,
            'suspicious_frame_count': len(suspicious_timestamps),
            'frames_analyzed_percentage': (frames_with_faces / processed_frames * 100) if processed_frames > 0 else 0
        }
        
        result = {
            'video_path': str(video_path),
            'video_info': video_info,
            'overall_prediction': overall_prediction,
            'overall_confidence': overall_confidence,
            'is_fake': is_fake,
            'frame_results': frame_results,
            'suspicious_timestamps': suspicious_timestamps,
            'statistics': statistics
        }
        
        logger.info(f"Video analysis complete: {overall_prediction} "
                   f"(confidence: {overall_confidence:.2f}%)")
        
        return result
    
    def _process_frame(
        self,
        frame: np.ndarray,
        frame_number: int,
        fps: float
    ) -> Dict:
        """
        Process a single frame: detect faces and classify.
        
        Returns:
            Dictionary with frame analysis results
        """
        timestamp = frame_number / fps if fps > 0 else 0
        
        # Detect faces in frame
        faces = self.face_detector.detect_faces(frame)
        
        # Filter faces by minimum size
        valid_faces = [
            (x, y, w, h) for x, y, w, h in faces
            if w >= self.min_face_size and h >= self.min_face_size
        ]
        
        if not valid_faces:
            # No valid faces detected
            return {
                'frame_number': frame_number,
                'timestamp': timestamp,
                'faces_detected': 0,
                'predictions': [],
                'fake_probability': 0.0,
                'has_fake_face': False
            }
        
        # Process each detected face
        predictions = []
        fake_probabilities = []
        
        for bbox in valid_faces:
            # Extract face ROI
            face_roi = self.face_detector.extract_face_roi(frame, bbox, margin=0.2)
            
            if face_roi is None:
                continue
            
            # Convert BGR to RGB for prediction
            face_rgb = cv2.cvtColor(face_roi, cv2.COLOR_BGR2RGB)
            
            # Predict
            pred = self.predictor.predict(face_rgb)
            
            predictions.append({
                'bbox': bbox,
                'prediction': pred['prediction'],
                'confidence': pred['confidence'],
                'probabilities': pred['probabilities'],
                'is_fake': pred['is_fake']
            })
            
            # Get fake probability
            fake_prob = pred['probabilities'].get('fake', 0.0)
            fake_probabilities.append(fake_prob)
        
        # Aggregate face predictions in this frame
        if fake_probabilities:
            avg_fake_prob = np.mean(fake_probabilities)
            has_fake = any(p['is_fake'] for p in predictions)
        else:
            avg_fake_prob = 0.0
            has_fake = False
        
        return {
            'frame_number': frame_number,
            'timestamp': timestamp,
            'faces_detected': len(predictions),
            'predictions': predictions,
            'fake_probability': avg_fake_prob,
            'has_fake_face': has_fake
        }
    
    def _aggregate_predictions(
        self,
        frame_results: List[Dict],
        fake_scores: List[float],
        method: str = 'majority'
    ) -> Tuple[str, float, bool]:
        """
        Aggregate frame-level predictions into video-level prediction.
        
        Args:
            frame_results: List of frame analysis results
            fake_scores: List of fake probability scores
            method: Aggregation method
        
        Returns:
            (prediction, confidence, is_fake)
        """
        if not fake_scores:
            return "UNKNOWN", 0.0, None
        
        if method == 'average':
            # Average of fake probabilities
            avg_fake_prob = np.mean(fake_scores)
            is_fake = avg_fake_prob > 50.0
            prediction = "FAKE" if is_fake else "REAL"
            confidence = avg_fake_prob if is_fake else (100.0 - avg_fake_prob)
            
        elif method == 'majority':
            # Majority vote
            fake_count = sum(1 for score in fake_scores if score > 50.0)
            real_count = len(fake_scores) - fake_count
            is_fake = fake_count > real_count
            prediction = "FAKE" if is_fake else "REAL"
            
            # Confidence is the percentage of frames that agree
            confidence = (fake_count / len(fake_scores) * 100) if is_fake else (real_count / len(fake_scores) * 100)
            
        elif method == 'weighted':
            # Weighted by confidence
            weighted_sum = 0
            total_weight = 0
            
            for result in frame_results:
                if result['predictions']:
                    for pred in result['predictions']:
                        weight = pred['confidence'] / 100.0
                        fake_val = 1.0 if pred['is_fake'] else 0.0
                        weighted_sum += fake_val * weight
                        total_weight += weight
            
            if total_weight > 0:
                weighted_fake_prob = (weighted_sum / total_weight) * 100
                is_fake = weighted_fake_prob > 50.0
                prediction = "FAKE" if is_fake else "REAL"
                confidence = weighted_fake_prob if is_fake else (100.0 - weighted_fake_prob)
            else:
                return "UNKNOWN", 0.0, None
        
        else:
            raise ValueError(f"Unknown aggregation method: {method}")
        
        return prediction, confidence, is_fake
    
    def _identify_suspicious_frames(
        self,
        frame_results: List[Dict],
        fps: float,
        threshold: float = 0.7
    ) -> List[Dict]:
        """
        Identify frames with high fake probability as suspicious.
        
        Args:
            frame_results: List of frame results
            fps: Video FPS
            threshold: Threshold for considering a frame suspicious (0-1)
        
        Returns:
            List of suspicious frame information
        """
        suspicious = []
        
        for result in frame_results:
            if result['fake_probability'] / 100.0 >= threshold and result['faces_detected'] > 0:
                suspicious.append({
                    'frame_number': result['frame_number'],
                    'timestamp': result['timestamp'],
                    'fake_probability': result['fake_probability'],
                    'faces_detected': result['faces_detected']
                })
        
        # Sort by fake probability (descending)
        suspicious.sort(key=lambda x: x['fake_probability'], reverse=True)
        
        return suspicious


def process_video_file(
    video_path: Path,
    checkpoint_path: Path,
    sampling_rate: int = 30,
    max_frames: Optional[int] = None,
    class_names: list = None
) -> Dict:
    """
    Convenience function to process a single video file.
    
    Args:
        video_path: Path to video file
        checkpoint_path: Path to model checkpoint
        sampling_rate: Frame sampling rate
        max_frames: Maximum frames to process
        class_names: Class names for prediction
    
    Returns:
        Video analysis results
    """
    # Create predictor
    predictor = ImagePredictor(checkpoint_path, class_names)
    
    # Create processor
    processor = VideoProcessor(predictor, sampling_rate=sampling_rate)
    
    # Process video
    return processor.process_video(video_path, max_frames=max_frames)


if __name__ == "__main__":
    # Test video processor
    print("VideoProcessor module loaded successfully!")
    print("To test video processing, provide a checkpoint and video file.")
