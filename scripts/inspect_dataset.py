"""
Dataset inspection script to verify data integrity
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from src.utils import validate_image, logger
from collections import Counter
import random


def inspect_image_dataset(data_dir: Path):
    """Inspect and validate image dataset."""
    
    logger.info("="*60)
    logger.info("IMAGE DATASET INSPECTION")
    logger.info("="*60)
    logger.info(f"Dataset directory: {data_dir}")
    
    if not data_dir.exists():
        logger.error(f"Dataset directory not found: {data_dir}")
        return
    
    # Check each split
    for split in ['train', 'valid', 'test']:
        split_dir = data_dir / split
        
        if not split_dir.exists():
            logger.warning(f"Split directory not found: {split_dir}")
            continue
        
        logger.info(f"\n{split.upper()} Split:")
        logger.info("-"*60)
        
        # Check each class
        class_counts = {}
        invalid_images = []
        
        for class_name in ['real', 'fake']:
            class_dir = split_dir / class_name
            
            if not class_dir.exists():
                logger.warning(f"  Class directory not found: {class_dir}")
                continue
            
            # Count images
            image_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
            images = [
                f for f in class_dir.glob('*')
                if f.is_file() and f.suffix.lower() in image_extensions
            ]
            
            class_counts[class_name] = len(images)
            
            # Validate random sample
            if images:
                sample_size = min(10, len(images))
                sample = random.sample(images, sample_size)
                
                for img_path in sample:
                    if not validate_image(img_path):
                        invalid_images.append(img_path)
            
            logger.info(f"  {class_name.upper()}: {len(images)} images")
        
        # Report invalid images
        if invalid_images:
            logger.warning(f"\n  Invalid images found: {len(invalid_images)}")
            for img in invalid_images[:5]:
                logger.warning(f"    - {img}")
        else:
            logger.info(f"\n  ✅ All sampled images are valid")
        
        # Check balance
        if len(class_counts) == 2:
            real_count = class_counts.get('real', 0)
            fake_count = class_counts.get('fake', 0)
            total = real_count + fake_count
            
            if total > 0:
                real_pct = (real_count / total) * 100
                fake_pct = (fake_count / total) * 100
                
                logger.info(f"\n  Distribution:")
                logger.info(f"    Real: {real_pct:.1f}%")
                logger.info(f"    Fake: {fake_pct:.1f}%")
                
                if abs(real_pct - 50.0) > 10:
                    logger.warning(f"    ⚠️ Dataset is imbalanced!")
                else:
                    logger.info(f"    ✅ Dataset is balanced")


def inspect_video_dataset(data_dir: Path):
    """Inspect video dataset."""
    
    logger.info("\n" + "="*60)
    logger.info("VIDEO DATASET INSPECTION")
    logger.info("="*60)
    
    video_dir = data_dir / "test_sample_videos"
    metadata_file = data_dir / "metadata.json"
    
    if not video_dir.exists():
        logger.warning(f"Video directory not found: {video_dir}")
        return
    
    # Count videos
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv'}
    videos = [
        f for f in video_dir.glob('*')
        if f.is_file() and f.suffix.lower() in video_extensions
    ]
    
    logger.info(f"Video directory: {video_dir}")
    logger.info(f"Total video files: {len(videos)}")
    
    # Check metadata
    if metadata_file.exists():
        import json
        
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        logger.info(f"Metadata entries: {len(metadata)}")
        
        # Count labels
        labels = Counter(entry.get('label', 'UNKNOWN').upper() for entry in metadata.values())
        
        logger.info("\nLabel distribution:")
        for label, count in labels.items():
            pct = (count / len(metadata)) * 100
            logger.info(f"  {label}: {count} ({pct:.1f}%)")
    else:
        logger.warning(f"Metadata file not found: {metadata_file}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Inspect DeepFake Detection Dataset")
    parser.add_argument(
        '--data_dir',
        type=str,
        default='datasets/images/8020',
        help='Path to image dataset directory'
    )
    parser.add_argument(
        '--check_videos',
        action='store_true',
        help='Also check video dataset'
    )
    
    args = parser.parse_args()
    
    # Inspect image dataset
    data_dir = Path(args.data_dir)
    inspect_image_dataset(data_dir)
    
    # Inspect video dataset if requested
    if args.check_videos:
        video_dir = Path('datasets/videos')
        inspect_video_dataset(video_dir)
    
    logger.info("\n" + "="*60)
    logger.info("INSPECTION COMPLETE")
    logger.info("="*60)
