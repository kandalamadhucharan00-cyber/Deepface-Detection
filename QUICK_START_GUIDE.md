# 🚀 DeepFake Detection System - Quick Start Guide

## Get Started in 3 Simple Steps!

This guide will get you up and running with the DeepFake Detection System in minutes.

---

## ⚡ Step 1: Verify Setup (1 minute)

Open PowerShell/Terminal and run:

```bash
cd C:\Users\kanda\DeepFake-Detection
python verify_setup.py
```

**Expected output:**
```
============================================================
DeepFake Detection System - Setup Verification
============================================================

1. Check Python version... (Python 3.11.X) ✅
2. Import core dependencies... (PyTorch 2.1.0, OpenCV 4.10.0, NumPy 1.26.4) ✅
3. Check image dataset... (4000 real, 4000 fake) ✅
4. Import src modules... (utils, preprocessing) ✅
5. Check project structure... (all directories and files present) ✅
6. Check Streamlit configuration... (config.toml) ✅
7. Verify OpenCV-NumPy compatibility... (NumPy 1.26.4 compatible with OpenCV 4.10.0) ✅

============================================================
Results: 7/7 tests passed
============================================================

🎉 SUCCESS! Project is correctly set up.
```

✅ If all tests pass, proceed to Step 2!

---

## 🎓 Step 2: Train the Model

### Option A: Quick Training (Recommended for Testing)

**Time:** ~30-60 minutes on CPU  
**Epochs:** 10  
**Accuracy:** ~80-85%

```bash
python scripts/quick_train.py
```

### Option B: Full Training (Recommended for Best Results)

**Time:** ~2-4 hours on CPU  
**Epochs:** 30  
**Accuracy:** ~85-92%

```bash
python scripts/train_image_model.py --epochs 30 --batch_size 32
```

### Option C: Google Colab (Recommended for GPU Speed)

**Time:** ~15-30 minutes with GPU  
**Epochs:** 30  
**Accuracy:** ~85-92%

