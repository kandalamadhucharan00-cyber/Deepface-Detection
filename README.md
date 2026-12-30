---
title: DeepFake Detection System
emoji: 🔍
colorFrom: purple
colorTo: blue
sdk: gradio
sdk_version: 5.9.1
app_file: app.py
pinned: false
license: mit
---

# 🔍 DeepFake Detection System

An AI-powered application for detecting manipulated images and videos using deep learning.

## 🌟 Features

- **Image Detection:** Upload and analyze images for deepfake manipulation
- **Video Detection:** Frame-by-frame analysis of videos with face detection
- **Real Model:** Uses trained EfficientNet-B0 model with actual predictions
- **Confidence Scores:** Get detailed probability scores for real/fake classification
- **Attention Visualization:** See which parts of the image influenced the decision
- **Face Detection:** Automatic face detection in videos using OpenCV

## 🛠️ Technology Stack

- **Deep Learning:** PyTorch with EfficientNet-B0
- **Computer Vision:** OpenCV
- **Interface:** Gradio
- **Deployment:** Hugging Face Spaces

## 📊 Model Information

- **Architecture:** EfficientNet-B0 (Transfer Learning from ImageNet)
- **Task:** Binary Classification (Real vs Fake)
- **Input Size:** 224x224 pixels
- **Framework:** PyTorch 2.5.1
- **Hardware:** CPU-compatible inference

## 🚀 Usage

### Image Detection
1. Go to the "Image Detection" tab
2. Upload a JPG, JPEG, or PNG image
3. Click "Analyze Image"
4. View results including confidence scores and attention heatmap

### Video Detection
1. Go to the "Video Detection" tab
2. Upload a video (MP4, AVI, MOV)
3. Adjust sampling rate and max frames if needed
4. Click "Analyze Video"
5. View aggregated results and frame-by-frame analysis

## 👥 Development Team

- **K.Snehalatha** - 23751A3347
- **A.Siva Kumar** - 23751A3303
- **B.Surendra** - 23751A3310
- **Ms.Manjunath** - 23751A3359

## ⚠️ Disclaimer

This system is designed for educational and demonstration purposes. The model's predictions should not be the sole basis for critical decisions. Always verify important information through multiple independent sources and human judgment.

## 📝 Technical Details

### Model Training
- Trained on balanced dataset of real and fake images
- Uses data augmentation (rotation, flip, color jitter, affine transforms)
- ImageNet pretrained weights for transfer learning
- Binary cross-entropy loss function
- Adam optimizer

### Preprocessing
- Resize images to 224x224
- Normalize using ImageNet statistics
- RGB format

### Video Processing
- Haar Cascade face detection
- Configurable frame sampling rate
- Aggregates frame-level predictions
- Identifies suspicious timestamps

## 🔗 Links

- **GitHub Repository:** [Deepface-Detection](https://github.com/kandalamadhucharan00-cyber/Deepface-Detection)
- **Hugging Face Space:** [deepfake-detection](https://huggingface.co/spaces/kmadh/deepfake-detection)

## 📄 License

MIT License - see LICENSE file for details

---

**Version:** 1.0.0  
**Last Updated:** December 2024  
**Status:** Production Ready ✅
