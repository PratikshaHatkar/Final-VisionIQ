# VisionIQ – Last-Minute Revision & Viva Cheat Sheet

> **Keep this sheet handy on the morning of your project presentation and viva.**  
> Review these key definitions, workflow steps, and razor-sharp answers right before you enter the examination hall.

---

## 1. The 2-Minute Elevator Pitch (Memorize This!)

> *"VisionIQ is an end-to-end intelligent video surveillance platform designed to solve the 'human attention deficit' in security monitoring, where human guards miss up to 95% of incidents after 20 minutes of fatigue.*
> 
> *Our system automatically detects and classifies 7 classes of CCTV activity—Normal plus 6 security anomalies: Fighting, Robbery, Burglary, Shoplifting, Vandalism, and Road Accidents.*
> 
> *We fine-tuned an **R(2+1)D-18 factorized 3D convolutional neural network** on the benchmark DCSASS dataset (7,514 clips), achieving **66.7% overall test accuracy** and an outstanding **0.932 F1-score on Fighting** by enforcing Parent-Video Disjoint Splitting to prevent data leakage.*
> 
> *To eliminate false alarms, our custom **Calibrated Multimodal Classifier** verifies action predictions against **Bayesian prior logit adjustments, YOLOv8 human bounding boxes, and Farneback dense optical flow**.*
> 
> *The platform features a high-performance **FastAPI backend**, an enterprise **React dark-themed dashboard**, a resilient **dual-database architecture (MongoDB + SQLite fallback)**, and an on-premise, privacy-preserving **Semantic Video Retrieval engine (RAG)** that lets operators query surveillance history in plain English with zero cloud costs and zero hallucinations."*

---

## 2. Essential Technical Definitions & Formulae

1. **R(2+1)D Convolution:**  
   Decomposes standard 3D convolution $(d \times k \times k)$ into a 2D spatial convolution $(1 \times k \times k)$ followed by a 1D temporal convolution $(d \times 1 \times 1)$, doubling non-linearity via intermediate ReLU while halving parameter count.
2. **Parent-Video Disjoint Splitting:**  
   Partitioning dataset splits such that all sub-clips from the same physical camera recording belong strictly to either Train, Val, or Test, guaranteeing zero background memorization or data leakage.
3. **Bayesian Logit Adjustment:**  
   $$\text{logit}_c^* = \text{logit}_c - \tau \ln P(c)$$
   Mathematically shifts the decision boundary to counter severe class imbalance ($\tau = 0.5$).
4. **Intersection over Union (IoU):**  
   $$\text{IoU} = \frac{\text{Area}(B_1 \cap B_2)}{\text{Area}(B_1 \cup B_2)}$$
   Measures physical collision or grappling between two detected persons ($\text{IoU} > 0.04$ confirms contact).
5. **Dense Optical Flow (Farneback):**  
   Approximates pixel displacement vectors between consecutive frames using polynomial expansion, measuring physical kinetic motion magnitude.
6. **F1-Score & Macro F1:**  
   Harmonic mean of Precision and Recall. Macro-F1 is the unweighted average of F1 across all 7 classes, ensuring minority classes are evaluated fairly.
7. **Cosine Similarity:**  
   $$\cos(\theta) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\| \|\mathbf{B}\|}$$
   Measures semantic relevance between TF-IDF vector representations of user queries and event records.

---

## 3. Technology Stack Summary Table

| Layer | Primary Technology | Purpose in VisionIQ |
|---|---|---|
| **Frontend** | React 18 + Vite | High-performance Single Page Application (SPA). |
| **Styling** | Tailwind CSS | Security Operations Center (SOC) dark theme (`#0F172A`). |
| **Backend API** | FastAPI (ASGI) | Asynchronous REST endpoints, background tasks, WebSockets. |
| **Web Server** | Uvicorn | High-throughput ASGI server powered by `uvloop`. |
| **Deep Learning** | PyTorch + Torchvision | Neural network training, mixed-precision inference (AMP). |
| **Core Model** | R(2+1)D-18 | Factorized 3D CNN for video action recognition. |
| **Object Detection** | Ultralytics YOLOv8n | Spatial detection of persons and vehicles for kinematics. |
| **Computer Vision** | OpenCV (`cv2`) | Video decoding, fast seeking, resizing, optical flow, clip trimming. |
| **Primary Database** | MongoDB | Semi-structured document storage for videos, events, cameras. |
| **Fallback Database**| SQLite (SQLAlchemy) | Embedded zero-config relational database for offline resilience. |
| **Image CDN** | Cloudinary | Global CDN caching for evidence snapshots and thumbnails. |
| **Local Storage** | Local Server Disk | Secure local storage for raw CCTV videos and evidence clips. |
| **Semantic Search** | Scikit-learn TF-IDF | Offline vector space model and cosine similarity ranking. |
| **Security** | JWT + Passlib | Multi-tenant user data privacy, password hashing, IDOR defense. |

---

## 4. Complete End-to-End Workflow in 12 Steps

```text
1. User logs in -> JWT issued -> HttpOnly cookie + Bearer header attached.
2. User uploads CCTV video -> Streamed in 1MB chunks to storage/videos/.
3. Video record created in MongoDB/SQLite with user_id ownership.
4. User triggers analysis -> FastAPI launches background worker task.
5. Video decomposed into 2.0-second sliding windows with 1.0-second stride.
6. 16 frames uniformly sampled per window via OpenCV fast seeking (np.linspace).
7. Normalized tensor (1, 3, 16, 112, 112) passed through R(2+1)D-18 model.
8. Raw logits adjusted via Bayesian priors; YOLOv8 & optical flow verify kinematics.
9. Adjacent flagged windows merged into single consolidated events.
10. Peak-confidence JPEG snapshot and trimmed MP4 evidence clip generated.
11. Event committed to MongoDB/SQLite with Cloudinary/local URLs.
12. Dashboard displays alert; operator queries history via natural language AI chat.
```

