# VisionIQ – AI, Deep Learning & Computer Vision Foundations

This document provides a comprehensive, student-friendly explanation of all artificial intelligence, machine learning, deep learning, computer vision, and model training concepts implemented in **VisionIQ**.

---

## 1. Foundational Concepts

### 1.1 Machine Learning vs. Deep Learning vs. Computer Vision
* **Computer Vision (CV):**  
  The subfield of artificial intelligence that enables computers to acquire, process, analyze, and understand digital images and videos to extract meaningful numerical or symbolic information.
* **Machine Learning (ML):**  
  A broader paradigm where algorithms learn patterns from empirical data rather than following hardcoded, rule-based instructions (e.g., using linear classifiers or support vector machines).
* **Deep Learning (DL):**  
  A specialized subset of machine learning based on artificial neural networks with multiple representation layers (deep architectures). DL automatically discovers hierarchical feature representations (edges $\rightarrow$ textures $\rightarrow$ object parts $\rightarrow$ spatio-temporal actions) directly from raw pixels without manual feature engineering.

### 1.2 Object Detection vs. Object Tracking vs. Video Action Recognition

| Capability | What it Answers | Input | Output | Primary Model in VisionIQ |
|---|---|---|---|---|
| **Object Detection** | *"What objects are here, and where are they located?"* | 2D Single Frame | Bounding boxes $(x, y, w, h)$, class labels, confidence scores | **YOLOv8n** (Ultralytics) |
| **Object Tracking** | *"Where did this specific object move across consecutive frames?"* | Sequence of Frames | Bounding boxes with consistent Track IDs across time | **ByteTrack** (Planned Future Scope) |
| **Video Action Recognition** | *"What complex human activity or event is occurring over time?"* | 3D Spatio-Temporal Clip (16 frames) | Multi-class action probability distribution | **R(2+1)D-18** (Torchvision Video) |

---

## 2. Deep Learning Video Architecture: R(2+1)D-18

### 2.1 The Problem with Standard 2D and 3D Convolutions
- **2D CNNs (e.g., ResNet-50):**  
  Apply spatial convolutions across height and width $(k \times k)$. They excel at static image classification (e.g., detecting a knife or car), but they have **zero temporal awareness**—they cannot distinguish whether someone is falling down or standing up, or running toward someone vs. away from them.
- **Standard 3D CNNs (e.g., C3D):**  
  Apply 3D spatio-temporal convolutions $(d \times k \times k)$, convolving across time, height, and width simultaneously. While effective, standard 3D convolutions have an **enormous number of parameters**, are computationally expensive, require massive GPU memory, and overfit easily on small or medium datasets.

### 2.2 The Mathematical Innovation of R(2+1)D
The **R(2+1)D** architecture (introduced by Tran et al.) factorizes the full 3D convolution of size $N_{i-1} \times d \times k \times k$ into two consecutive steps:
1. **A 2D Spatial Convolution:** Size $1 \times k \times k$ (convolving spatial dimensions only).
2. **A 1D Temporal Convolution:** Size $d \times 1 \times 1$ (convolving across the time dimension).

```
Standard 3D Convolution:
Input [C, T, H, W] ──► [ (d x k x k) 3D Conv ] ──► ReLU ──► Output

Factorized (2+1)D Convolution:
Input [C, T, H, W] ──► [ (1 x k x k) Spatial Conv ] ──► ReLU ──► [ (d x 1 x 1) Temporal Conv ] ──► ReLU ──► Output
```

### 2.3 Why is (2+1)D Superior?
1. **Doubled Non-Linearity:**  
   Because an additional **Batch Normalization and ReLU** activation is inserted between the spatial and temporal steps, the network has twice the non-linear capacity of a standard 3D CNN of identical depth.
2. **Easier Optimization & Lower Parameters:**  
   Factorization significantly reduces the parameter count compared to full 3D convolutions, making gradient propagation smoother and substantially reducing overfitting.
