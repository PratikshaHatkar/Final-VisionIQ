# VisionIQ – System Architecture & Data Flow

This document details the complete architectural design of **VisionIQ**, including high-level system components, interaction flows, data flow diagrams (DFD), and the deep learning video processing pipeline.

---

## 1. High-Level System Architecture Diagram

```mermaid
flowchart TD
    subgraph ClientLayer ["1. Presentation Layer (Frontend - React 18 + Vite + Tailwind)"]
        Landing["Landing Page / Auth"]
        Dashboard["Overview & Stats Dashboard"]
        VideoIngest["Video Ingestion & Analysis UI"]
        EventsTable["Events & Evidence Reviewer"]
        LiveView["Multi-Camera Live Grid"]
        AIChat["Semantic Search & Chatbot UI"]
    end

    subgraph GatewayLayer ["2. API Gateway & Security Layer (FastAPI ASGI)"]
        CORS["CORS & Cookie Parser"]
        AuthMiddleware["JWT Authentication & IDOR Guard"]
        Router["REST Router & WebSocket Broker"]
    end

    subgraph ComputeEngine ["3. AI / ML Inference Pipeline (PyTorch + OpenCV + YOLO)"]
        SlidingWindow["Sliding Window Slicer (2.0s window / 1.0s stride)"]
        FrameSampler["Uniform 16-Frame Sampler (112x112 RGB)"]
        R2Plus1D["R(2+1)D-18 Spatio-Temporal Action Classifier"]
        Classifier["Calibrated Multimodal Event Classifier"]
        YOLO["YOLOv8n Object Detector (Persons / Vehicles)"]
        Flow["Farneback Dense Optical Flow (Kinematics)"]
        Consolidator["Event Clustering & Deduplication Engine"]
    end

    subgraph StorageLayer ["4. Data & Media Persistence Engine"]
        MongoDB[("Primary MongoDB: videos, events, cameras")]
        SQLite[("High-Availability SQLite Fallback (SQLAlchemy)")]
        LocalVideoStorage["Local Disk: storage/videos/ & storage/evidence/clips/"]
        CloudinaryCDN["Cloudinary Image CDN (Screenshots & Thumbnails)"]
    end

    subgraph NLPEngine ["5. Semantic Retrieval & RAG Assistant"]
        Sanitizer["Prompt Injection Sanitizer"]
        Parser["Natural Query & Time Filter Parser"]
        TFIDF["TF-IDF Vector Space Model (1-2 N-Grams)"]
        Ranker["Cosine Similarity & Confidence Ranker"]
        Synthesizer["Grounded Answer Synthesizer (Zero Hallucination)"]
    end

    %% Connections
    ClientLayer <==>|REST JSON / JWT| GatewayLayer
    LiveView <==>|WebSocket Alerts / MJPEG Stream| GatewayLayer
    GatewayLayer --> ComputeEngine
    ComputeEngine --> Classifier
    Classifier --> YOLO
    Classifier --> Flow
    Classifier --> Consolidator
    Consolidator --> StorageLayer
    GatewayLayer <==> StorageLayer
    GatewayLayer <==> NLPEngine
    NLPEngine <==> StorageLayer
```

---

## 2. Architectural Layers Explanation

### Layer 1: Presentation Layer (React Client)
The user interface is an enterprise-grade Single Page Application (SPA) built with React 18 and Vite:
- **State Management & Authentication Context (`AuthContext.jsx`):** Holds user profile data and JWT access tokens, persisting sessions across page refreshes.
- **Protected Routing (`ProtectedRoute.jsx`):** Intercepts unauthorized navigation and redirects unauthenticated users to the login/landing view.
- **Visual Presentation:** Uses Tailwind CSS to implement an operational Dark Theme mimicking modern Security Operations Center (SOC) environments.
- **Asynchronous Data Fetching:** Uses Axios with centralized interceptors (`client.js`) that automatically attach Bearer tokens and catch 401 Unauthorized states.

### Layer 2: API Gateway & Security Layer (FastAPI)
The backend interface handles request routing, authorization, and process distribution:
- **CORS & Credentials:** Allows secure cross-origin communication between `localhost:5173` and `localhost:8000` supporting cookies.
- **Stateless JWT Verification (`auth.py`):** Decodes HMAC-SHA256 tokens on every secured endpoint.
- **Strict IDOR Prevention:** The authenticated `user_id` is extracted strictly from the validated cryptographic token. Database queries enforce `{"user_id": current_user["id"]}` so users can never access, query, or delete other users' videos or evidence.
- **Background Worker Dispatch:** Uses FastAPI `BackgroundTasks` so long-running video inference jobs do not block HTTP request/response lifecycles.

