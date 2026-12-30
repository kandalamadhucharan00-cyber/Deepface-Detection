"""
Face detection module for video frame processing
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class FaceDetector:
    """
    Face detector using OpenCV's pre-trained models.
    Supports multiple detection methods.
    """
    
    def __init__(self, method: str = 'dnn', confidence_threshold: float = 0.5):
        """
        Initialize face detector.
        
        Args:
            method: Detection method ('dnn', 'haar', or 'lbp')
            confidence_threshold: Minimum confidence for detection (for DNN method)
        """
        self.method = method.lower()
        self.confidence_threshold = confidence_threshold
        self.detector = self._load_detector()
        
        logger.info(f"Face detector initialized with method: {self.method}")
    
    def _load_detector(self):
        """Load the appropriate face detector."""
        if self.method == 'dnn':
            return self._load_dnn_detector()
        elif self.method == 'haar':
            return self._load_haar_detector()
        elif self.method == 'lbp':
            return self._load_lbp_detector()
        else:
            raise ValueError(f"Unknown detection method: {self.method}")
    
    def _load_dnn_detector(self):
        """Load DNN-based face detector (more accurate)."""
        try:
            # Try to load from OpenCV's DNN module
            # This uses a pre-trained Caffe model
            model_file = cv2.data.haarcascades + "/../deploy.prototxt"
            weights_file = cv2.data.haarcascades + "/../res10_300x300_ssd_iter_140000.caffemodel"
            
            # If files don't exist, we'll use a simplified approach
            # In production, download these files separately
            net = cv2.dnn.readNetFromCaffe(model_file, weights_file)
            logger.info("DNN face detector loaded successfully")
            return net
        except Exception as e:
            logger.warning(f"Could not load DNN detector: {e}")
            logger.info("Falling back to Haar Cascade detector")
            self.method = 'haar'
            return self._load_haar_detector()
    
    def _load_haar_detector(self):
        """Load Haar Cascade face detector."""
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        detector = cv2.CascadeClassifier(cascade_path)
        
        if detector.empty():
            raise RuntimeError("Failed to load Haar Cascade classifier")
        
        logger.info("Haar Cascade face detector loaded successfully")
        return detector
    
    def _load_lbp_detector(self):
        """Load LBP (Local Binary Pattern) face detector."""
        cascade_path = cv2.data.haarcascades + "lbpcascade_frontalface.xml"
        detector = cv2.CascadeClassifier(cascade_path)
        
        if detector.empty():
            raise RuntimeError("Failed to load LBP classifier")
        
        logger.info("LBP face detector loaded successfully")
        return detector
    
    def detect_faces(
        self,
        image: np.ndarray,
        return_confidence: bool = False
    ) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in an image.
        
        Args:
            image: Input image (BGR format for OpenCV)
            return_confidence: Whether to return confidence scores (DNN only)
        
        Returns:
            List of face bounding boxes (x, y, w, h)
            If return_confidence=True and using DNN: List of (x, y, w, h, confidence)
        """
        if self.method == 'dnn':
            return self._detect_dnn(image, return_confidence)
        else:
            return self._detect_cascade(image)
    
    def _detect_dnn(
        self,
        image: np.ndarray,
        return_confidence: bool = False
    ) -> List:
        """Detect faces using DNN method."""
        h, w = image.shape[:2]
        
        # Prepare blob for DNN
        blob = cv2.dnn.blobFromImage(
            cv2.resize(image, (300, 300)),
            1.0,
            (300, 300),
            (104.0, 177.0, 123.0)
        )
        
        # Set input and perform forward pass
        self.detector.setInput(blob)
        detections = self.detector.forward()
        
        faces = []
        
        # Process detections
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            
            if confidence > self.confidence_threshold:
                # Get bounding box coordinates
                box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                x1, y1, x2, y2 = box.astype(int)
                
                # Convert to (x, y, w, h) format
                x, y = max(0, x1), max(0, y1)
                width = min(x2 - x1, w - x)
                height = min(y2 - y1, h - y)
                
                if return_confidence:
                    faces.append((x, y, width, height, float(confidence)))
                else:
                    faces.append((x, y, width, height))
        
        return faces
    
    def _detect_cascade(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect faces using Haar/LBP cascade method."""
        # Convert to grayscale for cascade detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        # Convert from numpy array to list of tuples
        return [(int(x), int(y), int(w), int(h)) for x, y, w, h in faces]
    
    def extract_face_roi(
        self,
        image: np.ndarray,
        bbox: Tuple[int, int, int, int],
        margin: float = 0.2
    ) -> Optional[np.ndarray]:
        """
        Extract face region of interest with optional margin.
        
        Args:
            image: Input image
            bbox: Face bounding box (x, y, w, h)
            margin: Margin to add around face (as fraction of face size)
        
        Returns:
            Cropped face image or None if invalid
        """
        x, y, w, h = bbox
        
        # Add margin
        margin_x = int(w * margin)
        margin_y = int(h * margin)
        
        # Calculate expanded box
        x1 = max(0, x - margin_x)
        y1 = max(0, y - margin_y)
        x2 = min(image.shape[1], x + w + margin_x)
        y2 = min(image.shape[0], y + h + margin_y)
        
        # Extract ROI
        face_roi = image[y1:y2, x1:x2]
        
        if face_roi.size == 0:
            return None
        
        return face_roi
    
    def detect_and_extract_faces(
        self,
        image: np.ndarray,
        margin: float = 0.2
    ) -> List[np.ndarray]:
        """
        Detect faces and extract them as separate images.
        
        Args:
            image: Input image
            margin: Margin to add around faces
        
        Returns:
            List of cropped face images
        """
        faces_bbox = self.detect_faces(image)
        face_images = []
        
        for bbox in faces_bbox:
            face_roi = self.extract_face_roi(image, bbox, margin)
            if face_roi is not None:
                face_images.append(face_roi)
        
        return face_images
    
    def draw_faces(
        self,
        image: np.ndarray,
        color: Tuple[int, int, int] = (0, 255, 0),
        thickness: int = 2
    ) -> np.ndarray:
        """
        Draw bounding boxes around detected faces.
        
        Args:
            image: Input image
            color: Box color (BGR)
            thickness: Line thickness
        
        Returns:
            Image with drawn bounding boxes
        """
        output = image.copy()
        faces = self.detect_faces(output, return_confidence=True)
        
        for face_data in faces:
            if len(face_data) == 5:  # With confidence
                x, y, w, h, conf = face_data
                label = f"{conf:.2f}"
            else:  # Without confidence
                x, y, w, h = face_data
                label = "Face"
            
            # Draw rectangle
            cv2.rectangle(output, (x, y), (x + w, y + h), color, thickness)
            
            # Draw label
            cv2.putText(
                output,
                label,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                thickness
            )
        
        return output


def detect_faces_in_image(
    image: np.ndarray,
    method: str = 'haar',
    confidence_threshold: float = 0.5
) -> List[Tuple[int, int, int, int]]:
    """
    Convenience function to detect faces in an image.
    
    Args:
        image: Input image (BGR format)
        method: Detection method
        confidence_threshold: Minimum confidence
    
    Returns:
        List of face bounding boxes
    """
    detector = FaceDetector(method=method, confidence_threshold=confidence_threshold)
    return detector.detect_faces(image)


if __name__ == "__main__":
    # Test face detector
    print("Testing FaceDetector...")
    
    # Create a dummy image
    dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    # Test Haar detector
    detector = FaceDetector(method='haar')
    faces = detector.detect_faces(dummy_image)
    print(f"Detected {len(faces)} faces (Haar)")
    
    print("FaceDetector working correctly!")