3. **Kinetics-400 Pretraining:**  
   VisionIQ initializes the backbone with weights pretrained on the massive **Kinetics-400** video benchmark (650,000 video clips), giving the model rich pre-learned spatio-temporal motion primitives before fine-tuning on surveillance data.

---

## 3. Object Detection: YOLOv8

* **YOLO (You Only Look Once):**  
  Unlike two-stage detectors (such as Faster R-CNN) that first generate candidate region proposals and then classify them, YOLO frames object detection as a **single regression problem** directly from image pixels to bounding box coordinates and class probabilities.
* **YOLOv8 Architecture:**
  - **Backbone:** Modified CSPDarknet53 with C2f (cross-stage partial with 2 convolutions) modules for rich multi-scale feature extraction.
  - **Neck:** Path Aggregation Network (PANet) that blends low-level spatial detail with high-level semantic features.
  - **Head:** Anchor-free decoupled head that predicts objectness, bounding box regression, and classification independently.
* **Role in VisionIQ:**  
  VisionIQ loads `yolov8n.pt` (the lightweight nano variant) inside `src/api/classifier.py`. During video analysis, YOLOv8 inspects keyframes to detect:
  - **Class 0:** Person
  - **Classes 1, 2, 3, 5, 7:** Bicycle, Car, Motorcycle, Bus, Truck
  These detections feed directly into the **Spatial Kinematics Engine**.

---

## 4. Multi-Object Tracking & ByteTrack (Status & Future Scope)

* **What is ByteTrack?**  
  Most multi-object trackers discard low-confidence detection boxes (e.g., confidence $< 0.5$) to avoid false tracks. However, in CCTV video, objects frequently experience motion blur, occlusion, or poor lighting, causing their detection confidence to temporarily drop. Discarding these boxes causes fragmented trajectories and lost track IDs.  
  **ByteTrack** retains *all* detection boxes and uses a two-stage association strategy:
  1. Associate high-confidence detections with existing tracklets using Kalman filter position prediction and IoU matching.
  2. Associate the remaining unassigned tracklets with *low-confidence* detections, successfully maintaining tracks through occlusions.
* **Academic Clarity for Examiners:**  
  In the current implementation of VisionIQ, temporal continuity is handled via **sliding-window event clustering** and frame-by-frame person IoU overlaps. Standalone ByteTrack multi-camera ID re-identification is cataloged as a **Future Scope Enhancement**.

---

## 5. The DCSASS Benchmark Dataset

VisionIQ is trained and evaluated on the **DCSASS (Dataset for CCTV Surveillance and Suspicious Activity)** benchmark:

### 5.1 Dataset Composition & Classes
The dataset contains **7,514 verified video clips** divided across 7 classes:

| Class Index | Activity Class | Description | Verified Clips |
|---|---|---|---|
| 0 | **Normal** | Everyday human activity (walking, standing, working) | 1,545 |
| 1 | **Fighting** | Physical altercations, punching, brawling | 1,956 |
| 2 | **Robbery** | Armed hold-ups, muggings, physical intimidation | 1,892 |
| 3 | **Shoplifting** | Concealing retail merchandise, theft from stores | 247 |
| 4 | **Burglary** | Forced residential/commercial entry, break-ins | 1,009 |
| 5 | **RoadAccidents** | Vehicular crashes, collisions, pedestrian incidents | 461 |
| 6 | **Vandalism** | Property defacement, destruction, graffiti | 404 |
| **Total** | | | **7,514** |

### 5.2 The Critical Issue: Data Leakage in CCTV Surveillance
A major vulnerability in video surveillance research is **Data Leakage (Background Memorization)**:
- In surveillance datasets, a long continuous CCTV recording (e.g., 10 minutes at a gas station) is cut into dozens of 2-second sub-clips.
- If clips are split **randomly** into train and test sets, clips from the *exact same camera recording* end up in both sets.
- The neural network simply memorizes the static background features (the gas station sign, the counter, the lighting) rather than learning the human motion, yielding falsely inflated test accuracies (e.g., 95%) that collapse when tested on a new camera.

