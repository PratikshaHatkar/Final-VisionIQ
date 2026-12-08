# VisionIQ – Project Overview & Fundamentals

> **Project Title:** VisionIQ – AI-Based Intelligent Video Surveillance and Suspicious Activity Recognition with Semantic Video Retrieval  
> **Domain:** Artificial Intelligence, Deep Learning, Computer Vision, Full-Stack Web Systems  
> **Target Audience:** Academic Examiners, Project Evaluation Committee, and Computer Engineering Viva Panel  

---

## 1. What is VisionIQ?

**VisionIQ** is an end-to-end, multi-tenant intelligent video surveillance system designed to transform passive CCTV camera networks into active, automated security systems. 

Unlike traditional security setups where recorded footage sits idle on hard drives until an incident is reported, VisionIQ continuously processes video streams using state-of-the-art computer vision and deep learning models. It automatically detects, classifies, timestamps, and extracts evidence for anomalous and suspicious human behaviors—such as **Fighting, Robbery, Burglary, Shoplifting, Vandalism, and Road Accidents**—while distinguishing them from normal daily activities.

Furthermore, VisionIQ features an offline, privacy-preserving **Semantic Video Retrieval engine (RAG)** that allows security personnel to query surveillance history in plain natural English (e.g., *"Show me any fighting incidents with high confidence"* or *"Were there any robberies after 8 PM?"*) without manually watching hundreds of hours of video.

---

## 2. What Problem Does This Project Solve?

Modern public and private infrastructure relies heavily on closed-circuit television (CCTV) cameras. However, the existing surveillance paradigm suffers from three critical bottlenecks:

1. **The "Human Attention Deficit" Problem:**  
   Security control rooms often monitor dozens or hundreds of camera feeds simultaneously. Cognitive studies in security operations demonstrate that after just **20 minutes of continuous monitoring**, a human operator misses up to **95% of screen activity** due to visual fatigue and divided attention.

2. **The "Post-Mortem Investigation" Delay:**  
   Traditional CCTV is strictly reactive. When a crime or accident occurs, security officers must spend hours or days manually scrubbing through gigabytes of recorded video to locate a 10-second clip of interest. During active threats, this delay can be catastrophic.

3. **High False Alarms and Lack of Context:**  
   Basic motion-detection cameras trigger alerts for irrelevant visual changes (tree branches swaying, shadow movements, lighting flickers, stray animals). They lack the spatio-temporal reasoning required to understand human interactions.

**VisionIQ solves these problems** by providing automated, real-time spatio-temporal action recognition that filters out normal movement and flags only genuine security anomalies with timestamped forensic evidence.

---

## 3. Why is Traditional CCTV Surveillance Insufficient?

| Parameter | Traditional CCTV Surveillance | VisionIQ Intelligent Surveillance |
|---|---|---|
| **Operational Nature** | **Passive & Reactive:** Records video to a Digital Video Recorder (DVR) for post-incident review. | **Active & Proactive:** Analyzes video frames automatically to detect security threats. |
| **Operator Dependency** | Requires constant human visual inspection; prone to fatigue and distraction. | AI model analyzes every second of video tirelessly and consistently. |
| **Searchability** | Primitive: Users can only search by camera channel and timestamp. | Semantic: Search surveillance events using natural language queries and filters. |
| **Alerting** | None (or basic pixel-change motion alerts with high false alarm rates). | Calibrated multi-class activity classification with confidence scores and evidence clips. |
| **Evidence Extraction** | Manual video export, trimming, and screenshot taking by operators. | Automated generation of keyframe evidence snapshots and isolated video clips. |
| **Data Privacy** | Physical DVR access or basic shared passwords without user-level data isolation. | Strict multi-tenant data privacy: Each user accesses only their own videos, events, and AI queries. |

---

## 4. Main Objectives of VisionIQ

1. **Automated Spatio-Temporal Action Recognition:**  
   To design and train a 3D factorized convolutional neural network—**R(2+1)D-18**—on the benchmark DCSASS surveillance dataset to classify video clips into 7 distinct categories (Normal + 6 anomalous classes).

2. **Multimodal Calibration & Disambiguation:**  
   To develop a hybrid event classifier combining deep action logits, **Bayesian prior logit adjustment**, **YOLOv8 spatial object detection**, and **Farneback dense optical flow** to eliminate false positives and disambiguate complex activities (e.g., distinguishing close-quarters fighting from normal walking or single-person burglary).

3. **End-to-End Enterprise System:**  
   To build a robust, production-ready system with a modern **React dashboard** and a high-performance **FastAPI asynchronous backend**.

4. **Dual-Database Architecture with High Availability:**  
   To implement primary document storage in **MongoDB** for flexible video metadata and incident history, coupled with an automatic **SQLite fallback** ensuring the system operates reliably even during database outages.

