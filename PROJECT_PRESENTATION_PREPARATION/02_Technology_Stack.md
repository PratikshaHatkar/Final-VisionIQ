# VisionIQ – Comprehensive Technology Stack

This document details every technology, framework, library, and tool used in **VisionIQ**. For each entry, we explain:
1. **What is it?**
2. **Why did we use it?**
3. **Where is it used in the project?**
4. **How does it work?**

---

## 1. Frontend Technologies

### 1.1 React 18
* **What is it?**  
  A declarative, component-based JavaScript library developed by Meta for building dynamic, single-page user interfaces.
* **Why did we use it?**  
  Surveillance dashboards require real-time updates (video ingestion progress, incoming live alerts, video players, and dynamic metric cards) without full page reloads. React's Virtual DOM provides fast UI rendering.
* **Where is it used?**  
  Entire frontend under `frontend/src/`—including `LandingPage.jsx`, `OverviewPage.jsx`, `VideoAnalysisPage.jsx`, `EventsPage.jsx`, `LiveSurveillancePage.jsx`, `ChatPage.jsx`, and `SystemStatusPage.jsx`.
* **How does it work?**  
  React uses reusable functional components with hooks (`useState`, `useEffect`, `useRef`). State updates trigger reconciliation, where React compares the virtual DOM with the real DOM and applies only the necessary changes.

### 1.2 Vite
* **What is it?**  
  A modern, ultra-fast frontend build tool and development server created by Evan You (creator of Vue).
* **Why did we use it?**  
  Traditional Webpack setups have slow cold starts and rebuild times. Vite leverages native browser ES modules (ESM) and esbuild to deliver near-instantaneous Hot Module Replacement (HMR) and optimized production bundles.
* **Where is it used?**  
  Configured in `frontend/vite.config.js` and `frontend/package.json`. Compiles the React codebase to static HTML/CSS/JS in `frontend/dist/`.
* **How does it work?**  
  During development, Vite serves source code over native ESM without pre-bundling. In production, it uses Rollup to produce minified and tree-shaken static assets.

### 1.3 Tailwind CSS
* **What is it?**  
  A utility-first CSS framework providing atomic styling classes directly inside JSX.
* **Why did we use it?**  
  Eliminates the need for writing separate custom CSS files, reduces bundle size, and allows rapid creation of a cohesive, high-tech security operations center (SOC) dark theme (`#0F172A`, `#1E293B`, `#3B82F6`, `#06B6D4`).
* **Where is it used?**  
  Configured in `frontend/tailwind.config.js` and used across every component in `frontend/src/`.
* **How does it work?**  
  Tailwind scans HTML and JSX files for class names, removes unused CSS during production builds (PurgeCSS/tree-shaking), and compiles a minimal stylesheet (`index.css`).

### 1.4 React Router v6
* **What is it?**  
  The standard client-side routing library for React applications.
* **Why did we use it?**  
  Allows multi-page navigation (Landing, Login, Dashboard, Events, Live, Chat) within a Single Page Application (SPA) without reloading the page from the server.
* **Where is it used?**  
  In `frontend/src/App.jsx` and `frontend/src/components/ProtectedRoute.jsx`.
* **How does it work?**  
  Listens to browser URL history events and dynamically mounts the matching route component while preventing unauthorized access to protected dashboard routes.

### 1.5 Lucide React
* **What is it?**  
  An open-source, lightweight icon library for React.
* **Why did we use it?**  
  Provides clean, customizable SVG icons (Shield, Video, Bell, AlertTriangle, Cpu, Database, Eye, Terminal) that match modern enterprise dashboard aesthetics.
* **Where is it used?**  
  Throughout the sidebar navigation, metric cards, status badges, and action buttons.
* **How does it work?**  
  Imports individual vector SVG components that render cleanly and scale without loss of quality.

### 1.6 Axios
* **What is it?**  
  A promise-based HTTP client for the browser and Node.js.
* **Why did we use it?**  
  Simplifies asynchronous API requests with automatic JSON parsing, request/response interceptors, and default header management (e.g., passing Bearer JWT tokens).
* **Where is it used?**  
  In `frontend/src/api/client.js` as the central networking bridge to the FastAPI backend.
* **How does it work?**  
  Wraps the browser's native `fetch` / `XMLHttpRequest` APIs, adds standard headers, automatically serializes payload bodies, and catches 401 Unauthorized responses to trigger clean session resets.

---

## 2. Backend Technologies

