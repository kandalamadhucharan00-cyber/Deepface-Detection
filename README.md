# 🔍 DeepFake Detection System

An AI-powered Streamlit application for detecting manipulated images and videos using deep learning.

## 🚀 Live Demo

Deployed on Streamlit Community Cloud: [Add your URL here after deployment]

## ✨ Features

- **Image Detection**: Upload JPG, JPEG, or PNG images for deepfake analysis
- **Video Detection**: Analyze videos with frame-by-frame face detection and classification
- **Real-Time Predictions**: Uses trained EfficientNet-B0 model for actual inference
- **Confidence Scores**: Get detailed probability scores for real vs fake classification
- **Attention Visualization**: See heatmap visualization of model focus areas
- **Face Detection**: Automatic face detection in videos using OpenCV

## 🛠️ Technology Stack

- **Framework**: Streamlit
- **Deep Learning**: PyTorch with EfficientNet-B0
- **Computer Vision**: OpenCV
- **Deployment**: Streamlit Community Cloud

## 📊 Model Information

- **Architecture**: EfficientNet-B0 (Transfer Learning from ImageNet)
- **Task**: Binary Classification (Real vs Fake)
- **Input Size**: 224x224 pixels
- **Framework**: PyTorch 2.0.1
- **Hardware**: CPU-compatible inference

## 🏃 Local Development

### Prerequisites

- Python 3.10.13
- pip

### Installation

1. Clone the repository:
```bash
git clone https://github.com/kandalamadhucharan00-cyber/Deepface-Detection.git
cd Deepface-Detection
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
DeepFake-Detection/
│
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── packages.txt              # System dependencies
├── runtime.txt               # Python version specification
├── README.md                 # This file
├── LICENSE                   # MIT License
│
├── .streamlit/
│   └── config.toml          # Streamlit configuration
│
├── model/
│   └── best_model.pth       # Trained model checkpoint (46.35 MB)
│
└── src/
    ├── __init__.py          # Package initialization
    ├── model.py             # Model architecture (EfficientNet-B0)
    └── preprocessing.py     # Image preprocessing and transforms
```

## 🎯 Usage

### Image Detection

1. Navigate to the "Image Detection" tab
2. Upload a JPG, JPEG, or PNG image
3. Click "Analyze Image"
4. View prediction, confidence scores, and attention heatmap

### Video Detection

1. Navigate to the "Video Detection" tab
2. Upload an MP4, AVI, or MOV video
3. Adjust sampling rate and max frames if needed
4. Click "Analyze Video"
5. View frame-by-frame analysis and overall prediction

## 🧪 Testing

Run the deployment test script:

```bash
python test_deployment.py
```

This will verify all imports and model loading.

## 📦 Dependencies

- streamlit==1.31.0
- torch==2.0.1
- torchvision==0.15.2
- opencv-python-headless==4.8.1.78
- Pillow==10.1.0
- numpy==1.24.4

## 🌐 Deployment on Streamlit Cloud

1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repository
4. Set main file path: `app.py`
5. Set Python version: `3.10.13` (via runtime.txt)
6. Deploy!

## 👥 Team

- **K.Snehalatha** - 23751A3347
- **A.Siva Kumar** - 23751A3303
- **B.Surendra** - 23751A3310
- **Ms.Manjunath** - 23751A3359

## ⚠️ Disclaimer

This system is for educational and demonstration purposes only. It should not be used as the sole method for determining the authenticity of media. Always verify important information through multiple trusted sources.

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- EfficientNet architecture from torchvision
- Face detection using OpenCV Haar Cascades
- Built with Streamlit framework

---

**Note**: This is a college project demonstrating the application of deep learning for deepfake detection. The model's accuracy may vary based on the quality and type of input media.
