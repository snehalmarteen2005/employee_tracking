# Team Work Assignments — Exact Files & Tasks

> Each member works ONLY in their listed files/folders. Do NOT modify files outside your module.
> Branch naming: `feat/<your-branch-name>`

---

## Member 1 — Project Lead & Frontend Architecture

**Branch:** `feat/frontend-ui`

### Files You Own

```
src/app/layout.tsx                          ← Update with AppShell (Sidebar + Navbar)
src/app/page.tsx                            ← Landing page → redirect to /dashboard
src/app/globals.css                         ← Global styles + Tailwind theme
src/app/(auth)/login/page.tsx               ← CREATE: Login page
src/app/(auth)/register/page.tsx            ← CREATE: Register page
src/app/dashboard/page.tsx                  ← CREATE: Main dashboard
src/app/employees/page.tsx                  ← CREATE: Employee list
src/app/employees/[id]/page.tsx             ← CREATE: Employee detail + timeline
src/app/upload/page.tsx                     ← CREATE: Video upload page
src/app/attendance/page.tsx                 ← CREATE: Attendance logs
src/app/reports/page.tsx                    ← CREATE: Reports & analytics
src/app/settings/page.tsx                   ← CREATE: Settings page

src/components/layout/Navbar.tsx            ← CREATE: Top navigation bar
src/components/layout/Sidebar.tsx           ← CREATE: Side navigation menu
src/components/layout/AppShell.tsx          ← CREATE: Sidebar + Navbar wrapper

src/components/dashboard/StatCard.tsx       ← CREATE: Stat card (total, present, absent)
src/components/dashboard/AttendanceChart.tsx ← CREATE: Weekly attendance bar/line chart
src/components/dashboard/RecentActivity.tsx ← CREATE: Recent entry/exit activity feed
src/components/dashboard/LiveStatusGrid.tsx ← CREATE: Grid of employee current status

src/components/employees/EmployeeTable.tsx  ← CREATE: Sortable/searchable employee table
src/components/employees/EmployeeCard.tsx   ← CREATE: Employee info card
src/components/employees/EmployeeTimeline.tsx ← CREATE: Visual timeline of movements

src/components/upload/VideoDropzone.tsx     ← CREATE: Drag-drop video upload area
src/components/upload/ProcessingStatus.tsx  ← CREATE: Pipeline progress indicator

src/components/attendance/AttendanceTable.tsx ← CREATE: Attendance data table
src/components/attendance/AttendanceFilter.tsx ← CREATE: Date/department filter bar

src/components/reports/ReportChart.tsx      ← CREATE: Report visualization charts
src/components/reports/ReportExport.tsx     ← CREATE: Export to CSV/PDF buttons

src/hooks/useAuth.ts                        ← CREATE: Auth state hook
src/hooks/useEmployees.ts                   ← CREATE: Employee data fetching hook
src/hooks/useAttendance.ts                  ← CREATE: Attendance data fetching hook
src/hooks/useUpload.ts                      ← CREATE: Video upload + progress hook
```

### Already Created For You (DO NOT recreate)

```
src/types/employee.ts                       ← TypeScript types (ready to use)
src/types/attendance.ts                     ← TypeScript types (ready to use)
src/types/video.ts                          ← TypeScript types (ready to use)
src/types/report.ts                         ← TypeScript types (ready to use)
src/types/api.ts                            ← TypeScript types (ready to use)
src/lib/api-client.ts                       ← API client (ready to use)
src/app/mock/dashboard-stats.json           ← Mock data (use until backend is ready)
src/app/mock/employees.json                 ← Mock data
src/app/mock/attendance.json                ← Mock data
src/app/mock/reports.json                   ← Mock data
```

### Week-by-Week Tasks

**Week 1:**
- Install ShadCN UI (`npx shadcn@latest init`)
- Create all route `page.tsx` files (empty shells with page title)
- Build `Navbar.tsx`, `Sidebar.tsx`, `AppShell.tsx`
- Set up Tailwind theme colors in `globals.css`

