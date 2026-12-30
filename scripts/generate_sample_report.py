"""
Generate sample analysis reports for demonstration
"""

import json
from pathlib import Path
from datetime import datetime


def generate_sample_image_report():
    """Generate a sample image detection report."""
    report = {
        "timestamp": datetime.now().isoformat(),
        "analysis_type": "image",
        "file_name": "sample_image.jpg",
        "prediction": "FAKE",
        "confidence": 92.45,
        "is_fake": True,
        "probabilities": {
            "fake": 92.45,
            "real": 7.55
        },
        "model_info": {
            "architecture": "EfficientNet-B0",
            "version": "1.0.0",
            "trained_on": "DeepFake Dataset (10,000 images)"
        },
        "disclaimer": "This prediction is for educational purposes. Always verify critical information through multiple sources."
    }
    
    output_path = Path("sample_image_report.json")
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=4)
    
    print(f"✅ Sample image report generated: {output_path}")
    return report


def generate_sample_video_report():
    """Generate a sample video detection report."""
    report = {
        "timestamp": datetime.now().isoformat(),
        "analysis_type": "video",
        "file_name": "sample_video.mp4",
        "video_info": {
            "fps": 30.0,
            "frame_count": 300,
            "width": 1920,
            "height": 1080,
            "duration": 10.0
        },
        "overall_prediction": "FAKE",
        "overall_confidence": 87.32,
        "is_fake": True,
        "statistics": {
            "total_frames_processed": 10,
            "frames_with_faces": 9,
            "total_faces_detected": 11,
            "avg_faces_per_frame": 1.22,
            "suspicious_frame_count": 7,
            "frames_analyzed_percentage": 90.0
        },
        "suspicious_timestamps": [
            {
                "frame_number": 30,
                "timestamp": 1.0,
                "fake_probability": 94.5,
                "faces_detected": 1
            },
            {
                "frame_number": 60,
                "timestamp": 2.0,
                "fake_probability": 91.2,
                "faces_detected": 1
            },
            {
                "frame_number": 90,
                "timestamp": 3.0,
                "fake_probability": 88.7,
                "faces_detected": 2
            }
        ],
        "aggregation_method": "majority_vote",
        "model_info": {
            "architecture": "EfficientNet-B0",
            "version": "1.0.0",
            "face_detector": "OpenCV Haar Cascade"
        },
        "disclaimer": "This prediction is for educational purposes. Video analysis may have limitations based on quality and manipulation techniques."
    }
    
    output_path = Path("sample_video_report.json")
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=4)
    
    print(f"✅ Sample video report generated: {output_path}")
    return report


def generate_readme_badges():
    """Generate badge content for README."""
    badges = """
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![PyTorch](https://img.shields.io/badge/PyTorch-2.1.0-red)
![OpenCV](https://img.shields.io/badge/OpenCV-4.10.0-green)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-orange)
![NumPy](https://img.shields.io/badge/NumPy-1.26.4-lightblue)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success)
![License](https://img.shields.io/badge/License-MIT-green)
"""
    
    output_path = Path("README_BADGES.md")
    with open(output_path, 'w') as f:
        f.write(badges.strip())
    
    print(f"✅ README badges generated: {output_path}")


def main():
    """Generate all sample reports."""
    print("="*60)
    print("Generating Sample Reports")
    print("="*60)
    
    generate_sample_image_report()
    generate_sample_video_report()
    generate_readme_badges()
    
    print("\n" + "="*60)
    print("✅ All sample reports generated successfully!")
    print("="*60)
    print("\nThese files can be used for:")
    print("- Testing report download functionality")
    print("- Documentation examples")
    print("- README enhancement")


if __name__ == "__main__":
    main()
