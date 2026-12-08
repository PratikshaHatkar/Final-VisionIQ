# VisionIQ – Live Project Demonstration Guide

This guide provides a step-by-step walkthrough for demonstrating **VisionIQ** during your final-year project defense, committee presentation, or external viva.

---

## 1. Pre-Demo Setup & Environment Checklist

Execute these checks **15 to 30 minutes before** your presentation begins:

### 1.1 Terminal 1: Backend Startup
Open your Anaconda Prompt or PowerShell and run:
```powershell
cd "c:\Users\Rohit Hatkar\Prime Classes\VisionIQ"

# Start the FastAPI Backend using Anaconda Python
& "C:\Users\Rohit Hatkar\anaconda3\python.exe" -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000 --reload
```
* **Expected Log Output:**
  ```text
  [Lifespan] Initializing storage repository...
  [Lifespan] Preloading R(2+1)D-18 action recognition model...
  INFO: Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
  ```

### 1.2 Terminal 2: Frontend Startup
Open a second PowerShell window and run:
```powershell
cd "c:\Users\Rohit Hatkar\Prime Classes\VisionIQ\frontend"

# Launch the Vite development server
npm run dev
```
* **Expected Log Output:**
  ```text
  VITE v8.3.4 ready in 250 ms
  ➜ Local: http://localhost:5173/
  ```

### 1.3 Quick Browser Sanity Check
1. Open Google Chrome or Microsoft Edge.
2. Visit `http://127.0.0.1:8000/health` in one tab.  
   *Verify it returns:* `{"status":"healthy","database":"operational", ...}`
3. Visit `http://localhost:5173/` in another tab.  
   *Verify the dark-themed VisionIQ Landing Page loads cleanly.*

---

## 2. Step-by-Step Live Demonstration Flow

Follow this exact 10-step sequence during your presentation:

### Step 1: The Landing Page (30 seconds)
* **Action:** Start on `http://localhost:5173/`. Scroll smoothly through the Landing Page.
* **What to Show:**
  - Modern Security Operations Center (SOC) dark theme with glowing cyan and blue accents.
  - Hero heading: *"Intelligent Surveillance. Smarter Security."*
  - Key sections: Feature cards (Sliding Window, Multimodal Kinematics, Semantic Retrieval), How It Works workflow, and System Architecture overview.
* **What to Say:**
  > *"We begin on the VisionIQ public landing page, designed to match modern enterprise security platforms. It outlines the core value proposition: converting passive CCTV recording into proactive, automated threat intelligence."*

---

### Step 2: Multi-Tenant Authentication & Session Restoration (45 seconds)
* **Action:** Click **"Sign In"** or **"Get Started"**.
  - Log in with your test account: `cloud.tester@visioniq.io` (or create a new user to show live registration).
  - Show that after login, you are redirected to `/overview`.
  - Press `F5` (Refresh) to demonstrate that the session persists without logging you out.
* **What to Say:**
  > *"VisionIQ implements strict multi-tenant data privacy. When an operator registers or logs in, a cryptographically signed JWT token is issued and stored in a secure cookie. Every video uploaded, alert detected, and AI query asked belongs strictly to this user ID, completely preventing IDOR data breaches."*

---

### Step 3: Executive Overview Dashboard (45 seconds)
* **Action:** Point out the key elements on `/overview`:
  - Top Metrics Cards: Total Videos Ingested, Total Anomalous Events Flagged, Active Live Cameras, System Operational Status.
  - Activity Breakdown Chart (showing distribution across Fighting, Robbery, Burglary, etc.).
  - Recent Alerts ticker with quick-action links.
* **What to Say:**
  > *"Once logged in, the security officer lands on the Executive Dashboard. It gives an immediate high-level summary of all monitored assets, recent crime alerts, and threat distribution across their facility."*

---

### Step 4: CCTV Video Upload & Analysis Configuration (1 minute)
* **Action:** Navigate to **"Video Analysis"** (`/analysis`).
  - Drag and drop or browse to select a test video (e.g., `sample_cctv.mp4` or any short clip from the project folder).
  - Highlight the parameter controls:
    - **Confidence Threshold Slider:** Set to `0.40` or `0.45`.
    - **Window Duration:** `2.0 seconds` (with 1.0s stride).
  - Click **"Upload & Ingest Video"**.
* **What to Show:**
  - Upload progress bar smoothly reaching 100%.
  - The video appears in the "Ingested Surveillance Videos" table with status `uploaded`.
* **What to Say:**
  > *"On the Video Analysis page, the operator can upload raw CCTV footage in MP4 or AVI format. In the background, the server validates the file and extracts metadata like FPS, resolution, and duration using OpenCV, storing the raw video securely on local disk."*

---

### Step 5: Background Deep Learning Inference (1 minute)
* **Action:** Click the **"Analyze Video"** button next to the uploaded video.
* **What to Show:**
  - The status pill dynamically updates from `uploaded` to `processing` (with a spinning indicator).
  - Explain that FastAPI processes this asynchronously via `BackgroundTasks` so the UI remains completely responsive.
  - After a few seconds, click **"Refresh Table"** (or observe automatic status change to `completed`).
  - Notice the **Events Detected** count updates from 0 to 1+.