**Week 2:**
- Build `dashboard/page.tsx` with `StatCard`, `AttendanceChart`, `RecentActivity`
- Build `employees/page.tsx` with `EmployeeTable`
- All pages use mock JSON data from `src/app/mock/`

**Week 3:**
- Build `upload/page.tsx` with `VideoDropzone` + `ProcessingStatus`
- Build `employees/[id]/page.tsx` with `EmployeeTimeline`
- Build `attendance/page.tsx` with `AttendanceTable` + `AttendanceFilter`

**Week 4:**
- Replace mock data with real API calls using `src/lib/api-client.ts`
- Implement `useAuth`, `useEmployees`, `useAttendance`, `useUpload` hooks
- Connect to Member 2's backend

**Week 5:**
- Build `reports/page.tsx` with `ReportChart` + `ReportExport`
- Add loading states, error handling, responsive design
- Polish all pages

**Week 6:**
- Final testing, bug fixes, demo preparation

---

## Member 2 — Backend API & Database Developer

**Branch:** `feat/backend-api`

### Files You Own

```
backend/app/main.py                         ← UPDATE: Already has router imports (add middleware)
backend/app/config.py                       ← UPDATE: Add any new config values
backend/app/database.py                     ← UPDATE: Already has engine + session (may need tweaks)
backend/app/dependencies.py                 ← CREATE: get_current_user, role checker dependencies

backend/app/routers/auth.py                 ← UPDATE: Implement register, login, me endpoints
backend/app/routers/employees.py            ← UPDATE: Implement all employee CRUD endpoints
backend/app/routers/videos.py               ← UPDATE: Implement upload, list, process, status endpoints
backend/app/routers/attendance.py           ← UPDATE: Implement list, summary, employee attendance
backend/app/routers/tracking.py             ← UPDATE: Implement logs and heatmap endpoints
backend/app/routers/reports.py              ← UPDATE: Implement daily, weekly, employee, export

backend/app/models/user.py                  ← EXISTS: Update if needed
backend/app/models/employee.py              ← EXISTS: Update if needed
backend/app/models/video.py                 ← EXISTS: Update if needed
backend/app/models/attendance.py            ← EXISTS: Update if needed
backend/app/models/tracking_log.py          ← EXISTS: Update if needed

backend/app/schemas/user.py                 ← CREATE: UserCreate, UserLogin, UserResponse
backend/app/schemas/employee.py             ← CREATE: EmployeeCreate, EmployeeUpdate, EmployeeResponse
backend/app/schemas/video.py                ← CREATE: VideoUpload, VideoResponse, ProcessingStatus
backend/app/schemas/attendance.py           ← CREATE: AttendanceResponse, AttendanceSummary
backend/app/schemas/tracking.py             ← CREATE: TrackingLogResponse
backend/app/schemas/report.py              ← CREATE: DailyReport, WeeklyReport, EmployeeReport

backend/app/services/auth_service.py        ← CREATE: register, login, verify_token logic
backend/app/services/employee_service.py    ← CREATE: CRUD operations for employees
backend/app/services/video_service.py       ← CREATE: Upload handling, Celery job dispatch
backend/app/services/attendance_service.py  ← CREATE: Attendance queries and summaries
backend/app/services/report_service.py      ← CREATE: Report generation and CSV/PDF export

backend/app/utils/security.py               ← CREATE: JWT create/verify, password hash/verify
backend/app/utils/file_storage.py           ← CREATE: Save/retrieve files to storage/

backend/alembic/env.py                      ← CREATE: Alembic migration environment
backend/alembic.ini                         ← CREATE: Alembic config
backend/alembic/versions/                   ← CREATE: Migration files

backend/.env                                ← CREATE: Copy from .env.example, fill real values
```

### Already Created For You (DO NOT recreate)

```
backend/app/__init__.py                     ← Package init (ready)
backend/app/models/__init__.py              ← Package init (ready)
backend/app/routers/__init__.py             ← Package init (ready)
backend/app/schemas/__init__.py             ← Package init (ready)
backend/app/services/__init__.py            ← Package init (ready)
backend/app/utils/__init__.py               ← Package init (ready)
backend/requirements.txt                    ← Dependencies (ready, pip install -r)
backend/.env.example                        ← Template (ready)
docker-compose.yml                          ← PostgreSQL + Redis (ready, docker compose up)
```