1. Open `notebooks/train_deepfake_model.ipynb`
2. Upload to [Google Colab](https://colab.research.google.com)
3. Enable GPU: **Runtime → Change runtime type → GPU (T4)**
4. Run all cells
5. Download `best_model.pth`
6. Place in `checkpoints/` folder

### What Happens During Training?

You'll see:
```
==================================================
DeepFake Detection Model Training
==================================================
Data directory: datasets\images\8020
Batch size: 32
Learning rate: 0.001
Epochs: 10

Loading datasets...
Train dataset: 8000 images
Validation dataset: 1000 images
Test dataset: 1000 images
Classes: ['fake', 'real']

Creating model...
Model parameters: 4,010,110 trainable / 4,010,110 total

Starting training...
==================================================

Epoch 1/10
----------------------------------------------------
Epoch 1 [Train]: 100%|████████████| 250/250 [02:15<00:00]
Epoch 1 [Val]:   100%|████████████| 32/32 [00:15<00:00]

Epoch 1 Results:
Train Loss: 0.5234 | Train Acc: 73.45%
Val Loss: 0.4567 | Val Acc: 78.20%
Learning Rate: 1.00e-03
🎯 New best validation accuracy: 78.20%

... (continues for all epochs) ...

Training Complete!
Best validation accuracy: 87.45% at epoch 8

Results saved to: training_results/
Best model saved to: checkpoints/best_model.pth
```

---

## 🌐 Step 3: Launch the Application

### Method 1: Double-Click (Windows)

Simply double-click:
```
launch_app.bat
```

### Method 2: Command Line

```bash
streamlit run app.py
```

### Method 3: PowerShell Script

```powershell
.\launch_app.ps1
```

**The app will automatically open in your browser at:**
```
http://localhost:8501
```

---

## 🎨 Using the Application

### 🏠 Home Page

View system status and overview:
- ✅ Model Status (Ready/Not Trained)
- ⚙️ Device (CPU/GPU)
- 📊 Model Accuracy
- 🌟 Key Features
- 📊 Dataset Information

### 📸 Image Detection

1. Click **"📸 Image Detection"** in sidebar
2. Click **"Browse files"** or drag & drop an image
3. Wait for analysis (~1-2 seconds)
4. View results:
   - **Prediction:** REAL or FAKE
   - **Confidence:** Percentage score
   - **Probabilities:** Breakdown by class
   - **Grad-CAM:** Visual explanation
5. Click **"Download JSON Report"** to save results

**Supported formats:** JPG, JPEG, PNG

### 🎥 Video Detection

1. Click **"🎥 Video Detection"** in sidebar
2. Upload video (MP4, MOV, AVI)
3. Configure settings (optional):
   - Frame Sampling Rate (default: 30)
   - Max Frames (default: 100)
4. Wait for processing (~30-60 seconds)
5. View results:
   - **Overall Prediction:** REAL or FAKE
   - **Confidence:** Overall score
   - **Statistics:** Frames analyzed, faces detected
   - **Suspicious Timestamps:** High-risk moments
   - **Frame Analysis:** Detailed breakdown
6. Download analysis report

### 📈 Model Performance

View detailed metrics:
- Overall accuracy, precision, recall, F1-score
- Per-class performance
- Confusion matrix
- Training curves (loss & accuracy)
- Best epoch information

### ℹ️ About

Learn about:
- Project architecture
- Technologies used
- How it works
- Limitations
- Responsible use guidelines

---

## 🧪 Testing the System

### Test with Sample Images

#### Test Real Image:
```bash
# Any image from datasets/images/8020/test/real/
```

#### Test Fake Image:
```bash
# Any image from datasets/images/8020/test/fake/
```

### Test with Sample Video:
```bash
# Any video from datasets/videos/test_sample_videos/
```

### Expected Results:

**For a Real Image:**
```
Prediction: REAL ✅
Confidence: ~85-95%
Probabilities:
  - REAL: 85-95%
  - FAKE: 5-15%
```

**For a Fake Image:**
```
Prediction: FAKE 🚨
Confidence: ~85-95%
Probabilities:
  - FAKE: 85-95%
  - REAL: 5-15%
```

---

## 🔧 Troubleshooting

### Issue: "Model not found" error in app

**Solution:** Train the model first (Step 2)
```bash
python scripts/quick_train.py
```

### Issue: Training is very slow

**Solutions:**
- Use Google Colab with GPU (15-30 min instead of 2-4 hours)
- Reduce batch size: `--batch_size 16`
- Use quick_train.py instead of train_image_model.py

### Issue: Out of memory during training

**Solutions:**
- Reduce batch size: `--batch_size 16` or `--batch_size 8`
- Close other applications
- Use Google Colab

### Issue: Streamlit won't start

**Solutions:**
1. Check if port 8501 is available
2. Try different port: `streamlit run app.py --server.port 8502`
3. Restart terminal

### Issue: ModuleNotFoundError

**Solution:** Reinstall dependencies
```bash
pip install -r requirements.txt
```

### Issue: OpenCV import error

**Solution:** Reinstall with correct versions
```bash
pip uninstall opencv-python
pip install numpy==1.26.4 opencv-python==4.10.0.84
```

---

## 📊 Understanding Results

### Confidence Scores

- **90-100%:** Very confident prediction
- **75-90%:** Confident prediction
- **60-75%:** Moderate confidence
- **50-60%:** Low confidence (uncertain)

### Grad-CAM Heatmaps

**Colors:**
- 🔴 **Red/Warm:** High importance (model focused here)
- 🔵 **Blue/Cool:** Low importance (less attention)

**Common patterns in fake images:**
- Focus on face boundaries
- Attention to eyes, nose, mouth regions
- Artifacts around hairline

### Video Analysis

**Aggregation Methods:**
- **Majority Vote:** Most frames agree
- **Average:** Mean fake probability
- **Weighted:** Confidence-weighted average

**Suspicious Timestamps:**
- Frames with >70% fake probability
- Sorted by fake probability (highest first)

---

## 🎓 For College Demo

### Preparation Checklist

- [ ] Model trained successfully
- [ ] App launches without errors
- [ ] Test image detection works
- [ ] Test video detection works
- [ ] Performance metrics display correctly
- [ ] Screenshots taken
- [ ] Presentation slides prepared
- [ ] Practice demo (5-10 minutes)

### Demo Script (10 minutes)

**1. Introduction (1 min)**
- "This is an AI-powered deepfake detection system"
- "Uses EfficientNet-B0 and trained on 10,000 images"

**2. Show Dataset (1 min)**
- "Balanced dataset: 5,000 real + 5,000 fake images"
- "80/10/10 train/validation/test split"

**3. Show Training (1 min)**
- Display training curves
- "Achieved 85-92% accuracy"

**4. Live Image Demo (3 min)**
- Upload real image → "Correctly identified as REAL"
- Upload fake image → "Correctly identified as FAKE"
- Show Grad-CAM → "Red regions show where model focused"

**5. Live Video Demo (3 min)**
- Upload video
- Show frame-by-frame analysis
- Highlight suspicious timestamps

**6. Conclusion (1 min)**
- Mention limitations
- Emphasize responsible use
- Q&A

---

## 🚀 Advanced Usage

### Custom Training Parameters

```bash
# Adjust learning rate
python scripts/train_image_model.py --lr 0.0001

# Change batch size
python scripts/train_image_model.py --batch_size 64

# More epochs
python scripts/train_image_model.py --epochs 50

# Use weighted sampling for imbalanced data
python scripts/train_image_model.py --use_weighted_sampler

# Combine multiple options
python scripts/train_image_model.py \
    --epochs 50 \
    --batch_size 64 \
    --lr 0.0005 \
    --patience 7
```

### Programmatic Usage

```python
from src.image_predictor import ImagePredictor

# Load predictor
predictor = ImagePredictor("checkpoints/best_model.pth")

# Predict
result = predictor.predict("my_image.jpg")

print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']:.2f}%")
print(f"Is Fake: {result['is_fake']}")
```

---

## 📚 Additional Resources

### Documentation
- **README.md** - Complete guide
- **PROJECT_ARCHITECTURE.md** - Technical details
- **FINAL_DELIVERY.md** - Project summary

### Scripts
- **verify_setup.py** - System check
- **test_prediction.py** - Pipeline test
- **inspect_dataset.py** - Data validation

### Notebooks
- **train_deepfake_model.ipynb** - Colab training

---

## 🎉 You're All Set!

Your DeepFake Detection System is now fully operational!

**Next Steps:**
1. ✅ Train the model
2. ✅ Launch the app
3. ✅ Test with sample images/videos
4. ✅ Prepare for demonstration
5. ✅ (Optional) Deploy to cloud

**Questions?** Check the full README.md or troubleshooting section.

**Happy Detecting! 🔍**