### Layer 3: AI Inference & Video Processing Engine
The core computational pipeline transforms raw video streams into forensic security events:
- Slices incoming video into overlapping temporal segments using sliding windows.
- Uniformly samples 16 frames per segment using OpenCV fast seeking.
- Executes deep spatio-temporal action classification with the fine-tuned R(2+1)D-18 network.
- Passes raw model logits to the **Calibrated Multimodal Event Classifier** where Bayesian prior adjustments, YOLOv8 object detections, and dense optical flow verify the physical validity of the event.
- Merges adjacent positive windows to output precise start and end timestamps.

### Layer 4: Storage & Persistence Engine
A hybrid, resilient storage architecture balancing performance, cost, and availability:
- **MongoDB:** Stores rich JSON-like documents for uploaded videos, registered cameras, and detected security incidents.
- **SQLite (SQLAlchemy):** Mirrors data in local relational tables and acts as an automatic fallback if MongoDB is disconnected.
- **Local Disk Storage:** Large CCTV video files and extracted MP4 evidence clips reside on local server disks (`storage/videos/` and `storage/evidence/clips/`), eliminating cloud bandwidth fees.
- **Cloudinary Image CDN:** Evidence screenshots and video thumbnails are uploaded to Cloudinary for instant global delivery, with automatic fallback to local disk storage if Cloudinary is offline.

### Layer 5: Semantic Retrieval & Grounded RAG Assistant
Enables plain English conversational querying of surveillance history:
- Neutralizes prompt injections and malicious scripts (`parser.py`).
- Parses natural time constraints (e.g., "between 8 PM and 10 PM" or "in the first 30 seconds") and reconciles them with video wall-clock start times.
- Vectorizes candidate event descriptions using a 2-gram TF-IDF model.
- Calculates cosine similarity and composite relevance scores.
- Synthesizes factual, verified natural language answers with zero hallucinations.

---

## 3. Data Flow Diagrams (DFD)

### 3.1 DFD Level 0 (Context Diagram)

```
                       ┌───────────────────────────────┐
                       │                               │
                       │    Surveillance Operator /    │
                       │       Security Officer        │
                       │                               │
                       └───────┬───────────────▲───────┘
                               │               │
                  1. Video Upload / Credentials│ 6. Real-Time Alerts /
                  2. Analysis Parameters       │    Evidence Snapshots /
                  3. Natural Language Query    │    Grounded Answers
                               │               │
                               ▼               │
                       ┌───────────────────────┴───────┐
                       │                               │
                       │            VisionIQ           │
                       │   Intelligent Surveillance    │
                       │            System             │
                       │                               │
                       └───────┬───────────────▲───────┘
                               │               │
       Store Video / Evidence /│               │Read Frames /
       Persist Incident Events │               │Model Weights
                               ▼               │
                       ┌───────────────────────┴───────┐
                       │                               │
                       │      Databases & Storage      │
                       │  (MongoDB / SQLite / Disks /  │
                       │         Cloudinary)           │
                       │                               │
                       └───────────────────────────────┘
```

---

### 3.2 DFD Level 1 (High-Level System Flow)

```
[Operator]
    │
    │ (Upload Video)
    ▼
[1.0 Ingestion] ────────► Save Video ────────► [Local Storage (storage/videos/)]
    │                                                   ▲
    │ Create Video Record                               │ Read Video File
    ▼                                                   │
[(MongoDB / SQLite)]                                    │
    ▲                                                   │
    │ Update Status = 'processing'                      │
    ▼                                                   │
[2.0 AI Video Pipeline] ◄───────────────────────────────┘
    │
    ├── Sliding Window Extraction (OpenCV)
    ├── Spatio-Temporal Inference (R(2+1)D-18)
    ├── Spatial Kinematics & Validation (YOLOv8 + Farneback Flow)
    └── Boundary Consolidation
    │
    │ (Generated Events & Evidence)
    ├── Save Evidence Clips ────────► [Local Storage (storage/evidence/clips/)]
    ├── Save Snapshots      ────────► [Cloudinary / Local Storage]
    └── Save Event Records  ────────► [(MongoDB / SQLite)]
                                             ▲
[3.0 Semantic Retrieval & RAG]               │ Query Event Records
    │                                        │
    ├── Natural Query Input                  │
    ├── Prompt Injection Sanitization        │
    ├── TF-IDF Vector Space Ranking ─────────┘
    └── Grounded Answer Generation
    │
    ▼ (Display Results)
[Operator Dashboard & Evidence Viewer]
```

---

## 4. Deep Learning Video Processing Pipeline (Step-by-Step)

