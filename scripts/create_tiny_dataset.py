"""
Create a tiny subset of the dataset for ultra-fast training (testing purposes)
"""

import shutil
from pathlib import Path
import random


def create_tiny_dataset(source_dir, target_dir, images_per_class=50):
    """
    Create a tiny dataset with just a few images per class.
    
    Args:
        source_dir: Source dataset directory (e.g., datasets/images/8020)
        target_dir: Target directory for tiny dataset (e.g., datasets/images/tiny)
        images_per_class: Number of images per class per split
    """
    source_dir = Path(source_dir)
    target_dir = Path(target_dir)
    
    print(f"Creating tiny dataset: {target_dir}")
    print(f"Images per class: {images_per_class}")
    print("="*60)
    
    for split in ['train', 'valid', 'test']:
        print(f"\nProcessing {split} split...")
        
        for class_name in ['real', 'fake']:
            source_class_dir = source_dir / split / class_name
            target_class_dir = target_dir / split / class_name
            
            # Create target directory
            target_class_dir.mkdir(parents=True, exist_ok=True)
            
            # Get all images
            images = list(source_class_dir.glob('*.jpg')) + list(source_class_dir.glob('*.png'))
            
            # Sample random images
            if len(images) > images_per_class:
                sampled = random.sample(images, images_per_class)
            else:
                sampled = images
            
            # Copy images
            for img in sampled:
                shutil.copy2(img, target_class_dir / img.name)
            
            print(f"  {class_name}: copied {len(sampled)} images")
    
    print("\n" + "="*60)
    print(f"✅ Tiny dataset created at: {target_dir}")
    print("\nTo train on tiny dataset:")
    print(f"  python scripts/train_image_model.py --data_dir {target_dir} --epochs 5 --batch_size 16")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Create tiny dataset for fast training")
    parser.add_argument(
        '--source',
        type=str,
        default='datasets/images/8020',
        help='Source dataset directory'
    )
    parser.add_argument(
        '--target',
        type=str,
        default='datasets/images/tiny',
        help='Target directory for tiny dataset'
    )
    parser.add_argument(
        '--images_per_class',
        type=int,
        default=50,
        help='Number of images per class per split'
    )
    
    args = parser.parse_args()
    
    random.seed(42)  # For reproducibility
    
    create_tiny_dataset(
        source_dir=args.source,
        target_dir=args.target,
        images_per_class=args.images_per_class
    )