### 2.1 Python 3.10+
* **What is it?**  
  The primary programming language of VisionIQ.
* **Why did we use it?**  
  Python is the gold standard for artificial intelligence, computer vision, and scientific computing, supported by libraries like PyTorch, OpenCV, NumPy, and Scikit-learn.
* **Where is it used?**  
  Across the entire backend (`src/`).
* **How does it work?**  
  Executes high-performance C/C++ backend extensions (such as PyTorch C++ ATen library, OpenCV C++ binaries, and NumPy BLAS/LAPACK routines) through Python bindings.

### 2.2 FastAPI
* **What is it?**  
  A modern, high-performance web framework for building APIs with Python based on standard Python type hints.
* **Why did we use it?**  
  VisionIQ requires high-throughput, low-latency API performance. FastAPI runs asynchronously on ASGI servers, provides automatic Swagger/OpenAPI documentation (`/docs`), validates request/response data automatically with Pydantic, and handles background tasks natively.
* **Where is it used?**  
  In `src/api/main.py` and `src/api/live/router.py`.
* **How does it work?**  
  Uses Python's `asyncio` event loop. When a client makes a request, FastAPI validates the data against Pydantic models, executes asynchronous endpoints concurrently without blocking worker threads, and streams responses.

### 2.3 Uvicorn
* **What is it?**  
  A lightning-fast ASGI (Asynchronous Server Gateway Interface) web server implementation for Python, powered by `uvloop` and `httptools`.
* **Why did we use it?**  
  FastAPI requires an ASGI server to handle concurrent asynchronous web requests, multipart file uploads, and WebSockets.
* **Where is it used?**  
  Used to run the application (`uvicorn src.api.main:app --port 8000`).
* **How does it work?**  
  Maintains an asynchronous event loop that accepts incoming HTTP/WebSocket TCP connections and passes them to the FastAPI application pipeline.

### 2.4 Pydantic v2
* **What is it?**  
  Data validation and settings management library using Python type annotations.
* **Why did we use it?**  
  Ensures strict schema validation, type safety, serialization, and automatic error generation for all incoming API payloads and outgoing database responses.
* **Where is it used?**  
  In `src/api/schemas.py` and `src/api/live/schemas.py`.
* **How does it work?**  
  Written in Rust in v2, Pydantic parses incoming JSON dictionaries, validates data types against defined schemas, and raises clear HTTP 422 errors if any field is invalid.

---

## 3. Computer Vision & Image Processing

### 3.1 OpenCV (`cv2`)
* **What is it?**  
  Open Source Computer Vision Library—the premier industry library for real-time computer vision and image processing.
* **Why did we use it?**  
  VisionIQ relies on OpenCV for video file decoding, frame-level seeking, resizing, color space conversion, sliding window slicing, motion analysis, and evidence clip extraction.
* **Where is it used?**  
  - Video decoding and fast seeking in `src/dataset_v2.py` (`cv2.VideoCapture`, `cv2.CAP_PROP_POS_FRAMES`).
  - Video probing in `src/api/service.py` (`probe_video_file`).
  - Farneback optical flow motion estimation in `src/api/classifier.py` (`cv2.calcOpticalFlowFarneback`, `cv2.cartToPolar`).
  - Evidence clip generation via `cv2.VideoWriter`.
* **How does it work?**  
  Directly accesses hardware-accelerated video decoders (FFmpeg backend) to read video containers, extract raw pixel arrays as NumPy matrices, and perform mathematical operations on image arrays.

---

## 4. AI, Deep Learning & Object Detection

### 4.1 PyTorch & Torchvision
* **What is it?**  
  An open-source deep learning framework developed by Meta AI that provides tensor computation with strong GPU acceleration and automatic differentiation (`autograd`). Torchvision provides popular model architectures and image/video transformations.
* **Why did we use it?**  
  PyTorch is the foundational engine for training, fine-tuning, and deploying our 3D action recognition neural network.
* **Where is it used?**  
  - Neural network definition in `src/model.py`.
  - Model training and validation loops in `src/train_v2.py`.
  - Batch generation and tensor normalization in `src/dataset_v2.py`.
  - Inference execution in `src/inference.py` and `src/api/service.py`.
* **How does it work?**  
  Constructs a computational graph of tensor operations. During training, it computes gradients via backpropagation (`loss.backward()`) and updates model weights via optimizers (`AdamW`). During inference, it runs forward passes in `torch.no_grad()` mode using mixed precision (`torch.amp.autocast`) for speed.