5. **Semantic Video Retrieval & Grounded AI Assistant:**  
   To engineer an offline, privacy-first Retrieval-Augmented Generation (RAG) system using **TF-IDF vector space modeling and cosine similarity** that translates natural language questions into database filters and generates hallucination-free answers.

6. **Strict Multi-Tenant Data Privacy:**  
   To ensure that every resource (video files, detection logs, evidence snapshots, clips, live cameras, and chat interactions) is strictly scoped to the authenticated user's ID, preventing Insecure Direct Object Reference (IDOR) attacks.

---

## 5. Major Implemented Features

1. **CCTV Video Ingestion & Processing:**
   - Multi-format video upload (`.mp4`, `.avi`, `.mov`, `.mkv`).
   - Automated video metadata extraction (FPS, frame count, resolution, duration) using OpenCV.
   - Background asynchronous processing using FastAPI `BackgroundTasks`.

2. **Sliding-Window Temporal Action Recognition:**
   - Uniform 16-frame temporal sampling across sliding time windows (default: 2.0s window, 1.0s stride).
   - Inference via fine-tuned R(2+1)D-18 model.
   - Adjacent window event clustering and temporal boundary consolidation.

3. **Multimodal Calibrated Event Classification:**
   - Bayesian prior logit calibration to handle dataset class imbalance.
   - YOLOv8 keyframe inspection for person and vehicle detection.
   - Inter-person distance ratios, bounding box Intersection over Union (IoU), and Farneback optical flow motion estimation.

4. **Forensic Evidence Generation & Storage:**
   - Automatic extraction of peak-confidence JPEG evidence snapshots.
   - Automatic generation of trimmed MP4 evidence clips (`storage/evidence/clips/{event_id}.mp4`).
   - Cloudinary integration for cloud CDN image serving with automatic local fallback.
   - Original videos and video clips stored locally for security and cost control.

5. **Live Multi-Camera Surveillance (RTSP & Webcam):**
   - Live camera registration supporting RTSP streams, local webcams, and synthetic feeds.
   - Low-latency MJPEG stream broadcasting via HTTP multipart endpoints.
   - Multi-threaded background frame capture with a thread-safe rolling frame buffer.
   - Real-time WebSocket incident alerts (`/api/live/ws/notifications`).

6. **Semantic Search & Grounded AI Assistant:**
   - Natural language query parser with prompt-injection sanitization.
   - Synonym expansion across crime categories.
   - Wall-clock time reconciliation (e.g., "after 8 PM") against video timestamps.
   - TF-IDF and cosine similarity semantic ranking.
   - Zero-hallucination answer synthesis grounded exclusively in verified database records.

7. **Security & Authentication:**
   - User registration and login with secure password hashing (`pbkdf2_sha256` / `bcrypt`).
   - Stateless JWT tokens stored in secure HttpOnly cookies and localStorage.
   - Complete route protection across frontend pages and backend endpoints.

---

## 6. Complete End-to-End Workflow

The journey of a video file through VisionIQ proceeds through eight distinct stages:

```
[User Uploads CCTV Video via React Dashboard]
                    │
                    ▼
[FastAPI Video Upload Endpoint: /api/videos/upload]
  ├── Validates extension (.mp4, .avi, etc.) and file integrity
  ├── Probes metadata via OpenCV (FPS, resolution, duration)
  ├── Saves raw file to local storage (storage/videos/{video_id}_{filename})
  └── Stores video record in MongoDB / SQLite with authenticated user_id
                    │
                    ▼
[User Triggers Video Analysis: /api/videos/{id}/process]
  ├── Validates user ownership (Prevents IDOR)
  └── Dispatches background worker task (process_video_background)
                    │
                    ▼
[Sliding-Window Video Decomposition]
  ├── Slices video into 2.0-second temporal windows with 1.0-second stride
  └── Uniformly samples 16 frames per window (resized to 112x112 RGB)
                    │
                    ▼
[Deep Learning Inference: R(2+1)D-18 Neural Network]
  ├── Preprocessed tensor: Shape (1, 3, 16, 112, 112)
  ├── Normalized with Kinetics-400 mean & standard deviation
  └── Produces raw logits across 7 action classes
                    │
                    ▼
[Multimodal Verification & Calibration]
  ├── Bayesian logit adjustment counteracts training class imbalance
  ├── YOLOv8 detects humans and vehicles in window keyframes
  ├── Farneback Optical Flow measures kinetic energy
  └── Rules verify physical plausibility (e.g., Fighting requires 2+ people in close proximity)
                    │
                    ▼
[Event Consolidation & Evidence Extraction]
  ├── Clusters consecutive positive windows into a single coherent event
  ├── Extracts peak-confidence keyframe as JPEG snapshot
  ├── Cloudinary uploads snapshot (or saves locally to storage/evidence/)
  ├── Trims and saves exact video sub-clip to storage/evidence/clips/{event_id}.mp4
  └── Persists event record linked to video_id and user_id in MongoDB / SQLite
                    │
                    ▼
[Frontend Presentation & Semantic Querying]
  ├── React dashboard updates video status from 'processing' to 'completed'
  ├── Events Table displays timestamped alerts with confidence badges
  ├── Evidence Modal previews high-resolution snapshots and plays evidence MP4 clip
  └── AI Chatbot allows operator to query incident history using natural language
```

