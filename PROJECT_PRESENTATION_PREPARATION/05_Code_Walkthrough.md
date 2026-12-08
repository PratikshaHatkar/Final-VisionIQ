# VisionIQ – Module-by-Module Code Walkthrough

This document breaks down the most critical source files in **VisionIQ**, highlighting key functions, data structures, and algorithms with code snippets from the actual repository.

---

## 1. Deep Learning Model Architecture (`src/model.py`)

### What This File Does
Defines the neural network architecture used for video action recognition. It loads the factorized 3D CNN backbone (**R(2+1)D-18**) pretrained on Kinetics-400 and replaces the classification head with our custom 7-class surveillance head.

### Key Code Snippet
```python
class ActionRecognitionModel(nn.Module):
    """
    Spatiotemporal Video Action Recognition Model based on R(2+1)D-18
    pretrained on Kinetics-400 with fine-tuning head.
    """
    def __init__(self, num_classes=NUM_CLASSES, pretrained=True, freeze_early_layers=False):
        super(ActionRecognitionModel, self).__init__()
        
        # Load Kinetics-400 pretrained factorized (2+1)D backbone
        weights = R2Plus1D_18_Weights.DEFAULT if pretrained else None
        self.backbone = vmodels.r2plus1d_18(weights=weights)
        
        if freeze_early_layers and pretrained:
            # Freeze stem and first 2 residual blocks to preserve low-level motion features
            for param in self.backbone.stem.parameters():
                param.requires_grad = False
            for param in self.backbone.layer1.parameters():
                param.requires_grad = False
            for param in self.backbone.layer2.parameters():
                param.requires_grad = False
                
        # Replace default 400-class head with our 7-class surveillance action head
        in_features = self.backbone.fc.in_features
        self.backbone.fc = nn.Sequential(
            nn.Dropout(p=0.5),
            nn.Linear(in_features, num_classes)
        )

    def forward(self, x):
        # Expected input shape: (Batch, Channels=3, Time=16, Height=112, Width=112)
        return self.backbone(x)
```

### Explanation for Examiners
- `vmodels.r2plus1d_18(weights=weights)`: Pulls the standard factorized 3D architecture from Torchvision with pretrained Kinetics-400 weights.
- `freeze_early_layers`: Locks low-level spatio-temporal feature extractors so training gradients only update higher-level semantic layers, preventing catastrophic forgetting.
- `self.backbone.fc = nn.Sequential(...)`: Replaces the final 400-dimensional linear layer with a 50% Dropout layer (for regularization) and a new `Linear(512, 7)` layer projecting to our 7 DCSASS classes.

---

## 2. Dataset Pipeline & Fast Frame Seeking (`src/dataset_v2.py`)

### What This File Does
Handles video loading, temporal uniform sampling, spatial resizing, data augmentation, and batch collation.

### Key Code Snippet: Fast Seeking Frame Extraction
```python
def _load_frames(self, video_path):
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if total_frames <= 0 or not cap.isOpened():
        cap.release()
        return np.zeros((self.num_frames, self.img_size, self.img_size, 3), dtype=np.float32)
        
    # Uniform linspace index selection across video length
    indices = np.linspace(0, max(0, total_frames - 1), self.num_frames, dtype=int)
    frames = []
    
    # Fast seeking using hardware frame pointers
    for target_idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(target_idx))
        ret, frame = cap.read()
        if ret and frame is not None and frame.size > 0:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, (self.img_size, self.img_size))
            frames.append(frame)
        elif len(frames) > 0:
            frames.append(frames[-1].copy()) # Fallback: duplicate last frame
        else:
            frames.append(np.zeros((self.img_size, self.img_size, 3), dtype=np.uint8))
            
    cap.release()
    return np.array(frames, dtype=np.float32)
```

### Explanation for Examiners
- `np.linspace(0, total_frames - 1, 16)`: Instead of reading every single frame sequentially (which is very slow), `np.linspace` calculates 16 evenly spaced frame positions across the clip.
- `cap.set(cv2.CAP_PROP_POS_FRAMES, target_idx)`: Instructs the video decoder to jump directly to the target frame index.
- Shape transformation: Converts OpenCV's native BGR to RGB, resizes to $112 \times 112$, normalizes with Kinetics-400 statistics, and transposes from $(T, H, W, C)$ to $(C, T, H, W)$ for PyTorch.

---

## 3. Multimodal Calibrated Classifier (`src/api/classifier.py`)

### What This File Does
Implements post-inference reasoning by combining R(2+1)D action logits, Bayesian prior calibration, YOLOv8 object detections, and Farneback optical flow.

### Key Code Snippets