### 4.2 R(2+1)D-18 Spatio-Temporal Model
* **What is it?**  
  A 3D factorized convolutional neural network architecture specifically designed for video action recognition.
* **Why did we use it?**  
  Standard 3D convolutions ($d \times k \times k$) have an enormous number of parameters and are prone to overfitting. R(2+1)D decomposes 3D convolution into a 2D spatial convolution ($1 \times k \times k$) followed by a 1D temporal convolution ($d \times 1 \times 1$). This halves parameter count, introduces an extra non-linear activation (ReLU) between spatial and temporal steps, and significantly enhances temporal motion modeling.
* **Where is it used?**  
  Defined in `src/model.py` and loaded from fine-tuned weights (`checkpoints/v2/best_model.pth`).
* **How does it work?**  
  Takes an input tensor of shape `(Batch, Channels=3, Time=16, Height=112, Width=112)`. Spatial convolutions process individual frame features (objects, shapes, humans), while temporal convolutions track changes across the 16 frames (motion, speed, interaction direction). The output is projected through a fine-tuned fully connected head to 7 action classes.

### 4.3 Ultralytics YOLOv8 (You Only Look Once v8)
* **What is it?**  
  A state-of-the-art, single-shot real-time object detection model developed by Ultralytics.
* **Why did we use it?**  
  Pure video classification models lack spatial object awareness. VisionIQ uses `yolov8n` (nano) to detect persons (class 0) and vehicles (classes 1, 2, 3, 5, 7) in surveillance keyframes to extract spatial kinematics (bounding box overlaps, person counts, and proximity).
* **Where is it used?**  
  In `src/api/classifier.py` (`CalibratedEventClassifier._get_yolo`) and `src/api/live/inference_service.py`.
* **How does it work?**  
  Passes a single video frame through a CSPDarknet backbone and PANet neck, predicting bounding boxes and class probabilities directly in a single forward pass without regional proposal networks.

### 4.4 Object Tracking & ByteTrack (Status & Future Scope)
* **What is it?**  
  ByteTrack is an advanced multi-object tracking (MOT) algorithm that associates detections across video frames by matching not only high-confidence bounding boxes but also low-confidence detections using Kalman filter motion predictions.
* **Current Implementation in VisionIQ:**  
  Currently, VisionIQ performs **temporal event consolidation** across sliding windows (clustering continuous alarm windows) and calculates frame-by-frame person IoU overlaps. Standalone ByteTrack multi-camera ID re-identification is designed as a **Future Scope Enhancement** for cross-camera trajectory tracking.

---

## 5. Database & Storage Architecture

### 5.1 MongoDB (Primary Document Database)
* **What is it?**  
  A leading NoSQL document database that stores data in flexible, JSON-like BSON documents.
* **Why did we use it?**  
  Surveillance metadata (video durations, varying frame dimensions, dynamic event timestamps, and Cloudinary URLs) is semi-structured. MongoDB provides flexible schema design, fast indexing, and native scaling.
* **Where is it used?**  
  In `src/api/mongo.py` and `src/api/storage.py` under the `videos` and `events` collections.
* **How does it work?**  
  The PyMongo driver connects to MongoDB, creates unique indexes on `video_id` and `event_id`, and executes fast filtered queries scoped to the user's `user_id`.

### 5.2 SQLite & SQLAlchemy ORM (High-Availability Fallback)
* **What is it?**  
  SQLite is a lightweight, zero-configuration relational database engine embedded directly into the application. SQLAlchemy is Python's leading Object Relational Mapper (ORM).
* **Why did we use it?**  
  To ensure enterprise-grade resilience. If a MongoDB server is unreachable or offline, VisionIQ automatically falls back to local SQLite tables (`videos`, `events`, `users`), guaranteeing that surveillance recording and querying never stop.
* **Where is it used?**  
  In `src/api/database.py`, `src/api/models.py`, and `src/api/storage.py`.
* **How does it work?**  
  SQLAlchemy defines relational models mapped to `visioniq.db`. When records are written, VisionIQ mirrors data to SQLite, and automatically queries SQLite if MongoDB returns a connection failure.

### 5.3 Local Disk Storage
* **What is it?**  
  Secure local filesystem partitions on the surveillance host server.
* **Why did we use it?**  
  CCTV video files are large (often hundreds of megabytes or gigabytes). Storing them in cloud object storage incurs significant bandwidth costs and subscription fees. Local storage ensures zero ongoing storage costs, high I/O throughput for model inference, and complete data sovereignty.