---

## 7. What Makes VisionIQ Different? (Key Innovations)

1. **Factorized (2+1)D Spatio-Temporal Convolutions:**  
   Unlike 2D CNNs (which analyze static frames independently and miss temporal motion) or standard 3D CNNs (which are computationally heavy and prone to overfitting), R(2+1)D decomposes 3D filters into separate spatial and temporal convolutions. This achieves superior motion modeling with lower computational overhead.

2. **Multimodal Spatial Kinematics Verification:**  
   Pure action recognition models frequently misclassify visual patterns (for example, two people hugging or walking closely might trigger a false "Fighting" alert). VisionIQ combines R(2+1)D action recognition with **YOLOv8 bounding-box kinematics** (person counts, IoU overlap, inter-person distance) and **dense optical flow**, preventing false alarms through physical validation.

3. **Parent-Video Disjoint Splitting (Zero Data Leakage):**  
   Many academic surveillance projects report unrealistically high test accuracies because short clips from the *same* CCTV recording (identical camera angle, background, and lighting) exist in both training and test sets. VisionIQ enforces **Parent-Video Disjoint Splitting**, ensuring the model generalizes to completely unseen camera scenes.

4. **Privacy-Preserving Offline Semantic Retrieval:**  
   Rather than sending sensitive CCTV footage and incident logs to third-party cloud LLMs (such as OpenAI), VisionIQ uses an on-premise, mathematically grounded TF-IDF vector ranking engine with regex-based semantic parsing. This guarantees **zero data leakage, zero API costs, and zero hallucinations**.

5. **Multi-Tenant User Data Privacy:**  
   VisionIQ is engineered as a secure multi-user software platform. Every video, event, thumbnail, and chat query is authenticated and filtered by the user's verified session identity, preventing cross-user data leakage.

---

## 8. Feature Implementation Status Matrix

To provide total academic honesty during evaluation, the table below outlines the exact state of all capabilities within the codebase:

| Capability | Module / File | Status | Notes |
|---|---|---|---|
| R(2+1)D-18 Action Recognition | `src/model.py`, `src/inference.py` | **Fully Implemented** | Fine-tuned on 7 DCSASS classes, 66.7% test accuracy. |
| YOLOv8 Object Detection | `src/api/classifier.py` | **Fully Implemented** | Detects persons and vehicles for kinematics validation. |
| Dense Optical Flow | `src/api/classifier.py` | **Fully Implemented** | Farneback algorithm measures physical motion magnitude. |
| Bayesian Prior Logit Calibration | `src/api/classifier.py` | **Fully Implemented** | Adjusts logits based on empirical training class counts. |
| Video Upload & Sliding Window | `src/api/main.py`, `src/api/service.py` | **Fully Implemented** | Async background processing with OpenCV frame slicing. |
| Evidence Snapshots & Clips | `src/api/storage_services/` | **Fully Implemented** | Local MP4 sub-clips and JPEG snapshots. |
| Cloudinary Image Storage | `src/api/storage_services/cloudinary_storage.py` | **Fully Implemented** | Cloud CDN image uploads with seamless local disk fallback. |
| Local Video Storage | `src/api/storage_services/storage_manager.py` | **Fully Implemented** | CCTV videos and evidence clips stored locally on disk. |
| Dual Database (MongoDB + SQLite) | `src/api/storage.py`, `src/api/database.py`, `src/api/mongo.py` | **Fully Implemented** | Primary MongoDB persistence with automatic SQLite fallback. |
| User Authentication & IDOR Guard | `src/api/auth.py`, `src/api/main.py` | **Fully Implemented** | Password hashing, JWT sessions, strict user data isolation. |
| Live Surveillance & WebSockets | `src/api/live/` | **Fully Implemented** | RTSP/webcam stream ingestion, MJPEG output, WebSocket alerts. |
| Semantic Search & Grounded Chatbot | `src/api/nlp/` | **Fully Implemented** | TF-IDF vector space ranking, injection defense, zero hallucinations. |
| ByteTrack Multi-Object Tracking | Future Scope | **Planned / Future Scope** | Kinematics currently use frame-by-frame YOLOv8 + IoU. Standalone ByteTrack trajectory re-identification across camera handoffs is planned. |
| FAISS Dense Vector Embeddings | Future Scope | **Planned / Future Scope** | Semantic retrieval currently uses TF-IDF cosine similarity. FAISS with neural CLIP embeddings is planned. |
| External Cloud LLM Integration | Future Scope | **Planned / Future Scope** | Deliberately omitted for surveillance privacy and zero cost; grounded template engine is active. |