### 5.3 VisionIQ's Solution: Parent-Video Disjoint Splitting
VisionIQ groups all clips by their `parent_video_id` (the physical recording session) and enforces strict set disjointness:
$$\text{Train}_{\text{parents}} \cap \text{Val}_{\text{parents}} = \emptyset, \quad \text{Train}_{\text{parents}} \cap \text{Test}_{\text{parents}} = \emptyset, \quad \text{Val}_{\text{parents}} \cap \text{Test}_{\text{parents}} = \emptyset$$

* **Train Set (70%):** 5,243 clips
* **Validation Set (15%):** 1,103 clips
* **Test Set (15%):** 1,168 clips (from completely unseen CCTV recordings)

---

## 6. Training Hyperparameters & Optimization

| Hyperparameter | Value | Academic Rationale |
|---|---|---|
| **Base Backbone** | `r2plus1d_18` | Kinetics-400 pretrained factorized 3D CNN. |
| **Input Resolution** | $112 \times 112$ pixels | Standard R(2+1)D spatio-temporal resolution balancing visual detail and memory. |
| **Temporal Sampling** | 16 frames | Uniform linspace sampling across 2-second windows. |
| **Optimizer** | `AdamW` | Adaptive Moment Estimation with decoupled weight decay ($1\times 10^{-4}$). |
| **Learning Rate** | $1\times 10^{-4}$ | Optimal rate for fine-tuning pretrained deep video backbones. |
| **Learning Rate Schedule** | `CosineAnnealingLR` | Smoothly decreases learning rate following a cosine curve down to $1\times 10^{-6}$. |
| **Batch Size** | 4 per GPU batch | Memory-constrained batch size combined with Gradient Accumulation. |
| **Gradient Accumulation** | 2 steps | Simulates an effective batch size of 8 ($4 \times 2$) to stabilize gradient updates. |
| **Loss Function** | Weighted Cross-Entropy | Incorporates inverse-frequency class weights to combat the 24:1 class imbalance. |
| **Precision** | PyTorch AMP (FP16/FP32) | Uses `torch.amp.autocast` and `GradScaler` for faster GPU execution and halved VRAM. |
| **Gradient Clipping** | Max norm 1.0 | Prevents exploding gradients during 3D backpropagation. |
| **Early Stopping** | Patience = 5 epochs | Monitors validation Macro-F1 score to prevent overfitting. |

---

## 7. Model Evaluation Metrics & Actual Project Results

### 7.1 Mathematical Definitions of Evaluation Metrics
* **Accuracy:** Overall proportion of correct predictions:
  $$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$$
* **Precision:** Accuracy of positive alerts (low precision = high false alarms):
  $$\text{Precision} = \frac{TP}{TP + FP}$$
* **Recall (Sensitivity):** Ability to find all true incidents (low recall = missed crimes):
  $$\text{Recall} = \frac{TP}{TP + FN}$$
* **F1-Score:** Harmonic mean of precision and recall:
  $$F_1 = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$
* **Macro-Averaged F1:** Arithmetic mean of F1 scores across all 7 classes (treats all classes equally, penalizing poor performance on minority classes):
  $$\text{Macro } F_1 = \frac{1}{C}\sum_{c=1}^{C} F_{1, c}$$

---

### 7.2 Experimental Results (Phase 1 v1 vs. Phase 1 v2)

Our project completed two rigorous training phases. The table below details the performance comparison on the test set (1,168 unseen clips):