* **Where is it used?**  
  - Raw uploaded CCTV videos: `storage/videos/`
  - Extracted evidence video clips: `storage/evidence/clips/`
  - Temporary processing frames: `storage/temp/`
* **How does it work?**  
  FastAPI streams chunks directly to disk via standard OS file descriptors (`open(path, 'wb')`), avoiding RAM exhaustion.

### 5.4 Cloudinary (Cloud Image CDN)
* **What is it?**  
  A cloud-based media management platform providing image hosting, optimization, and content delivery network (CDN) acceleration.
* **Why did we use it?**  
  Evidence snapshots and thumbnails are small, frequently accessed image files. Cloudinary provides global CDN caching and fast thumbnail delivery while keeping heavy video files safely on local disk.
* **Where is it used?**  
  In `src/api/storage_services/cloudinary_storage.py` for evidence screenshots and video thumbnails.
* **How does it work?**  
  The Cloudinary Python SDK encodes image frames in memory, uploads them via secure HTTPS to `visioniq/users/{user_id}/...`, and returns an optimized HTTPS CDN URL stored in MongoDB/SQLite. If Cloudinary is offline or unconfigured, the system automatically falls back to local disk storage (`storage/evidence/`).

---

## 6. Semantic Search, Vector Space & NLP

### 6.1 TF-IDF & Cosine Similarity (Semantic Ranking Engine)
* **What is it?**  
  Term Frequency-Inverse Document Frequency (TF-IDF) is a statistical vector space model that evaluates how important a word or n-gram is to a document within a corpus. Cosine similarity calculates the cosine of the angle between two multi-dimensional vectors to measure similarity.
* **Why did we use it?**  
  Provides an on-premise, zero-cost, and instant semantic retrieval engine. It operates completely offline, avoiding third-party API dependencies and preventing the leakage of private surveillance data.
* **Where is it used?**  
  In `src/api/nlp/semantic.py` (`SemanticRanker.rank_events`).
* **How does it work?**  
  Detected event records are transformed into rich textual descriptions. The `TfidfVectorizer` (with unigram and bigram tokenization) converts the corpus and user query into normalized vector representations. Cosine similarity scores each event against the query, which is combined with detection confidence:
  $$\text{Relevance} = 0.5 \times \text{SemanticSimilarity} + 0.5 \times \text{ModelConfidence}$$

### 6.2 Grounded Answer Synthesizer (Zero-Hallucination RAG)
* **What is it?**  
  A deterministic Natural Language Generation (NLG) engine that synthesizes clear explanations grounded exclusively in retrieved database events.
* **Why did we use it?**  
  Generative Large Language Models (LLMs) frequently hallucinate facts. In forensic surveillance, hallucinations can lead to false accusations or severe security breaches. Our synthesizer enforces zero-hallucination rules.
* **Where is it used?**  
  In `src/api/nlp/synthesizer.py`.
* **How does it work?**  
  Aggregates the retrieved event records, calculates incident frequencies, formats prominent event timestamps and confidence scores, and appends legal/probabilistic notices.

### 6.3 FAISS & Dense Vector Databases (Status & Future Scope)
* **What is it?**  
  Facebook AI Similarity Search (FAISS) is a library for efficient similarity search and clustering of dense neural embedding vectors.
* **Current Implementation vs Future Scope:**  
  Currently, VisionIQ uses Scikit-learn's TF-IDF vector space model, which requires zero GPU memory and executes in milliseconds. Integrating FAISS with multi-modal neural embeddings (such as OpenAI CLIP or Sentence-Transformers) is documented as an architectural **Future Enhancement**.

---

## 7. Security & Authentication

### 7.1 JSON Web Tokens (JWT) & Password Hashing
* **What is it?**  
  JWT is an open, industry-standard (RFC 7519) method for securely representing claims between two parties. Passlib provides secure password hashing algorithms (`pbkdf2_sha256` / `bcrypt`).
* **Why did we use it?**  
  To provide stateless, scalable authentication without maintaining server-side session stores.
* **Where is it used?**  
  In `src/api/auth.py`.
* **How does it work?**  
  During registration or login, the user's password is verified against a salted hash. The backend issues a signed JWT containing the user's `id` and `email` encoded with HMAC-SHA256 (`HS256`). The token is delivered via an `HttpOnly` cookie and standard Authorization Bearer header.
