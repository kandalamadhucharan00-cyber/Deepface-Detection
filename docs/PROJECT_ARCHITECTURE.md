# DeepFake Detection System - Technical Architecture

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Module Descriptions](#module-descriptions)
4. [Data Flow](#data-flow)
5. [Model Architecture](#model-architecture)
6. [Training Pipeline](#training-pipeline)
7. [Inference Pipeline](#inference-pipeline)
8. [Deployment Architecture](#deployment-architecture)

---

## System Overview

The DeepFake Detection System is a full-stack machine learning application that combines:
- **Deep Learning:** EfficientNet-B0 for feature extraction and classification
- **Computer Vision:** OpenCV for face detection and frame processing
- **Explainable AI:** Grad-CAM for model interpretability
- **Web Framework:** Streamlit for user interface

### Key Capabilities
- Binary classification of images (Real/Fake)
- Video analysis with frame-by-frame processing
- Attention visualization through Grad-CAM
- Performance metrics and evaluation

---

## Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                      USER INTERFACE (Streamlit)                   │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐ │
│  │    Home    │  │   Image    │  │   Video    │  │Performance │ │
│  │ Dashboard  │  │ Detection  │  │ Detection  │  │  Metrics   │ │
│  └──────┬─────┘  └──────┬─────┘  └──────┬─────┘  └──────┬─────┘ │
└─────────┼────────────────┼────────────────┼────────────────┼──────┘
          │                │                │                │
          ▼                ▼                ▼                ▼
┌──────────────────────────────────────────────────────────────────┐
│                       CONTROLLER LAYER                            │
│  ┌────────────────┐  ┌──────────────────┐  ┌──────────────────┐ │
│  │ Image Predictor│  │ Video Processor  │  │  Metrics Loader  │ │
│  └────────┬───────┘  └────────┬─────────┘  └──────────────────┘ │
└───────────┼──────────────────  ┼──────────────────────────────────┘
            │                    │
            │                    ├──────► Frame Extractor
            │                    ├──────► Face Detector
            │                    └──────► Aggregation Logic
            │
            ▼
┌──────────────────────────────────────────────────────────────────┐
│                        MODEL LAYER                                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │            EfficientNet-B0 (Pretrained + Fine-tuned)      │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────────────┐ │   │
│  │  │  Features  │→ │   Pooling  │→ │   Classifier       │ │   │
│  │  │ (Conv2D)   │  │ (AdaptiveAvg)│ │(Dropout + Linear) │ │   │
│  │  └────────────┘  └────────────┘  └────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                │                                  │
│                                ▼                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                     Grad-CAM Module                       │   │
│  │  (Gradient-based Class Activation Mapping)               │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
            │
            ▼
┌──────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                   │
│  ┌────────────────┐  ┌──────────────────┐  ┌────────────────┐  │
│  │  Image Dataset │  │  Video Dataset   │  │   Checkpoints  │  │
│  │  (Train/Val/   │  │  (MP4 files +    │  │  (Model weights)│  │
│  │   Test)        │  │   metadata.json) │  │                │  │
│  └────────────────┘  └──────────────────┘  └────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

## Module Descriptions

### Core Modules (`src/`)

#### 1. `model.py`
**Purpose:** Define the neural network architecture

**Classes:**
- `DeepFakeDetector`: Main model class wrapping EfficientNet-B0
  - Loads pretrained weights from ImageNet
  - Replaces final classification layer for binary output
  - Provides feature extraction interface
  - Supports parameter freezing/unfreezing

**Key Methods:**
- `forward(x)`: Standard forward pass
- `get_features(x)`: Extract intermediate features
- `freeze_base()`: Freeze backbone for fine-tuning
- `count_parameters()`: Return trainable/total parameter counts

#### 2. `preprocessing.py`
**Purpose:** Data loading, augmentation, and normalization

**Functions:**
- `get_train_transforms()`: Training augmentation pipeline
  - Random horizontal flip
  - Random rotation (±15°)
  - Color jitter
  - Random affine transformations
  - ImageNet normalization

- `get_val_transforms()`: Validation/test transforms
  - Resize to 224×224
  - ImageNet normalization only

- `create_data_loaders()`: Create PyTorch DataLoaders
  - Automatic train/val/test split loading
  - Optional weighted sampling for imbalanced datasets
  - Configurable batch size and workers

- `denormalize_image()`: Reverse ImageNet normalization for visualization

#### 3. `image_predictor.py`
**Purpose:** Inference on single images

**Class: `ImagePredictor`**
- Loads trained model from checkpoint
- Accepts multiple input formats (path, numpy, PIL)
- Returns prediction dictionary with:
  - Predicted class name
  - Confidence score
  - Per-class probabilities
  - Binary fake flag

**Usage:**
```python
predictor = ImagePredictor("checkpoints/best_model.pth")
result = predictor.predict("image.jpg")
print(result['prediction'], result['confidence'])
```

#### 4. `face_detector.py`
**Purpose:** Detect faces in images and video frames

**Class: `FaceDetector`**
- Supports multiple detection methods:
  - `haar`: Haar Cascade (fast, less accurate)
  - `lbp`: Local Binary Pattern (balanced)
  - `dnn`: DNN-based (slower, more accurate)

- Methods:
  - `detect_faces()`: Return list of bounding boxes
  - `extract_face_roi()`: Crop face with margin
  - `detect_and_extract_faces()`: Combined detection + extraction
  - `draw_faces()`: Annotate image with boxes

**Default:** Haar Cascade for speed/compatibility trade-off

#### 5. `frame_extractor.py`
**Purpose:** Extract frames from video files

**Class: `FrameExtractor`**
- Configurable sampling rate (e.g., 1 frame per 30)
- Memory-efficient generator interface
- Methods:
  - `extract_frames()`: Load all frames into memory
  - `extract_frames_generator()`: Yield frames one at a time
  - `extract_frame_at_time()`: Get frame at specific timestamp
  - `get_video_info()`: Retrieve FPS, resolution, duration

#### 6. `video_processor.py`
**Purpose:** Complete video analysis pipeline

**Class: `VideoProcessor`**
- Orchestrates: Frame extraction → Face detection → Classification → Aggregation

- **Aggregation Methods:**
  - `majority`: Vote-based (most common prediction)
  - `average`: Mean of fake probabilities
  - `weighted`: Confidence-weighted average

- **Output:**
  - Overall video prediction
  - Frame-by-frame results
  - Suspicious timestamps (high fake probability)
  - Processing statistics

#### 7. `gradcam.py`
**Purpose:** Generate Grad-CAM heatmaps for explainability

**Class: `GradCAM`**
- Implements Gradient-weighted Class Activation Mapping
- Hooks into last convolutional layer
- Visualizes which image regions influenced the prediction

**Process:**
1. Forward pass to get prediction
2. Backward pass to get gradients
3. Weight activations by gradients
4. Apply ReLU and normalize
5. Resize to input size

**Output:** Heatmap showing model attention (red = high importance)

#### 8. `utils.py`
**Purpose:** Shared utility functions

**Key Functions:**
- `get_device()`: Detect CUDA/CPU availability
- `set_seed()`: Set random seeds for reproducibility
- `save_checkpoint() / load_checkpoint()`: Model persistence
- `plot_training_history()`: Visualize loss/accuracy curves
- `plot_confusion_matrix()`: Classification matrix visualization
- `overlay_heatmap()`: Blend heatmap onto image
- `AverageMeter`: Track running averages during training

---

### Training Scripts (`scripts/`)

#### 1. `train_image_model.py`
**Purpose:** Train the EfficientNet-B0 model

**Features:**
- Multi-epoch training with progress bars
- Automatic validation after each epoch
- Learning rate scheduling (ReduceLROnPlateau)
- Early stopping to prevent overfitting
- Checkpoint saving (best + latest)
- Training history logging

**Key Arguments:**
```bash
python scripts/train_image_model.py \
    --epochs 30 \
    --batch_size 32 \
    --lr 0.001 \
    --patience 5 \
    --early_stopping_patience 10
```

#### 2. `evaluate_image_model.py`
**Purpose:** Evaluate trained model on test set

**Outputs:**
- Overall metrics (accuracy, precision, recall, F1)
- Per-class metrics
- Confusion matrix
- Classification report
- JSON results file

#### 3. `inspect_dataset.py`
**Purpose:** Validate dataset integrity

**Checks:**
- Directory structure
- Image counts per split/class
- Class balance
- File validity
- Video metadata consistency

---

## Data Flow

### Image Detection Flow

```
┌──────────┐
│ User     │
│ Uploads  │
│ Image    │
└────┬─────┘
     │
     ▼
┌────────────────┐
│ Preprocess     │  ← Resize to 224×224, Normalize
└────┬───────────┘
     │
     ▼
┌────────────────┐
│ Model Forward  │  ← EfficientNet-B0 inference
│ Pass           │
└────┬───────────┘
     │
     ├───────────────┐
     │               │
     ▼               ▼
┌───────────┐  ┌──────────┐
│Prediction │  │ Grad-CAM │
│Real/Fake  │  │ Heatmap  │
└───────────┘  └──────────┘
     │               │
     └───────┬───────┘
             ▼
     ┌──────────────┐
     │Display Result│
     └──────────────┘
```

### Video Detection Flow

```
┌──────────┐
│ User     │
│ Uploads  │
│ Video    │
└────┬─────┘
     │
     ▼
┌──────────────────┐
│ Extract Frames   │  ← Sample every N frames
│ (e.g., 1 per sec)│
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Detect Faces     │  ← OpenCV Haar Cascade
│ in Each Frame    │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Classify Each    │  ← Run model on face crops
│ Face             │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Aggregate        │  ← Majority vote / Average
│ Predictions      │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Identify         │  ← Frames with high fake prob
│ Suspicious       │
│ Timestamps       │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Display Results  │  ← Overall + Frame details
└──────────────────┘
```

---

## Model Architecture

### EfficientNet-B0 Structure

```
Input: (Batch, 3, 224, 224)
           ↓
┌──────────────────────┐
│   Stem Convolution   │
│   (3→32, stride=2)   │
└──────────┬───────────┘
           ↓
┌──────────────────────┐
│   MBConv Blocks      │
│   (Mobile Inverted   │
│    Residual Blocks)  │
│                      │
│   Block 1: 32→16     │
│   Block 2: 16→24     │
│   Block 3: 24→40     │
│   Block 4: 40→80     │
│   Block 5: 80→112    │
│   Block 6: 112→192   │
│   Block 7: 192→320   │
└──────────┬───────────┘
           ↓
┌──────────────────────┐
│   Head Convolution   │
│   (320→1280)         │
└──────────┬───────────┘
           ↓
┌──────────────────────┐
│ Adaptive Avg Pool    │
│ (1280, 7, 7)→(1280)  │
└──────────┬───────────┘
           ↓
┌──────────────────────┐
│   Dropout (p=0.3)    │
└──────────┬───────────┘
           ↓
┌──────────────────────┐
│   Linear Layer       │
│   (1280→2)           │
└──────────┬───────────┘
           ↓
Output: (Batch, 2)  ← Real/Fake logits
```

**Parameter Count:**
- Trainable: ~5.3M parameters
- Total: ~5.3M parameters
- Pretrained on ImageNet (1000 classes)
- Fine-tuned on deepfake dataset (2 classes)

---

## Training Pipeline

### 1. Data Preparation
```python
train_loader, val_loader, test_loader = create_data_loaders(
    data_dir="datasets/images/8020",
    batch_size=32,
    num_workers=4
)
```

### 2. Model Initialization
```python
model = create_model(
    num_classes=2,
    pretrained=True,  # Load ImageNet weights
    dropout=0.3
)
```

### 3. Loss Function & Optimizer
```python
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)
scheduler = ReduceLROnPlateau(optimizer, patience=5)
```

### 4. Training Loop
```python
for epoch in range(epochs):
    # Train
    train_loss, train_acc = train_epoch(model, train_loader, ...)
    
    # Validate
    val_loss, val_acc = validate(model, val_loader, ...)
    
    # Update LR
    scheduler.step(val_loss)
    
    # Save checkpoint
    if val_acc > best_acc:
        save_checkpoint(model, ...)
        best_acc = val_acc
    
    # Early stopping
    if no_improvement_for(patience_epochs):
        break
```

### 5. Evaluation
```python
# Load best model
model = load_checkpoint("checkpoints/best_model.pth")

# Evaluate on test set
metrics = evaluate(model, test_loader)

# Save results
save_metrics(metrics, "training_results/")
```

---

## Inference Pipeline

### Image Inference

```python
# 1. Load predictor
predictor = ImagePredictor("checkpoints/best_model.pth")

# 2. Predict
result = predictor.predict("image.jpg")

# 3. Generate Grad-CAM
gradcam = GradCAM(predictor.get_model())
heatmap, overlaid = gradcam.generate_cam_for_image(...)

# 4. Display results
print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']:.2f}%")
```

### Video Inference

```python
# 1. Load predictor
predictor = ImagePredictor("checkpoints/best_model.pth")

# 2. Create processor
processor = VideoProcessor(predictor, sampling_rate=30)

# 3. Process video
result = processor.process_video("video.mp4")

# 4. Extract information
print(f"Overall: {result['overall_prediction']}")
print(f"Confidence: {result['overall_confidence']:.2f}%")
print(f"Suspicious frames: {len(result['suspicious_timestamps'])}")
```

---

## Deployment Architecture

### Local Deployment

```
┌──────────────────────────────────────┐
│         User's Computer              │
│  ┌────────────────────────────────┐  │
│  │   Streamlit App (port 8501)    │  │
│  │   - Runs on localhost          │  │
│  │   - Direct file system access  │  │
│  │   - Full GPU/CPU control       │  │
│  └────────────────────────────────┘  │
│          ↕                            │
│  ┌────────────────────────────────┐  │
│  │   Model & Data                 │  │
│  │   - checkpoints/best_model.pth │  │
│  │   - datasets/ (optional)       │  │
│  └────────────────────────────────┘  │
└──────────────────────────────────────┘
```

**Command:** `streamlit run app.py`

### Cloud Deployment (Streamlit Cloud)

```
┌──────────────────────────────────────────┐
│         GitHub Repository                │
│  - app.py                                │
│  - requirements.txt                      │
│  - src/ modules                          │
│  - .streamlit/config.toml                │
│  (excluding datasets/, checkpoints/)     │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│      Streamlit Community Cloud           │
│  ┌────────────────────────────────────┐  │
│  │   Auto-deployed App                │  │
│  │   - Public URL                     │  │
│  │   - CPU-only compute               │  │
│  │   - 1GB RAM limit                  │  │
│  └────────────────────────────────────┘  │
│          ↕                                │
│  ┌────────────────────────────────────┐  │
│  │   External Model Storage           │  │
│  │   - GitHub Releases                │  │
│  │   - Google Drive link              │  │
│  │   - Download on first run          │  │
│  └────────────────────────────────────┘  │
└──────────────────────────────────────────┘
```

**Challenges:**
- Large checkpoint files (>100MB)
- CPU-only inference (slower)
- Memory limits
- No persistent storage

**Solutions:**
- Host model on GitHub Releases
- Implement checkpoint download logic
- Optimize batch processing for CPU
- Add caching with `@st.cache_resource`

---

## Performance Considerations

### Training Performance
- **GPU (CUDA):** ~30-60 minutes for 30 epochs
- **CPU:** ~4-6 hours for 30 epochs
- **Memory:** ~4GB GPU RAM, ~8GB System RAM

### Inference Performance
- **Image (GPU):** ~50-100 ms per image
- **Image (CPU):** ~200-500 ms per image
- **Video (GPU):** ~2-5 seconds per video (100 frames)
- **Video (CPU):** ~30-60 seconds per video (100 frames)

### Optimization Strategies
1. **Batch Processing:** Process multiple frames together
2. **Model Quantization:** Reduce model size for deployment
3. **Face Detection Caching:** Reuse face locations across frames
4. **Sampling Rate Tuning:** Balance accuracy vs. speed
5. **Early Stopping:** Skip remaining frames if confidence is very high

---

## Security & Privacy

### Data Privacy
- **Local Processing:** All inference done client-side (no data sent to servers)
- **No Storage:** Uploaded files processed in memory, not saved
- **Session-based:** Data cleared when browser session ends

### Model Security
- **Checkpoint Integrity:** Verify SHA256 hash before loading
- **Input Validation:** Check file types, sizes, formats
- **Error Handling:** Graceful failures, no sensitive information in errors

---

## Future Architecture Enhancements

1. **Multi-Modal Analysis:**
   - Add audio deepfake detection
   - Fuse visual + audio features

2. **Temporal Modeling:**
   - Use LSTM/GRU for video temporal patterns
   - Detect frame-to-frame inconsistencies

3. **Ensemble Models:**
   - Combine multiple architectures
   - Voting or stacking strategies

4. **Active Learning:**
   - User feedback loop
   - Continual model improvement

5. **API Backend:**
   - FastAPI REST endpoint
   - Microservice architecture
   - Kubernetes deployment

---

## Conclusion

This architecture provides a robust, scalable foundation for deepfake detection. The modular design allows easy extension and maintenance, while the explainability features ensure transparency and trust in the AI system's decisions.