| Activity Class | v1 Test F1 | v2 Test Precision | v2 Test Recall | v2 Test F1-Score | Improvement ($\Delta F_1$) |
|---|---|---|---|---|---|
| **Normal** | 0.354 | 0.521 | 0.610 | **0.562** | $+20.8\%$ |
| **Fighting** | 0.000 | 0.885 | 0.984 | **0.932** | $+93.2\%$ |
| **Robbery** | 0.375 | 0.590 | 0.692 | **0.637** | $+26.2\%$ |
| **Shoplifting** | 0.000 | 0.620 | 0.564 | **0.590** | $+59.0\%$ |
| **Burglary** | 0.353 | 0.551 | 0.250 | **0.344** | $-0.9\%$ |
| **RoadAccidents** | 0.651 | 0.643 | 0.714 | **0.677** | $+2.6\%$ |
| **Vandalism** | 0.154 | 0.640 | 0.235 | **0.344** | $+19.0\%$ |
| **Overall Accuracy** | **38.14%** | — | — | **66.70%** | **$+28.56\%$** |
| **Macro Avg F1** | **0.270** | 0.636 | 0.578 | **0.584** | **$+31.41\%$** |
| **Weighted Avg F1** | **0.357** | 0.659 | 0.667 | **0.648** | **$+29.08\%$** |

> [!IMPORTANT]
> In Phase 1 (v1), Fighting and Shoplifting scored **0.0 F1** due to extreme dataset imbalance and poor split distributions. In Phase 1 (v2), through targeted clip enrichment, parent-video disjoint balancing, weighted cross-entropy loss, and cosine learning rate decay, **Fighting F1 reached 0.932** with **98.4% recall**, and overall model accuracy leaped from **38.14% to 66.70%**!

---

## 8. Calibrated Multimodal Event Classifier

A pure deep learning action classifier operating on raw video often makes visually plausible but physically impossible predictions. VisionIQ implements a **Calibrated Multimodal Event Classifier** (`src/api/classifier.py`) that incorporates three stages of post-inference reasoning:

```
[Raw R(2+1)D Logits] ──► [Bayesian Prior Logit Adjustment] ──► [Spatial Kinematics Verification] ──► Final Calibrated Output
```

### 8.1 Bayesian Prior Logit Calibration
Real-world datasets suffer from label frequency bias: classes with more training examples (e.g., Robbery: 1,330 clips) produce larger unnormalized logits than minority classes (Fighting: 56 clips in v1).  
We apply **Bayesian Logit Adjustment**:
$$\text{logit}_c' = \text{logit}_c - \tau \cdot \ln P(c)$$
Where $P(c)$ is the empirical prior probability of class $c$ in the training data, and $\tau = 0.5$ is the temperature parameter. This penalizes over-represented classes and boosts under-represented classes proportionally.

### 8.2 Spatial Kinematics & Farneback Optical Flow
We sample keyframes from the clip and extract physical metrics:
1. **Person Count & Proximity:** YOLOv8 detects bounding boxes for all persons. We calculate the minimum normalized distance between persons:
   $$\text{DistRatio} = \frac{\sqrt{(x_1 - x_2)^2 + (y_1 - y_2)^2}}{\text{AvgWidth}}$$
2. **Bounding Box Overlap (IoU):** Measures physical collision or entanglement between individuals:
   $$\text{IoU} = \frac{\text{Area}(B_1 \cap B_2)}{\text{Area}(B_1 \cup B_2)}$$
3. **Dense Optical Flow (Farneback):** Calculates motion vectors between consecutive grayscale frames using `cv2.calcOpticalFlowFarneback`, computing the mean magnitude of pixel motion.

### 8.3 Disambiguation Rules
- **Fighting Disambiguation:** Physical combat requires at least two people in close physical proximity $(\text{DistRatio} < 1.85 \text{ or } \text{IoU} > 0.04)$ with high motion energy $(\text{Motion} > 0.75)$. If the raw model predicts Robbery or Burglary on a clip meeting these physical criteria, the classifier overrides the label to **Fighting** with high confidence.
- **Normal Motion Filtering:** If the model predicts Normal, but high-velocity collision is detected $(\text{IoU} > 0.12, \text{Motion} > 1.2, \text{Persons} \ge 2)$, the event is flagged for human review.