### Week-by-Week Tasks

**Week 1:**
- `pip install -r requirements.txt`
- `docker compose up -d` (starts PostgreSQL + Redis)
- Create `backend/.env` from `.env.example`
- Set up Alembic, run first migration to create all tables
- Implement `utils/security.py` (JWT + password hashing)
- Implement `routers/auth.py` (register, login, me)

**Week 2:**
- Create all Pydantic schemas in `schemas/`
- Implement `routers/employees.py` (full CRUD)
- Implement `routers/videos.py` (upload, list, get)
- Implement `services/employee_service.py` and `services/video_service.py`

**Week 3:**
- Implement `routers/attendance.py` and `routers/reports.py`
- Set up Celery worker for background video processing
- Implement `routers/videos.py` → `/process` endpoint (triggers AI pipeline)
- Add WebSocket or polling for processing status updates

**Week 4:**
- Integrate AI pipeline: When `/videos/{id}/process` is called, invoke `ai_pipeline/pipeline.py`
- Write pipeline results (attendance, tracking logs) to database
- Test all endpoints with Swagger UI at `http://localhost:8000/api/docs`

**Week 5:**
- Add input validation, error handling, rate limiting
- Implement CSV/PDF export in `services/report_service.py`
- Performance: add database indexes, optimize queries

---

## Member 3 — Video Processing Engineer

**Branch:** `feat/video-processor`

### Files You Own

```
ai_pipeline/video_processor/extractor.py    ← UPDATE: Implement FrameExtractor class
ai_pipeline/video_processor/storage.py      ← CREATE: Frame file management utilities
ai_pipeline/video_processor/__init__.py     ← UPDATE: Export FrameExtractor
```

### Already Created For You (DO NOT modify)

```
ai_pipeline/interfaces.py                   ← BaseVideoProcessor ABC + FrameData dataclass
ai_pipeline/pipeline.py                     ← Pipeline orchestrator (calls your code)
ai_pipeline/requirements.txt                ← Dependencies (pip install -r)
```

### What You Must Implement

```python
# In extractor.py — your class MUST extend BaseVideoProcessor

class FrameExtractor(BaseVideoProcessor):

    def extract_frames(self, video_path: str, fps: int = 1) -> list[FrameData]:
        """
        1. Open video with cv2.VideoCapture(video_path)
        2. Read the video's original FPS: cap.get(cv2.CAP_PROP_FPS)
        3. Calculate frame interval: interval = original_fps / fps
        4. Loop through frames, extract every Nth frame
        5. Save each frame to storage/frames/ as JPG
        6. Return list of FrameData(frame_number, timestamp_sec, image, image_path)
        """

    def get_video_metadata(self, video_path: str) -> dict:
        """
        Return: { "duration": float, "width": int, "height": int,
                  "total_frames": int, "original_fps": float }
        """
```

```python
# In storage.py — CREATE this file

class FrameStorage:
    def save_frame(self, frame: np.ndarray, video_id: str, frame_number: int) -> str:
        """Save frame image to storage/frames/{video_id}/frame_{N}.jpg, return path."""

    def get_frame(self, path: str) -> np.ndarray:
        """Load frame image from disk."""

    def cleanup(self, video_id: str) -> None:
        """Delete all frames for a video."""
```

### How to Test Independently

1. Download any MP4 video (even a short 10-second clip)
2. Run your `FrameExtractor` directly:
```python
extractor = FrameExtractor(output_dir="../storage/frames")
frames = extractor.extract_frames("test_video.mp4", fps=1)
print(f"Extracted {len(frames)} frames")
print(f"First frame shape: {frames[0].image.shape}")
```

### Your Output Goes To → Member 4

Member 4 receives your `list[FrameData]` and runs person detection on each frame.

---

## Member 4 — Person Detection & Face Detection Engineer

**Branch:** `feat/detection`

### Files You Own