#### 1. Bayesian Logit Adjustment
```python
# Empirical class counts to compute log-priors
CLASS_PRIORS = np.array([TRAIN_CLASS_COUNTS.get(c, 100) / TOTAL_TRAIN_SAMPLES for c in CLASSES], dtype=np.float32)
LOG_PRIORS = np.log(np.maximum(CLASS_PRIORS, 1e-6))

# Apply Bayesian Logit Adjustment
cal_logits = raw_logits - self.tau * self.log_priors
cal_probs = np.exp(cal_logits - np.max(cal_logits))
cal_probs = cal_probs / np.sum(cal_probs)
```

#### 2. YOLOv8 Keyframe Detection & Spatial Overlap (IoU)
```python
# Detect persons and compute Intersection over Union (IoU)
for p_boxes in person_boxes_per_frame:
    if len(p_boxes) >= 2:
        for i in range(len(p_boxes)):
            for j in range(i + 1, len(p_boxes)):
                b1, b2 = p_boxes[i], p_boxes[j]
                # Compute bounding box intersection area
                xA = max(b1[0], b2[0])
                yA = max(b1[1], b2[1])
                xB = min(b1[2], b2[2])
                yB = min(b1[3], b2[3])
                interArea = max(0.0, xB - xA) * max(0.0, yB - yA)
                boxAArea = (b1[2] - b1[0]) * (b1[3] - b1[1])
                boxBArea = (b2[2] - b2[0]) * (b2[3] - b2[1])
                iou = interArea / float(boxAArea + boxBArea - interArea + 1e-6)
                if iou > max_iou:
                    max_iou = float(iou)
```

#### 3. Farneback Dense Optical Flow
```python
# Compute dense optical flow between consecutive grayscale frames
flow = cv2.calcOpticalFlowFarneback(
    prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0
)
mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
motion_mags.append(float(np.mean(mag)))
```

### Explanation for Examiners
- **Why logit adjustment?** Without adjustment, the neural network exhibits a statistical bias toward frequently seen classes (like Robbery) and under-predicts rare classes. Subtracting $\tau \cdot \ln P(c)$ mathematically re-balances the decision boundary.
- **Why optical flow and IoU?** If two bounding boxes labeled "Person" overlap significantly ($\text{IoU} > 0.04$) and high pixel velocity is detected ($\text{Motion} > 0.75$), the system identifies physical contact and combat dynamics, validating or overriding the classification to "Fighting".

---

## 4. Video Analysis & Background Worker (`src/api/service.py`)

### What This File Does
Orchestrates the entire offline video processing workflow: sliding window extraction, model inference, adjacent event clustering, and evidence clip extraction.

### Key Code Snippet: Event Clustering & Clip Trimming
```python
# Cluster adjacent positive windows into single coherent events
events = []
current_event = None

for win in window_predictions:
    if win["is_suspicious"]:
        if current_event is None:
            current_event = {
                "activity_label": win["activity"],
                "start_timestamp": win["start_sec"],
                "end_timestamp": win["end_sec"],
                "max_confidence": win["confidence"],
                "peak_frame": win["middle_frame"]
            }
        elif win["activity"] == current_event["activity_label"]:
            # Extend ongoing event window
            current_event["end_timestamp"] = win["end_sec"]
            if win["confidence"] > current_event["max_confidence"]:
                current_event["max_confidence"] = win["confidence"]
                current_event["peak_frame"] = win["middle_frame"]
    else:
        if current_event is not None:
            events.append(current_event)
            current_event = None
```

### Trimming and Saving Evidence Video Clips
```python
# Trim exact event video snippet using OpenCV VideoWriter
start_idx = int(ev["start_timestamp"] * fps)
end_idx = int(ev["end_timestamp"] * fps)
event_frames = all_frames[start_idx:end_idx]

temp_clip_path = os.path.join(TEMP_DIR, f"{event_id}.mp4")
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(temp_clip_path, fourcc, fps, (width, height))
for f in event_frames:
    out.write(f)
out.release()

# Save locally to storage/evidence/clips/{event_id}.mp4
clip_info = storage_mgr.save_evidence_clip(
    clip_path=temp_clip_path,
    user_id=owner_id,
    event_id=event_id
)
```

---

## 5. Storage Manager & Asset Management (`src/api/storage_services/storage_manager.py`)

### What This File Does
Centralizes all media routing: saves videos locally on disk, generates and uploads thumbnails and screenshots to Cloudinary, and provides local fallback.

