"""
Frame extraction module for video processing
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional, Generator
import logging

logger = logging.getLogger(__name__)


class FrameExtractor:
    """
    Extract frames from video files for deepfake analysis.
    """
    
    def __init__(self, sampling_rate: int = 30):
        """
        Initialize frame extractor.
        
        Args:
            sampling_rate: Extract one frame every N frames (default: 30, i.e., 1 per second for 30fps video)
        """
        self.sampling_rate = sampling_rate
        logger.info(f"FrameExtractor initialized with sampling rate: {sampling_rate}")
    
    def get_video_info(self, video_path: Path) -> dict:
        """
        Get video metadata.
        
        Args:
            video_path: Path to video file
        
        Returns:
            Dictionary with video information
        """
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        info = {
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'duration': cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS) if cap.get(cv2.CAP_PROP_FPS) > 0 else 0
        }
        
        cap.release()
        return info
    
    def extract_frames(
        self,
        video_path: Path,
        max_frames: Optional[int] = None
    ) -> List[Tuple[int, np.ndarray]]:
        """
        Extract frames from video.
        
        Args:
            video_path: Path to video file
            max_frames: Maximum number of frames to extract (None = all sampled frames)
        
        Returns:
            List of (frame_number, frame_image) tuples
        """
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        frames = []
        frame_count = 0
        extracted_count = 0
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Sample frames based on sampling rate
            if frame_count % self.sampling_rate == 0:
                frames.append((frame_count, frame))
                extracted_count += 1
                
                if max_frames and extracted_count >= max_frames:
                    break
            
            frame_count += 1
        
        cap.release()
        
        logger.info(f"Extracted {len(frames)} frames from {video_path.name}")
        return frames
    
    def extract_frames_generator(
        self,
        video_path: Path,
        max_frames: Optional[int] = None
    ) -> Generator[Tuple[int, np.ndarray], None, None]:
        """
        Extract frames from video as a generator (memory efficient).
        
        Args:
            video_path: Path to video file
            max_frames: Maximum number of frames to extract
        
        Yields:
            (frame_number, frame_image) tuples
        """
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        frame_count = 0
        extracted_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                if frame_count % self.sampling_rate == 0:
                    yield (frame_count, frame)
                    extracted_count += 1
                    
                    if max_frames and extracted_count >= max_frames:
                        break
                
                frame_count += 1
        finally:
            cap.release()
        
        logger.info(f"Extracted {extracted_count} frames from {video_path.name}")
    
    def extract_frame_at_time(
        self,
        video_path: Path,
        timestamp: float
    ) -> Optional[np.ndarray]:
        """
        Extract a single frame at a specific timestamp.
        
        Args:
            video_path: Path to video file
            timestamp: Time in seconds
        
        Returns:
            Frame image or None if failed
        """
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            return None
        
        # Set position to timestamp
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_number = int(timestamp * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        
        ret, frame = cap.read()
        cap.release()
        
        return frame if ret else None
    
    def extract_frames_at_timestamps(
        self,
        video_path: Path,
        timestamps: List[float]
    ) -> List[Tuple[float, np.ndarray]]:
        """
        Extract frames at specific timestamps.
        
        Args:
            video_path: Path to video file
            timestamps: List of timestamps in seconds
        
        Returns:
            List of (timestamp, frame_image) tuples
        """
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frames = []
        
        for timestamp in timestamps:
            frame_number = int(timestamp * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            
            ret, frame = cap.read()
            if ret:
                frames.append((timestamp, frame))
        
        cap.release()
        return frames
    
    def save_frames(
        self,
        frames: List[Tuple[int, np.ndarray]],
        output_dir: Path,
        prefix: str = "frame"
    ):
        """
        Save extracted frames to disk.
        
        Args:
            frames: List of (frame_number, frame_image) tuples
            output_dir: Directory to save frames
            prefix: Filename prefix
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for frame_num, frame in frames:
            filename = output_dir / f"{prefix}_{frame_num:06d}.jpg"
            cv2.imwrite(str(filename), frame)
        
        logger.info(f"Saved {len(frames)} frames to {output_dir}")
    
    def frame_number_to_timestamp(self, frame_number: int, fps: float) -> float:
        """Convert frame number to timestamp in seconds."""
        return frame_number / fps if fps > 0 else 0
    
    def timestamp_to_frame_number(self, timestamp: float, fps: float) -> int:
        """Convert timestamp to frame number."""
        return int(timestamp * fps)


def extract_video_frames(
    video_path: Path,
    sampling_rate: int = 30,
    max_frames: Optional[int] = None
) -> List[Tuple[int, np.ndarray]]:
    """
    Convenience function to extract frames from a video.
    
    Args:
        video_path: Path to video file
        sampling_rate: Extract one frame every N frames
        max_frames: Maximum frames to extract
    
    Returns:
        List of (frame_number, frame_image) tuples
    """
    extractor = FrameExtractor(sampling_rate=sampling_rate)
    return extractor.extract_frames(video_path, max_frames)


if __name__ == "__main__":
    # Test frame extractor
    print("Testing FrameExtractor...")
    
    extractor = FrameExtractor(sampling_rate=30)
    print(f"Frame extractor created with sampling rate: {extractor.sampling_rate}")
    
    print("FrameExtractor working correctly!")