```
ai_pipeline/detection/person_detector.py    ← UPDATE: Implement PersonDetector class
ai_pipeline/detection/face_detector.py      ← UPDATE: Implement FaceDetector class
ai_pipeline/detection/detector.py           ← CREATE: Combined Detector class (extends BaseDetector)
ai_pipeline/detection/__init__.py           ← UPDATE: Export Detector class
```

### Already Created For You (DO NOT modify)

```
ai_pipeline/interfaces.py                   ← BaseDetector ABC + PersonDetection, FaceDetection, DetectionResult
ai_pipeline/pipeline.py                     ← Calls your detect() method
ai_pipeline/requirements.txt                ← Has ultralytics + insightface
```

### What You Must Implement

```python
# person_detector.py
class PersonDetector:
    def __init__(self, model_path="yolov8n.pt", confidence_threshold=0.5):
        # Load: from ultralytics import YOLO; self.model = YOLO(model_path)

    def detect_persons(self, frame: FrameData) -> list[PersonDetection]:
        # 1. Run YOLO on frame.image
        # 2. Filter results for class "person" (class_id=0)
        # 3. For each detection: crop person from frame, create BoundingBox
        # 4. Return list[PersonDetection]

# face_detector.py
class FaceDetector:
    def __init__(self, confidence_threshold=0.8):
        # Load RetinaFace model

    def detect_faces(self, persons: list[PersonDetection]) -> list[FaceDetection]:
        # 1. For each PersonDetection, run RetinaFace on person_crop
        # 2. Get face bounding box + 5-point landmarks
        # 3. Align and crop face image (112x112)
        # 4. Return list[FaceDetection]

# detector.py — CREATE this (combines both)
class Detector(BaseDetector):
    def __init__(self):
        self.person_detector = PersonDetector()
        self.face_detector = FaceDetector()

    def detect_persons(self, frame): return self.person_detector.detect_persons(frame)
    def detect_faces(self, persons): return self.face_detector.detect_faces(persons)
    def detect(self, frame: FrameData) -> DetectionResult:
        persons = self.detect_persons(frame)
        faces = self.detect_faces(persons)
        return DetectionResult(frame.frame_number, frame.timestamp_sec, persons, faces)
```

### How to Test Independently

1. Get 5 sample frame images (any office/people photos from the internet)
2. Create `FrameData` manually and pass to your detector:
```python
import cv2
img = cv2.imread("sample_office.jpg")
frame = FrameData(frame_number=1, timestamp_sec=0.0, image=img, image_path="sample_office.jpg")
detector = Detector()
result = detector.detect(frame)
print(f"Found {len(result.persons)} persons, {len(result.faces)} faces")
```

### Your Input Comes From → Member 3 (`list[FrameData]`)
### Your Output Goes To → Member 5 (`DetectionResult` with faces)

---

## Member 5 — Face Recognition Engineer

**Branch:** `feat/recognition`

### Files You Own

```
ai_pipeline/recognition/embedder.py         ← UPDATE: Implement FaceEmbedder class
ai_pipeline/recognition/matcher.py          ← UPDATE: Implement FaceMatcher class
ai_pipeline/recognition/face_db.py          ← CREATE: Database operations for face embeddings
ai_pipeline/recognition/__init__.py         ← UPDATE: Export FaceMatcher
```

### Already Created For You (DO NOT modify)

```
ai_pipeline/interfaces.py                   ← BaseRecognizer ABC + RecognitionResult, FaceDetection
ai_pipeline/pipeline.py                     ← Calls your identify_employee() method
ai_pipeline/requirements.txt                ← Has insightface + onnxruntime
```

### What You Must Implement