* **What to Say:**
  > *"When analysis starts, our deep learning pipeline slices the video into 2-second sliding windows, extracts 16 frames per window, and runs inference through our fine-tuned R(2+1)D-18 model. The Calibrated Multimodal Classifier validates the action logits against YOLOv8 human bounding boxes and optical flow before committing detected events."*

---

### Step 6: Events Table & Forensic Evidence Modal (1.5 minutes)
* **Action:** Click **"View Events"** (or navigate to `/events` via the sidebar).
* **What to Show:**
  - The table displays the detected incident: Activity Label (e.g., `Fighting`), Confidence Score badge (e.g., `85%`), Start and End Timestamps, and Thumbnail.
  - Filter the table using the top dropdown (filter by "Fighting" or set minimum confidence).
  - Click the **"Inspect Evidence"** button on an event row.
* **What to Show in Modal:**
  - High-resolution JPEG snapshot of the peak-confidence moment.
  - Built-in video player playing the exact 5-to-10 second trimmed MP4 evidence sub-clip extracted by OpenCV.
* **What to Say:**
  > *"On the Events page, the operator doesn't need to guess where the crime occurred. VisionIQ automatically isolates the incident, generates a high-resolution forensic snapshot, and trims the exact sub-clip so security teams can immediately review the evidence or hand it over to law enforcement."*

---

### Step 7: Direct Local Video Download (30 seconds)
* **Action:** In either the Video table or Events modal, click the **Download Video** icon.
* **What to Show:**
  - The browser immediately begins downloading the MP4 video directly from the local FastAPI backend.
* **What to Say:**
  > *"Because we maintain full data sovereignty, videos are streamed directly from local storage via FastAPI FileResponse after verifying user ownership, ensuring zero cloud bandwidth fees and complete security."*

---

### Step 8: Multi-Camera Live Surveillance Grid (1 minute)
* **Action:** Navigate to **"Live Surveillance"** (`/live`).
* **What to Show:**
  - Multi-camera grid layout.
  - Click **"Register Camera"** to show the modal (`AddCameraModal.jsx`): supports RTSP stream URLs, local webcam device index `0`, or simulated test feeds.
  - Observe the live MJPEG stream updating smoothly in the browser.
  - Point to the active WebSocket connection that pushes live incident notifications to the top header bell icon.
* **What to Say:**
  > *"For live surveillance, VisionIQ ingests live RTSP or webcam feeds through background worker threads, streams low-latency MJPEG video to the browser, and broadcasts real-time alerts over WebSockets when anomalies are detected in real time."*

---

### Step 9: Semantic Video Retrieval & AI Chatbot (1.5 minutes)
* **Action:** Navigate to **"AI Assistant"** (`/chat`).
* **What to Do:**
  - Click one of the quick sample chips: *"Show me fighting events with confidence above 80%"*.
  - Or type a custom query: *"Were there any incidents after 8 PM?"*
  - Press Enter.
* **What to Show:**
  - The query is sanitized (prompt injection protection).
  - The grounded answer is displayed in under 50ms: *"Found 1 matching event record(s) in surveillance storage... The most prominent detection is a Fighting event..."*
  - The matched event cards appear below the message with direct links to view snapshots and timestamps.
* **What to Say:**
  > *"Finally, we demonstrate our Semantic Video Retrieval engine. Instead of writing complex database queries, the operator asks questions in natural English. Our system uses an on-premise TF-IDF vector space model and cosine similarity to find relevant incidents and synthesizes zero-hallucination answers grounded strictly in verified database records, with zero third-party cloud API costs."*

---

### Step 10: Infrastructure & System Health Monitor (30 seconds)
* **Action:** Navigate to **"System Status"** (`/status`).
* **What to Show:**
  - Model Name: `r2plus1d_18`
  - Compute Device: `cuda:0` (or `cpu`)
  - Database Engine: `mongodb` (or `sqlite` with operational status)
  - Local Storage Partitions: `storage/videos/` and `storage/evidence/`
* **What to Say:**
  > *"This System Status page proves the architectural resilience of our deployment. It monitors the active deep learning model, GPU memory allocation, dual-database connectivity, and local disk partitions in real time."*

---

## 3. Common Demo Glitches & Instant Emergency Fixes

| Issue / Error | Likely Cause | Instant Fix during Presentation |
|---|---|---|
| **Port 8000 already in use** | A previous Python or Uvicorn process is still running. | Run in PowerShell: `Stop-Process -Name python -Force` and restart Uvicorn. |
| **Frontend displays "Network Error"** | Backend Uvicorn server is not running or crashed. | Check Terminal 1. If stopped, restart Uvicorn on port 8000. |
| **MongoDB connection timeout** | MongoDB service is stopped or offline. | No problem! VisionIQ automatically falls back to SQLite (`visioniq.db`). Point this out to examiners as a high-availability resilience feature! |
| **Video analysis takes too long** | Running on CPU instead of an NVIDIA GPU. | Use a short 5-to-10 second test video clip (`sample_cctv.mp4`) so inference completes in just a few seconds. |
| **Camera stream shows broken image** | Webcam device is busy in another app (Zoom, Teams). | Close any other app using the webcam, or select "synthetic" stream type in the camera registration modal. |