### Key Code Snippet
```python
def save_uploaded_video(self, local_staging_path: str, filename: str, user_id: str, video_id: str):
    """Saves original CCTV video into local storage/videos/ directory."""
    safe_name = f"{video_id}_{os.path.basename(filename)}"
    permanent_local_path = os.path.join(VIDEOS_DIR, safe_name)

    if os.path.abspath(local_staging_path) != os.path.abspath(permanent_local_path):
        if os.path.exists(local_staging_path):
            shutil.copy2(local_staging_path, permanent_local_path)

    file_size = os.path.getsize(permanent_local_path)
    return {
        "storage_provider": "local",
        "file_path": permanent_local_path,
        "file_size": file_size,
        "filename": filename,
        "r2_key": None
    }
```

```python
def save_evidence_screenshot(self, frame: np.ndarray, user_id: str, event_id: str):
    """Uploads screenshot to Cloudinary, with transparent local disk fallback."""
    if self.cloudinary.is_configured():
        try:
            res = self.cloudinary.upload_evidence_screenshot(frame, user_id=user_id, event_id=event_id)
            if res.get("secure_url"):
                return {
                    "storage_provider": "cloudinary",
                    "cloudinary_public_id": res.get("public_id"),
                    "evidence_snapshot": res.get("secure_url"),
                    "local_path": None
                }
        except Exception as e:
            print(f"[StorageManager Warning] Cloudinary failed ({e}), falling back to local.")

    # Local Disk Fallback
    local_name = f"{event_id}.jpg"
    local_path = os.path.join(EVIDENCE_DIR, local_name)
    cv2.imwrite(local_path, frame, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
    return {
        "storage_provider": "local",
        "cloudinary_public_id": None,
        "evidence_snapshot": f"/api/evidence/{local_name}",
        "local_path": local_path
    }
```

---

## 6. Unified Storage Repository with Dual DB (`src/api/storage.py`)

### What This File Does
Implements the Data Access Object (DAO) pattern, dynamically persisting records to **MongoDB** (primary document database) and mirroring to **SQLite** (relational fallback).

### Key Code Snippet: Multi-Tenant Ownership & Fallback
```python
def is_evidence_owned_by_user(self, filename: str, user_id: str) -> bool:
    """Validates whether an evidence snapshot image is owned by user_id to prevent IDOR."""
    clean_fn = os.path.basename(filename)
    clean_id = os.path.splitext(clean_fn)[0]

    # 1. Try Primary MongoDB
    db = get_mongo_db()
    if db is not None:
        try:
            ev = db["events"].find_one({
                "user_id": user_id,
                "$or": [
                    {"evidence_snapshot": {"$regex": re.escape(clean_fn)}},
                    {"event_id": clean_id}
                ]
            })
            if ev:
                return True
        except Exception:
            pass

    # 2. Resilient Fallback to SQLite
    with SessionLocal() as sq_db:
        ev = sq_db.query(Event).filter(
            Event.user_id == user_id,
            (Event.evidence_snapshot.like(f"%{clean_fn}%")) | (Event.id == clean_id)
        ).first()
        if ev:
            return True

    return False
```

---

## 7. Semantic Video Retrieval & RAG (`src/api/nlp/`)

### Key Components

#### 1. Prompt Injection Sanitization (`src/api/nlp/parser.py`)
```python
INJECTION_PATTERNS = [
    r"ignore\s+(?:all\s+|previous\s+|prior\s+)*instructions",
    r"system\s*prompt",
    r"drop\s+table",
    r"delete\s+from",
    r"<\s*script[^>]*>.*?<\s*/\s*script\s*>",
]

def sanitize_query(query: str):
    was_injection = False
    cleaned = query.strip()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, cleaned, re.IGNORECASE):
            was_injection = True
            cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip(), was_injection
```

#### 2. TF-IDF & Cosine Similarity Ranking (`src/api/nlp/semantic.py`)
```python
class SemanticRanker:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words='english', lowercase=True)

    def rank_events(self, query: str, events: List[Dict[str, Any]], top_k: int = 10):
        corpus = [format_event_description(ev) for ev in events]
        all_texts = corpus + [query]
        tfidf_matrix = self.vectorizer.fit_transform(all_texts)
        
        # Query vector is the last row; event vectors are the rest
        query_vec = tfidf_matrix[-1]
        event_vecs = tfidf_matrix[:-1]
        sim_scores = cosine_similarity(query_vec, event_vecs).flatten()

        ranked = []
        for idx, ev in enumerate(events):
            sim = float(sim_scores[idx])
            conf = float(ev.get("confidence", 0.0))
            # Composite relevance: 50% semantic text similarity + 50% model confidence
            relevance = round(0.5 * sim + 0.5 * conf, 4)
            ranked.append((ev, relevance))

        ranked.sort(key=lambda x: x[1], reverse=True)
        return ranked[:top_k]
```