```python
# embedder.py
class FaceEmbedder:
    def __init__(self, model_name="buffalo_l"):
        # Load: import insightface; self.model = insightface.app.FaceAnalysis(name=model_name)

    def generate_embedding(self, face: FaceDetection) -> np.ndarray:
        # 1. Pass face.face_crop to InsightFace
        # 2. Get 512-d embedding vector
        # 3. Normalize (L2 norm)
        # 4. Return np.ndarray of shape (512,)

# matcher.py — extend BaseRecognizer
class FaceMatcher(BaseRecognizer):
    def __init__(self, threshold=0.6):
        self.embedder = FaceEmbedder()
        self.face_db = FaceDB()  # your face_db.py

    def generate_embedding(self, face): return self.embedder.generate_embedding(face)

    def compare_embeddings(self, emb1, emb2) -> float:
        # Cosine similarity: np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))

    def identify_employee(self, face: FaceDetection, threshold=0.6) -> RecognitionResult:
        # 1. Generate embedding for input face
        # 2. Load all known embeddings from face_db
        # 3. Compare with each using compare_embeddings()
        # 4. If best match > threshold → return matched employee_id
        # 5. If no match → return RecognitionResult with employee_id=None

    def register_face(self, employee_id: str, face: FaceDetection) -> bool:
        # 1. Generate embedding
        # 2. Save to face_db (employee_id + embedding + face image)

# face_db.py — CREATE this
class FaceDB:
    def save_embedding(self, employee_id: str, embedding: np.ndarray, face_path: str): ...
    def get_all_embeddings(self) -> list[dict]:  # [{employee_id, embedding, ...}]
    def get_employee_embeddings(self, employee_id: str) -> list[np.ndarray]: ...
    def delete_embeddings(self, employee_id: str): ...
```

### How to Test Independently

1. Get 3 different face images (cropped, 112x112)
2. Test embedding + matching:
```python
matcher = FaceMatcher(threshold=0.6)
# Register a face
matcher.register_face("EMP001", face_detection_1)
# Try to identify same person from different photo
result = matcher.identify_employee(face_detection_2)
print(f"Identified: {result.employee_id}, confidence: {result.confidence}")
```

### Your Input Comes From → Member 4 (`FaceDetection` from `DetectionResult.faces`)
### Your Output Goes To → Member 6 (`RecognitionResult`)

---

## Member 6 — Tracking & Report Generation Engineer

**Branch:** `feat/tracking`

### Files You Own

```
ai_pipeline/tracker/deep_sort_tracker.py    ← UPDATE: Implement DeepSortTracker class
ai_pipeline/tracker/attendance_calculator.py ← UPDATE: Implement AttendanceCalculator class
ai_pipeline/tracker/report_generator.py     ← UPDATE: Implement ReportGenerator class
ai_pipeline/tracker/__init__.py             ← UPDATE: Export DeepSortTracker
```

### Already Created For You (DO NOT modify)

```
ai_pipeline/interfaces.py                   ← BaseTracker ABC + TrackEntry, AttendanceResult
ai_pipeline/pipeline.py                     ← Calls your update() and calculate_attendance()
ai_pipeline/requirements.txt                ← Has deep-sort-realtime
```

### What You Must Implement

```python
# deep_sort_tracker.py — extend BaseTracker
class DeepSortTracker(BaseTracker):
    def __init__(self, max_age=30):
        # from deep_sort_realtime.deepsort_tracker import DeepSort
        # self.tracker = DeepSort(max_age=max_age)

    def update(self, detections: list[RecognitionResult]) -> list[TrackEntry]:
        # 1. Convert RecognitionResult list to DeepSORT format:
        #    bboxes = [[x, y, x+w, y+h, confidence] for each detection]
        # 2. Call self.tracker.update_tracks(bboxes, frame=current_frame)
        # 3. For each active track, create TrackEntry with track_id + employee_id
        # 4. Return list[TrackEntry]

    def calculate_attendance(self, all_tracks: list[TrackEntry]) -> list[AttendanceResult]:
        # Delegate to AttendanceCalculator
        calc = AttendanceCalculator()
        return calc.calculate(all_tracks)

    def generate_timeline(self, tracks: list[TrackEntry], employee_id: str) -> list[dict]:
        # Filter tracks for this employee
        # Convert to [{time: "09:02", event: "entry", zone: "Main Entrance"}, ...]

# attendance_calculator.py
class AttendanceCalculator:
    def __init__(self, break_threshold_minutes=15):
        self.break_threshold = break_threshold_minutes

    def calculate(self, tracks: list[TrackEntry]) -> list[AttendanceResult]:
        # 1. Group tracks by employee_id
        # 2. For each employee:
        #    - first_seen = min(timestamp_sec)
        #    - last_seen = max(timestamp_sec)
        #    - total_minutes = (last_seen - first_seen) / 60
        #    - Find gaps > break_threshold → sum as break_minutes
        #    - Build timeline from track entries
        # 3. Return list[AttendanceResult]

    def detect_breaks(self, employee_tracks: list[TrackEntry]) -> list[dict]:
        # Find gaps > self.break_threshold between consecutive tracks
        # Return [{"start": float, "end": float, "duration_minutes": int}]

# report_generator.py
class ReportGenerator:
    def generate_daily_report(self, attendance: list[AttendanceResult], date: str) -> dict:
        # Return {date, total, present, absent, average_hours, records: [...]}

    def generate_employee_timeline(self, tracks: list[TrackEntry], employee_id: str) -> list[dict]:
        # Return [{"time": "09:02", "event": "entry", "zone": "Main Entrance"}, ...]
```