---

## 5. Top 20 High-Probability Viva Questions (Razor-Sharp Answers)

1. **What is VisionIQ?**  
   An AI-powered video surveillance system that automatically detects and classifies 7 anomalous activities in CCTV video with semantic natural language search.
2. **What problem does it solve?**  
   It solves the human attention deficit where security guards miss up to 95% of suspicious activities after 20 minutes of fatigue.
3. **What model is used for action recognition?**  
   R(2+1)D-18, a 3D factorized convolutional neural network pretrained on Kinetics-400 and fine-tuned on the DCSASS surveillance dataset.
4. **Why R(2+1)D instead of standard 3D CNNs?**  
   Factorizing 3D convolutions into $(1 \times k \times k)$ spatial and $(d \times 1 \times 1)$ temporal steps halves the parameter count and doubles non-linear activations.
5. **What dataset did you use?**  
   The DCSASS benchmark containing 7,514 verified CCTV surveillance video clips across 7 classes.
6. **What is Data Leakage in CCTV surveillance?**  
   When sub-clips from the same physical camera recording appear in both training and test sets, causing the model to memorize the static background.
7. **How did you prevent Data Leakage?**  
   By enforcing **Parent-Video Disjoint Splitting**, ensuring the test set evaluates completely unseen camera recordings.
8. **What was your Phase 1 v2 test accuracy?**  
   **66.70% overall accuracy**, with Fighting reaching **0.932 F1** (98.4% recall), up from 38.14% in v1.
9. **What is the Calibrated Multimodal Event Classifier?**  
   Our custom post-processing module that combines Bayesian logit adjustment, YOLOv8 human detection, and Farneback optical flow to prevent false alarms.
10. **Why use Bayesian Logit Adjustment?**  
    To counteract training class imbalance by subtracting $\tau \ln P(c)$ from logits, preventing common classes like Robbery from dominating rare classes like Fighting.
11. **How do you verify a Fighting event physically?**  
    YOLOv8 must detect $\ge 2$ persons in close proximity ($\text{DistRatio} < 1.85$ or $\text{IoU} > 0.04$) with high optical flow motion energy ($\text{Motion} > 0.75$).
12. **What is the sliding window configuration?**  
    A 2.0-second temporal window with a 1.0-second stride (50% overlap) to prevent missing activities that occur across window boundaries.
13. **Why did you use MongoDB and SQLite together?**  
    MongoDB is the primary document store for semi-structured metadata; SQLite acts as an automatic fallback if MongoDB goes offline, ensuring high availability.
14. **Why are CCTV videos stored locally instead of Cloudinary or R2?**  
    To avoid expensive cloud bandwidth fees, prevent vendor lock-in, and maintain strict data sovereignty for sensitive surveillance video.
15. **What is Cloudinary used for?**  
    Exclusively for lightweight image assets: high-resolution evidence screenshots and video thumbnails delivered via global CDN.
16. **How does the Semantic Video Retrieval engine work?**  
    It parses natural language queries, sanitizes prompt injections, vectorizes event descriptions using TF-IDF (1-2 n-grams), ranks via cosine similarity, and synthesizes a grounded answer.
17. **Why didn't you use an external LLM like GPT-4?**  
    To guarantee 100% data privacy (no surveillance data leaves the premises), eliminate cloud API costs, and prevent hallucinated crime reports.
18. **How do you prevent IDOR attacks?**  
    Every API endpoint extracts the user ID strictly from the verified cryptographic JWT claims, never from user-supplied URL or JSON parameters.
19. **How does live streaming work in your system?**  
    Background worker threads decode RTSP or webcam feeds into a thread-safe rolling queue and stream MJPEG video to the browser, with WebSockets pushing instant alerts.
20. **Is ByteTrack implemented in your code?**  
    YOLOv8 frame detection and optical flow kinematics are fully implemented; standalone ByteTrack multi-camera suspect tracking is cataloged as a planned Future Enhancement.

---

## 6. Presentation Do's and Don'ts

### DO:
- **Be Confident & Honest:** If asked whether you trained from scratch, proudly state: *"We used transfer learning with an R(2+1)D-18 backbone pretrained on Kinetics-400 and fine-tuned it on 7,514 DCSASS clips."*
- **Highlight Parent Disjoint Splitting:** Examiners love rigorous methodology. Explain that your 66.7% accuracy represents genuine generalization to unseen cameras, not memorized backgrounds.
- **Showcase Multimodal Validation:** Emphasize that your system combines deep learning action logits with physical kinematics (YOLOv8 bounding box overlap and optical flow).
- **Emphasize Offline Data Privacy:** Point out that your semantic retrieval operates on-premise without sending private CCTV feeds to third-party cloud LLM APIs.

### DON'T:
- **Don't claim you trained everything from scratch:** Pretraining on Kinetics-400 is industry standard and academically expected.
- **Don't claim ByteTrack is active:** State that frame kinematics and event clustering are implemented, while ByteTrack cross-camera ID re-identification is planned future scope.
- **Don't panic if MongoDB is offline:** The system automatically falls back to SQLite (`visioniq.db`). Highlight this as a deliberate high-availability engineering feature!
- **Don't rush your speech:** Speak clearly, pause after key points, and maintain eye contact with the examiners.
