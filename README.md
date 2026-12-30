# 🔍 DeepFake Detection System

An AI-powered web application for detecting deepfakes in images and videos using EfficientNet-B0 and Grad-CAM explainability.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![PyTorch](https://img.shields.io/badge/PyTorch-2.1.0-red)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28.1-orange)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

### 📸 Image Detection
- Upload any face image for real-time deepfake analysis
- Binary classification: **REAL** or **FAKE**
- Confidence scores and class probabilities
- **Grad-CAM heatmap** visualization showing model attention
- Downloadable prediction reports

### 🎥 Video Detection
- Support for MP4, MOV, and AVI formats
- Automatic face detection and frame extraction
- Frame-by-frame deepfake analysis
- Suspicious timestamp identification
- Comprehensive video analysis reports
- Configurable sampling rate and processing limits

### 🔬 Explainable AI
- Grad-CAM (Gradient-weighted Class Activation Mapping)
- Visual explanation of model decisions
- Heatmap overlays showing influential regions
- Transparent and interpretable results

### 📊 Model Performance Dashboard
- Real-time accuracy metrics
- Confusion matrix visualization
- Per-class performance analysis
- Training history and learning curves

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│          Input (Image/Video)            │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      Preprocessing & Face Detection     │
│  (Resize, Normalize, Extract Faces)     │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│     EfficientNet-B0 Classification      │
│   (Pre-trained on ImageNet, Fine-tuned) │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│          Prediction + Grad-CAM          │
│    (Real/Fake + Attention Heatmap)      │
└─────────────────────────────────────────┘
```

**Key Components:**
- **Model:** EfficientNet-B0 (5.3M parameters)
- **Face Detector:** OpenCV Haar Cascade / DNN
- **Framework:** PyTorch + Torchvision
- **Frontend:** Streamlit
- **Explainability:** Grad-CAM

---

## 📊 Dataset

### Image Dataset (Primary)
- **Total:** 10,000 images (5,000 Real + 5,000 Fake)
- **Split:** 80% Train / 10% Validation / 10% Test
- **Resolution:** Variable, resized to 224×224
- **Classes:** Balanced (50% Real, 50% Fake)

### Video Dataset (Validation)
- **Total:** 400 videos
- **Distribution:** 77 Real (19.25%) + 323 Fake (80.75%)
- **Format:** MP4
- **Used for:** Testing video processing pipeline

---

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- (Optional) CUDA-capable GPU for faster training

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/DeepFake-Detection.git
cd DeepFake-Detection
```

### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

**Important:** This project uses `numpy==1.26.4` and `opencv-python==4.10.0.84` to avoid compatibility issues.

---

## 📂 Project Structure

```
DeepFake-Detection/
│
├── app.py                      # Streamlit web application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .gitignore                  # Git ignore rules
│
├── .streamlit/
│   └── config.toml             # Streamlit theme configuration
│
├── src/                        # Source code modules
│   ├── __init__.py
│   ├── model.py                # EfficientNet-B0 model
│   ├── preprocessing.py        # Data preprocessing
│   ├── image_predictor.py      # Image inference
│   ├── face_detector.py        # Face detection
│   ├── frame_extractor.py      # Video frame extraction
│   ├── video_processor.py      # Video pipeline
│   ├── gradcam.py              # Grad-CAM explainability
│   └── utils.py                # Utility functions
│
├── scripts/                    # Training and evaluation scripts
│   ├── train_image_model.py    # Model training
│   └── evaluate_image_model.py # Model evaluation
│
├── notebooks/                  # Jupyter notebooks
│   └── train_deepfake_model.ipynb  # Google Colab training notebook
│
├── datasets/                   # Dataset directory (not in Git)
│   ├── images/
│   │   └── 8020/               # 80/10/10 split
│   │       ├── train/
│   │       ├── valid/
│   │       └── test/
│   └── videos/
│       ├── test_sample_videos/
│       └── metadata.json
│
├── checkpoints/                # Saved model weights (not in Git)
│   └── best_model.pth
│
├── training_results/           # Training logs and metrics
│   ├── training_history.json
│   ├── evaluation_results.json
│   ├── training_curves.png
│   └── confusion_matrix.png
│
├── models/                     # Model configuration files
├── tests/                      # Unit tests
└── docs/                       # Documentation

```

---

## 🎓 Training the Model

### Option 1: Local Training (CPU/GPU)

```bash
python scripts/train_image_model.py --epochs 30 --batch_size 32 --lr 0.001
```

**Training Arguments:**
- `--data_dir`: Path to dataset (default: `datasets/images/8020`)
- `--epochs`: Number of epochs (default: 30)
- `--batch_size`: Batch size (default: 32)
- `--lr`: Learning rate (default: 0.001)
- `--pretrained`: Use ImageNet weights (default: True)
- `--use_weighted_sampler`: Handle class imbalance
- `--patience`: LR scheduler patience (default: 5)

**Expected Training Time:**
- CPU: ~4-6 hours
- GPU (CUDA): ~30-60 minutes

### Option 2: Google Colab (Recommended for GPU)

1. Open `notebooks/train_deepfake_model.ipynb` in Google Colab
2. Enable GPU: Runtime → Change runtime type → GPU
3. Run all cells
4. Download the trained `best_model.pth` from Colab
5. Place it in the `checkpoints/` directory

---

## 🔍 Evaluating the Model

After training, evaluate the model on the test set:

```bash
python scripts/evaluate_image_model.py --checkpoint checkpoints/best_model.pth
```

This will generate:
- `training_results/evaluation_results.json` - Detailed metrics
- `training_results/confusion_matrix.png` - Confusion matrix plot

**Expected Performance (8020 split):**
- Accuracy: > 85%
- Precision: > 85%
- Recall: > 85%
- F1-Score: > 85%

---

## 🌐 Running the Application

### Local Deployment

```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

### Using the Application

1. **Home Page:** View system status and overview
2. **Image Detection:**
   - Upload a face image (JPG, PNG)
   - View real-time prediction
   - Explore Grad-CAM heatmap
   - Download report
3. **Video Detection:**
   - Upload a video (MP4, MOV, AVI)
   - Configure sampling rate
   - View frame-by-frame analysis
   - Identify suspicious timestamps
4. **Model Performance:**
   - View accuracy metrics
   - Analyze confusion matrix
   - Explore training history
5. **About:**
   - Learn about the project
   - Understand architecture
   - Read limitations and disclaimers

---

## ☁️ Deployment to Streamlit Cloud

### Step 1: Prepare Repository

```bash
# Ensure .gitignore excludes large files
git add .
git commit -m "Prepare for deployment"
git push origin main
```

### Step 2: Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repository
5. Set main file path: `app.py`
6. Click "Deploy"

### Step 3: Handle Model Checkpoint

Since `best_model.pth` is too large for GitHub:

**Option A: GitHub Releases**
1. Create a GitHub Release
2. Attach `best_model.pth` as an asset
3. Update app to download checkpoint on first run

**Option B: External Storage**
1. Upload checkpoint to Google Drive / Dropbox
2. Generate a public download link
3. Add download logic to app

**Option C: Pre-trained Checkpoint**
Provide instructions for users to train locally and upload their own checkpoint.

---

## 🧪 Testing

Run unit tests:

```bash
# Test preprocessing
python -m pytest tests/test_preprocessing.py

# Test image prediction
python -m pytest tests/test_image_prediction.py

# Test video processing
python -m pytest tests/test_video_processing.py
```

---

## 📸 Screenshots

*(Add screenshots of your application here after running it)*

### Home Dashboard
![Home](docs/screenshots/home.png)

### Image Detection
![Image Detection](docs/screenshots/image_detection.png)

### Video Detection
![Video Detection](docs/screenshots/video_detection.png)

### Model Performance
![Performance](docs/screenshots/performance.png)

---

## ⚠️ Limitations

- **Domain Generalization:** Model trained on specific deepfake types may not generalize to all manipulation techniques
- **Video Processing:** CPU-based video analysis can be slow; consider GPU deployment for production
- **Face Detection:** Currently uses OpenCV; more sophisticated detectors (RetinaFace, MTCNN) could improve accuracy
- **Audio Analysis:** Only analyzes visual content; does not detect audio deepfakes
- **Adversarial Robustness:** Sophisticated adversarial attacks may evade detection

---

## 🔮 Future Enhancements

- [ ] Multi-modal analysis (audio + video)
- [ ] Real-time webcam detection
- [ ] Advanced face detectors (RetinaFace, MTCNN)
- [ ] Temporal analysis for videos (RNN/LSTM)
- [ ] API endpoint for integration
- [ ] Batch processing for multiple files
- [ ] User authentication and history
- [ ] Mobile application

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **EfficientNet:** Tan & Le (Google Research)
- **Grad-CAM:** Selvaraju et al.
- **FaceForensics++:** Rössler et al.
- **PyTorch:** Facebook AI Research
- **Streamlit:** Streamlit Inc.

---

## 📧 Contact

For questions, issues, or collaboration opportunities:

- **GitHub Issues:** [Open an issue](https://github.com/yourusername/DeepFake-Detection/issues)
- **Email:** your.email@example.com

---

## 🛡️ Responsible AI Statement

This system is designed for **educational and research purposes**. While it demonstrates effective deepfake detection capabilities, it should not be used as the sole method for verifying media authenticity in critical applications.

**Please use responsibly:**
- ✅ Educational purposes
- ✅ Research and development
- ✅ Media literacy and awareness
- ✅ Assisting human verification

**Do NOT use for:**
- ❌ Automated censorship without human review
- ❌ Harassment or defamation
- ❌ Legal proceedings without expert validation

**Always verify critical information through multiple sources and human judgment.**

---

<div align="center">

**Made with ❤️ for AI/ML Education**

⭐ Star this repo if you found it helpful!

</div>