### How to Test Independently

Create synthetic tracking data and test:
```python
from ai_pipeline.interfaces import RecognitionResult, BoundingBox
import numpy as np

# Simulate 10 frames of detections for 2 employees
detections = []
for frame in range(10):
    detections.append(RecognitionResult(
        frame_number=frame, timestamp_sec=frame * 60.0,
        employee_id="EMP001", employee_name="Rahul",
        confidence=0.95, embedding=np.zeros(512),
        face_image_path="", bbox=BoundingBox(100, 100, 50, 50, 0.95)
    ))

tracker = DeepSortTracker()
all_tracks = []
for det in detections:
    tracks = tracker.update([det])
    all_tracks.extend(tracks)

attendance = tracker.calculate_attendance(all_tracks)
print(f"Attendance records: {len(attendance)}")
for a in attendance:
    print(f"  {a.employee_name}: {a.total_minutes} mins, breaks: {a.break_minutes} mins")
```

### Your Input Comes From → Member 5 (`list[RecognitionResult]`)
### Your Output Goes To → Backend database (via pipeline orchestrator)

---

## Quick Reference — Who Touches What

| Folder/File | M1 | M2 | M3 | M4 | M5 | M6 |
|---|---|---|---|---|---|---|
| `src/app/` (pages) | ✅ | | | | | |
| `src/components/` | ✅ | | | | | |
| `src/hooks/` | ✅ | | | | | |
| `src/types/` | 🔒 | | | | | |
| `src/lib/` | 🔒 | | | | | |
| `src/app/mock/` | 🔒 | | | | | |
| `backend/app/routers/` | | ✅ | | | | |
| `backend/app/models/` | | ✅ | | | | |
| `backend/app/schemas/` | | ✅ | | | | |
| `backend/app/services/` | | ✅ | | | | |
| `backend/app/utils/` | | ✅ | | | | |
| `ai_pipeline/video_processor/` | | | ✅ | | | |
| `ai_pipeline/detection/` | | | | ✅ | | |
| `ai_pipeline/recognition/` | | | | | ✅ | |
| `ai_pipeline/tracker/` | | | | | | ✅ |
| `ai_pipeline/interfaces.py` | 🔒 | 🔒 | 🔒 | 🔒 | 🔒 | 🔒 |
| `ai_pipeline/pipeline.py` | 🔒 | 🔒 | 🔒 | 🔒 | 🔒 | 🔒 |
| `docker-compose.yml` | 🔒 | | | | | |

✅ = You own this, implement here | 🔒 = Already created, DO NOT modify (shared)

---

## Data Flow Summary

```
Member 3                Member 4              Member 5              Member 6
FrameExtractor    →     Detector        →     FaceMatcher     →     DeepSortTracker
                                                                         ↓
Video File              FrameData             DetectionResult       RecognitionResult
   ↓                       ↓                      ↓                      ↓
list[FrameData]     DetectionResult        RecognitionResult      AttendanceResult
                   (persons + faces)      (employee_id + conf)   (entry/exit/breaks)
                                                                         ↓
                                                                   Member 2 (Backend)
                                                                   Saves to Database
                                                                         ↓
                                                                   Member 1 (Frontend)
                                                                   Displays in Dashboard
```