```
Step 1: Video Ingestion
   Input: MP4/AVI surveillance video file.
   Operation: Validates format, probes FPS, resolution, total frames.
   Storage: Saved as storage/videos/{video_id}_{filename}.

Step 2: Sliding Window Temporal Slicing
   Window Size: 2.0 seconds (e.g., 60 frames at 30 fps).
   Stride Size: 1.0 second (30 frames) -> 50% temporal overlap.
   Purpose: Ensures transitional activities occurring across window borders are captured.

Step 3: Uniform Frame Sampling & Preprocessing
   Sampling: Selects exactly 16 frames per window using np.linspace(0, N-1, 16).
   Color Space: BGR to RGB conversion.
   Spatial Resize: Resized to 112 x 112 pixels using bilinear interpolation.
   Normalization: Subtracted Kinetics-400 mean [0.43216, 0.39466, 0.37645]
                  Divided by standard deviation [0.22803, 0.22145, 0.21698].
   Tensor Dimension: (Batch=1, Channels=3, Time=16, Height=112, Width=112).

Step 4: 3D Spatio-Temporal Action Inference
   Model: R(2+1)D-18 (Weights: checkpoints/v2/best_model.pth).
   Execution: PyTorch autocast mixed-precision on GPU / CPU.
   Output: Raw 7-dimensional logit vector.

Step 5: Multimodal Verification & Calibration
   Logit Calibration: Subtracts tau * log(Prior_Class_Probability).
   Kinematics: YOLOv8n detects persons (class 0) and vehicles in sampled keyframes.
   Optical Flow: Farneback algorithm computes pixel motion magnitude between consecutive frames.
   Physical Rules:
     - "Fighting": Requires >= 2 persons, minimum distance ratio < 1.85 or IoU > 0.04, and high motion.
     - "Burglary": Characterized by solitary intruders, low/medium motion, and absence of vehicles.
     - "RoadAccidents": Correlated with vehicle presence and abrupt deceleration/motion vectors.

Step 6: Boundary Consolidation & Deduplication
   Thresholding: Windows exceeding operator threshold (default 0.40) flagged.
   Clustering: Adjacent flagged windows are merged into a continuous event interval:
               [Event_Start = Window1_Start, Event_End = WindowN_End].
   Confidence: Aggregated as maximum confidence achieved during the interval.

Step 7: Forensic Evidence Artifact Generation
   Snapshot: Peak-confidence frame extracted and saved as high-res JPEG.
   Sub-Clip: OpenCV VideoWriter trims exact time interval [start_sec, end_sec]
             and writes storage/evidence/clips/{event_id}.mp4.
   CDN Sync: Snapshot uploaded to Cloudinary; public_id and secure_url returned.

Step 8: Persistent Database Commitment
   Record Structure: video_id, user_id, activity_label, confidence, timestamps,
                     evidence_snapshot, evidence_clip, cloudinary_url.
   Commit: Saved to MongoDB 'events' collection and SQLite 'events' table.
```

---

## 5. Frontend-to-Backend Communication Protocols

| Endpoint / Channel | HTTP Method / Protocol | Purpose | Payload / Response |
|---|---|---|---|
| `/api/auth/register` | `POST` | User registration | Name, Email, Password -> JWT Cookie + User Profile |
| `/api/auth/login` | `POST` | User login | Email, Password -> JWT Cookie + Bearer Token |
| `/api/auth/me` | `GET` | Session validation | Bearer Token -> User Profile JSON |
| `/api/videos/upload` | `POST` (Multipart) | Video file ingestion | `multipart/form-data` -> `video_id`, resolution, duration |
| `/api/videos/{id}/process`| `POST` | Trigger AI analysis | Query params (threshold, window) -> `status: "processing"` |
| `/api/videos` | `GET` | List user's videos | Scoped to authenticated user -> List of Video records |
| `/api/videos/{id}/download`| `GET` | Local video download | Direct streaming via `FileResponse` |
| `/api/events` | `GET` | Query detected events | Filters (activity, confidence, videoId) -> Event array |
| `/api/evidence/{filename}` | `GET` | Serve snapshot image | Ownership check -> CDN Redirect or local FileResponse |
| `/api/evidence/clips/{fn}` | `GET` | Stream evidence MP4 clip | Ownership check -> Local `FileResponse(media_type="video/mp4")` |
| `/api/chat/query` | `POST` | Natural language query | `{"query": "..."}` -> Grounded Answer + Filtered Event Cards |
| `/api/live/cameras` | `POST` / `GET` | Camera management | RTSP / Webcam device index -> Camera JSON |
| `/api/live/cameras/{id}/stream`| `GET` (Multipart) | Live video feed | HTTP Multipart `multipart/x-mixed-replace; boundary=frame` |
| `/api/live/ws/notifications`| `WebSocket` | Real-time incident push | Bidirectional WS connection -> Instant Incident JSON alerts |
