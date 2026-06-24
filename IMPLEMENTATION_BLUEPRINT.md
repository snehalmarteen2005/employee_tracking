# AI-Based Employee Tracking and Attendance Analytics System
# Complete Implementation Blueprint

## 0. Project Target

Build a production-ready system that:
1. Uploads surveillance videos.
2. Extracts frames.
3. Detects persons and faces.
4. Identifies employees using face embeddings.
5. Tracks movement across frames.
6. Computes attendance, break time, and working hours.
7. Generates reports and analytics.
8. Supports future real-time CCTV integration.

This blueprint is aligned with the existing workspace under `attendance-tracking/` and uses only free/open-source tools.

---

## 1. System Architecture

### 1.1 High-Level Architecture

```text
Browser / Admin UI (Next.js 15 + TypeScript)
            |
            v
   API Gateway / FastAPI Backend
      |--- Auth / Employees / Videos / Tracking / Attendance / Reports
      |
      +--> PostgreSQL (users, employees, videos, attendance, tracking_logs, reports)
      +--> MinIO (raw videos, frames, face crops, exports)
      +--> Redis + Celery (background AI processing jobs)
      +--> AI Pipeline (OpenCV + YOLOv8 + RetinaFace + InsightFace + DeepSORT)
```

### 1.2 Component Diagram

```text
Frontend
  - app/(auth)/login
  - app/dashboard
  - app/employees
  - app/upload
  - app/attendance
  - app/reports
  - app/settings
    |
    v
API Layer
  - auth.py
  - employees.py
  - videos.py
  - attendance.py
  - tracking.py
  - reports.py
    |
    v
Services
  - auth_service.py
  - employee_service.py
  - video_service.py
  - attendance_service.py
  - report_service.py
    |
    v
AI Pipeline
  - video_processor/extractor.py
  - detection/person_detector.py
  - detection/face_detector.py
  - recognition/embedder.py
  - recognition/matcher.py
  - tracker/deep_sort_tracker.py
  - tracker/attendance_calculator.py
  - tracker/report_generator.py
```

### 1.3 Data Flow Diagram

```text
Upload video
   -> Save to MinIO / storage/videos
   -> Create video row in PostgreSQL
   -> Queue Celery job
   -> Extract frames (OpenCV/FFmpeg)
   -> Detect persons (YOLOv8)
   -> Detect faces (RetinaFace)
   -> Generate embeddings (InsightFace)
   -> Match to employees
   -> Track movement (DeepSORT)
   -> Compute attendance, breaks, hours
   -> Store results in PostgreSQL
   -> Render dashboard and reports in Next.js UI
```

### 1.4 AI Pipeline Diagram

```text
video.mp4
   |
   v
FrameExtractor
   -> frames/{video_id}/frame_0001.jpg, frame_0002.jpg, ...
   |
   v
PersonDetector (YOLOv8)
   -> person crops
   |
   v
FaceDetector (RetinaFace)
   -> face crops + landmarks
   |
   v
FaceEmbedder / FaceMatcher (InsightFace)
   -> employee_id + confidence
   |
   v
DeepSortTracker
   -> movement tracks + entry/exit/break events
   |
   v
AttendanceCalculator + ReportGenerator
   -> attendance records + reports + dashboard data
```

### 1.5 Frontend Architecture

- App Router with route groups for auth and dashboard.
- Tailwind + ShadCN UI for consistent design.
- React Query for async caching and status updates.
- Axios-based API client in `src/lib/api-client.ts`.
- Hooks for `useAuth`, `useEmployees`, `useUpload`, `useAttendance`, and `useReports`.
- Mock data used until backend is wired.

### 1.6 Backend Architecture

- FastAPI application entry point in `backend/app/main.py`.
- Router layer for API endpoints.
- Service layer for business logic.
- Repository/ORM layer via SQLAlchemy.
- Celery tasks for asynchronous processing.
- JWT-based security using `python-jose` and `passlib`.

### 1.7 Database Architecture

- PostgreSQL for transactional records.
- JSONB for flexible metadata and timeline payloads.
- `pgvector` extension recommended for face embeddings in production.
- MinIO for binary assets (video files, frames, export files).

---

## 2. Complete Project Folder Structure

```text
attendance-tracking/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
├── docker-compose.yml
├── eslint.config.mjs
├── next-env.d.ts
├── next.config.ts
├── package.json
├── package-lock.json
├── postcss.config.mjs
├── tsconfig.json
├── README.md
├── IMPLEMENTATION_BLUEPRINT.md
├── TEAM_ASSIGNMENTS.md
├── test_video_processor.py
├── src/
│   ├── app/
│   │   ├── (auth)/
│   │   │   ├── login/page.tsx
│   │   │   └── register/page.tsx
│   │   ├── (dashboard)/
│   │   │   ├── dashboard/page.tsx
│   │   │   ├── employees/page.tsx
│   │   │   ├── employees/[id]/page.tsx
│   │   │   ├── attendance/page.tsx
│   │   │   ├── reports/page.tsx
│   │   │   ├── upload/page.tsx
│   │   │   └── settings/page.tsx
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── providers.tsx
│   ├── components/
│   │   ├── layout/
│   │   │   ├── AppShell.tsx
│   │   │   ├── Navbar.tsx
│   │   │   └── Sidebar.tsx
│   │   ├── dashboard/
│   │   │   ├── StatCard.tsx
│   │   │   ├── AttendanceChart.tsx
│   │   │   ├── RecentActivity.tsx
│   │   │   └── LiveStatusGrid.tsx
│   │   ├── employees/
│   │   │   ├── EmployeeTable.tsx
│   │   │   ├── EmployeeCard.tsx
│   │   │   └── EmployeeTimeline.tsx
│   │   ├── upload/
│   │   │   ├── VideoDropzone.tsx
│   │   │   └── ProcessingStatus.tsx
│   │   ├── attendance/
│   │   │   ├── AttendanceTable.tsx
│   │   │   └── AttendanceFilter.tsx
│   │   ├── reports/
│   │   │   ├── ReportChart.tsx
│   │   │   └── ReportExport.tsx
│   │   └── ui/
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── useEmployees.ts
│   │   ├── useAttendance.ts
│   │   ├── useReports.ts
│   │   └── useUpload.ts
│   ├── lib/
│   │   ├── api-client.ts
│   │   ├── constants.ts
│   │   ├── utils.ts
│   │   └── mock-data.ts
│   ├── services/
│   │   ├── api.ts
│   │   ├── auth.service.ts
│   │   ├── employee.service.ts
│   │   ├── report.service.ts
│   │   └── video.service.ts
│   ├── types/
│   │   ├── api.ts
│   │   ├── attendance.ts
│   │   ├── employee.ts
│   │   ├── index.ts
│   │   ├── report.ts
│   │   ├── tracking.ts
│   │   ├── user.ts
│   │   └── video.ts
│   └── app/mock/
│       ├── attendance.json
│       ├── dashboard-stats.json
│       ├── employees.json
│       └── reports.json
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── celery_app.py
│   │   ├── dependencies.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── employee.py
│   │   │   ├── video.py
│   │   │   ├── attendance.py
│   │   │   ├── tracking_log.py
│   │   │   └── report.py
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── employees.py
│   │   │   ├── videos.py
│   │   │   ├── attendance.py
│   │   │   ├── tracking.py
│   │   │   └── reports.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── employee.py
│   │   │   ├── video.py
│   │   │   ├── attendance.py
│   │   │   ├── tracking.py
│   │   │   └── report.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── employee_service.py
│   │   │   ├── video_service.py
│   │   │   ├── attendance_service.py
│   │   │   └── report_service.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── security.py
│   │       ├── file_storage.py
│   │       ├── pagination.py
│   │       └── export.py
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_employees.py
│   │   ├── test_videos.py
│   │   ├── test_attendance.py
│   │   └── test_reports.py
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   ├── requirements.txt
│   ├── .env.example
│   └── init_db.py
├── ai_pipeline/
│   ├── __init__.py
│   ├── interfaces.py
│   ├── pipeline.py
│   ├── requirements.txt
│   ├── detection/
│   │   ├── __init__.py
│   │   ├── detector.py
│   │   ├── person_detector.py
│   │   └── face_detector.py
│   ├── recognition/
│   │   ├── __init__.py
│   │   ├── embedder.py
│   │   ├── matcher.py
│   │   └── face_db.py
│   ├── tracker/
│   │   ├── __init__.py
│   │   ├── attendance_calculator.py
│   │   ├── deep_sort_tracker.py
│   │   └── report_generator.py
│   └── video_processor/
│       ├── __init__.py
│       ├── extractor.py
│       └── storage.py
├── storage/
│   ├── videos/
│   ├── frames/
│   ├── faces/
│   ├── metadata/
│   └── exports/
├── scripts/
│   ├── bootstrap.sh
│   ├── seed_employees.py
│   ├── migrate_db.py
│   └── benchmark_ai.py
├── docs/
│   ├── architecture.md
│   ├── api.md
│   ├── deployment.md
│   └── runbook.md
└── tests/
    ├── e2e/
    ├── integration/
    └── performance/
```

---

## 3. Complete Database Design

### 3.1 Core Tables

Table: `users`
- id: UUID (PK)
- email: VARCHAR(255) UNIQUE NOT NULL
- hashed_password: VARCHAR(255) NOT NULL
- full_name: VARCHAR(255) NOT NULL
- role: VARCHAR(20) DEFAULT 'viewer'
- created_at: TIMESTAMP DEFAULT NOW()
- updated_at: TIMESTAMP DEFAULT NOW()
Indexes: `idx_users_email`, `idx_users_role`
Relationships: one-to-many with `videos`, `audit_logs`

Table: `employees`
- id: UUID (PK)
- employee_code: VARCHAR(50) UNIQUE NOT NULL
- name: VARCHAR(255) NOT NULL
- department: VARCHAR(100)
- designation: VARCHAR(100)
- profile_image_path: VARCHAR(500)
- is_active: BOOLEAN DEFAULT TRUE
- created_at: TIMESTAMP DEFAULT NOW()
- updated_at: TIMESTAMP DEFAULT NOW()
Indexes: `idx_employees_code`, `idx_employees_department`
Relationships: one-to-many with `employee_faces`, `tracking_logs`, `attendance`, `employee_timeline`

Table: `employee_faces`
- id: UUID (PK)
- employee_id: UUID (FK -> employees.id)
- face_image_path: VARCHAR(500)
- embedding_vector: VECTOR(512) (recommended via pgvector)
- confidence_score: FLOAT DEFAULT 0.0
- created_at: TIMESTAMP DEFAULT NOW()
Indexes: `idx_employee_faces_employee_id`
Relationships: many-to-one with `employees`

Table: `videos`
- id: UUID (PK)
- uploaded_by: UUID (FK -> users.id)
- filename: VARCHAR(255) NOT NULL
- file_path: VARCHAR(500) NOT NULL
- status: VARCHAR(20) DEFAULT 'uploaded'
- duration_seconds: FLOAT
- frame_count: INTEGER
- video_metadata: JSONB
- uploaded_at: TIMESTAMP DEFAULT NOW()
- processed_at: TIMESTAMP
Indexes: `idx_videos_uploaded_by`, `idx_videos_status`
Relationships: one-to-many with `video_processing_jobs`, `tracking_logs`, `attendance`

Table: `video_processing_jobs`
- id: UUID (PK)
- video_id: UUID (FK -> videos.id)
- stage: VARCHAR(30) NOT NULL
- status: VARCHAR(20) DEFAULT 'pending'
- progress: JSONB
- error_message: TEXT
- started_at: TIMESTAMP
- completed_at: TIMESTAMP
Indexes: `idx_jobs_video_id`, `idx_jobs_status`
Relationships: many-to-one with `videos`

Table: `tracking_logs`
- id: UUID (PK)
- video_id: UUID (FK -> videos.id)
- employee_id: UUID (FK -> employees.id, nullable)
- track_id: INTEGER NOT NULL
- frame_number: INTEGER NOT NULL
- frame_timestamp: TIMESTAMP
- bounding_box: JSONB NOT NULL
- zone: VARCHAR(50)
- confidence: FLOAT DEFAULT 0.0
- created_at: TIMESTAMP DEFAULT NOW()
Indexes: `idx_tracking_video_id`, `idx_tracking_employee_id`, `idx_tracking_frame_timestamp`
Relationships: many-to-one with `videos`, `employees`

Table: `attendance`
- id: UUID (PK)
- employee_id: UUID (FK -> employees.id)
- video_id: UUID (FK -> videos.id)
- attendance_date: DATE NOT NULL
- first_seen_at: TIMESTAMP
- last_seen_at: TIMESTAMP
- total_minutes_present: INTEGER DEFAULT 0
- break_duration_minutes: INTEGER DEFAULT 0
- status: VARCHAR(20) DEFAULT 'present'
- timeline: JSONB
- created_at: TIMESTAMP DEFAULT NOW()
Indexes: `idx_attendance_employee_id`, `idx_attendance_date`, `idx_attendance_status`
Relationships: many-to-one with `employees`, `videos`

Table: `employee_timeline`
- id: UUID (PK)
- employee_id: UUID (FK -> employees.id)
- video_id: UUID (FK -> videos.id)
- event_type: VARCHAR(30) NOT NULL
- event_time: TIMESTAMP NOT NULL
- zone: VARCHAR(100)
- metadata: JSONB
- created_at: TIMESTAMP DEFAULT NOW()
Indexes: `idx_timeline_employee_id`, `idx_timeline_event_time`
Relationships: many-to-one with `employees`, `videos`

Table: `reports`
- id: UUID (PK)
- report_type: VARCHAR(30) NOT NULL
- generated_by: UUID (FK -> users.id)
- generated_at: TIMESTAMP DEFAULT NOW()
- period_start: DATE
- period_end: DATE
- file_path: VARCHAR(500)
- summary: JSONB
- status: VARCHAR(20) DEFAULT 'ready'
Indexes: `idx_reports_generated_at`, `idx_reports_type`
Relationships: many-to-one with `users`

Table: `audit_logs`
- id: UUID (PK)
- actor_id: UUID (FK -> users.id, nullable)
- action: VARCHAR(100) NOT NULL
- entity_type: VARCHAR(100)
- entity_id: UUID
- metadata: JSONB
- created_at: TIMESTAMP DEFAULT NOW()
Indexes: `idx_audit_actor`, `idx_audit_created_at`
Relationships: many-to-one with `users`

### 3.2 SQL Schema

```sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email VARCHAR(255) NOT NULL UNIQUE,
  hashed_password VARCHAR(255) NOT NULL,
  full_name VARCHAR(255) NOT NULL,
  role VARCHAR(20) DEFAULT 'viewer',
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE employees (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  employee_code VARCHAR(50) NOT NULL UNIQUE,
  name VARCHAR(255) NOT NULL,
  department VARCHAR(100),
  designation VARCHAR(100),
  profile_image_path VARCHAR(500),
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE employee_faces (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  employee_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
  face_image_path VARCHAR(500),
  embedding_vector VECTOR(512),
  confidence_score FLOAT DEFAULT 0.0,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE videos (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  uploaded_by UUID NOT NULL REFERENCES users(id),
  filename VARCHAR(255) NOT NULL,
  file_path VARCHAR(500) NOT NULL,
  status VARCHAR(20) DEFAULT 'uploaded',
  duration_seconds FLOAT,
  frame_count INTEGER,
  video_metadata JSONB DEFAULT '{}'::jsonb,
  uploaded_at TIMESTAMP DEFAULT NOW(),
  processed_at TIMESTAMP
);

CREATE TABLE video_processing_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
  stage VARCHAR(30) NOT NULL,
  status VARCHAR(20) DEFAULT 'pending',
  progress JSONB DEFAULT '{}'::jsonb,
  error_message TEXT,
  started_at TIMESTAMP,
  completed_at TIMESTAMP
);

CREATE TABLE tracking_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
  employee_id UUID REFERENCES employees(id),
  track_id INTEGER NOT NULL,
  frame_number INTEGER NOT NULL,
  frame_timestamp TIMESTAMP,
  bounding_box JSONB NOT NULL,
  zone VARCHAR(50),
  confidence FLOAT DEFAULT 0.0,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE attendance (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  employee_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
  video_id UUID REFERENCES videos(id),
  attendance_date DATE NOT NULL,
  first_seen_at TIMESTAMP,
  last_seen_at TIMESTAMP,
  total_minutes_present INTEGER DEFAULT 0,
  break_duration_minutes INTEGER DEFAULT 0,
  status VARCHAR(20) DEFAULT 'present',
  timeline JSONB DEFAULT '[]'::jsonb,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE employee_timeline (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  employee_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
  video_id UUID REFERENCES videos(id),
  event_type VARCHAR(30) NOT NULL,
  event_time TIMESTAMP NOT NULL,
  zone VARCHAR(100),
  metadata JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE reports (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  report_type VARCHAR(30) NOT NULL,
  generated_by UUID REFERENCES users(id),
  generated_at TIMESTAMP DEFAULT NOW(),
  period_start DATE,
  period_end DATE,
  file_path VARCHAR(500),
  summary JSONB DEFAULT '{}'::jsonb,
  status VARCHAR(20) DEFAULT 'ready'
);

CREATE TABLE audit_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  actor_id UUID REFERENCES users(id),
  action VARCHAR(100) NOT NULL,
  entity_type VARCHAR(100),
  entity_id UUID,
  metadata JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_employees_employee_code ON employees(employee_code);
CREATE INDEX idx_employee_faces_employee_id ON employee_faces(employee_id);
CREATE INDEX idx_videos_status ON videos(status);
CREATE INDEX idx_tracking_employee_id ON tracking_logs(employee_id);
CREATE INDEX idx_tracking_frame_timestamp ON tracking_logs(frame_timestamp);
CREATE INDEX idx_attendance_date ON attendance(attendance_date);
CREATE INDEX idx_timeline_employee_time ON employee_timeline(employee_id, event_time);
CREATE INDEX idx_reports_generated_at ON reports(generated_at);
```

---

## 4. Complete API Design

### 4.1 Authentication APIs

POST /api/v1/auth/register
- Request: { email, password, full_name, role }
- Response: { access_token, refresh_token, user }
- Errors: 400 invalid payload, 409 email exists, 500 internal error

POST /api/v1/auth/login
- Request: { email, password }
- Response: { access_token, refresh_token, expires_in }
- Errors: 401 invalid credentials

POST /api/v1/auth/refresh-token
- Request: { refresh_token }
- Response: { access_token, refresh_token }
- Errors: 401 invalid or expired token

### 4.2 Employees APIs

GET /api/v1/employees
- Response: { items, total }
- Errors: 401 unauthorized

GET /api/v1/employees/{id}
- Response: employee + recent attendance + timeline
- Errors: 404 not found

POST /api/v1/employees
- Request: { employee_code, name, department, designation, profile_image_path }
- Response: created employee
- Errors: 400 validation error, 409 duplicate code

### 4.3 Videos APIs

POST /api/v1/videos/upload
- Request: multipart/form-data file, title, description
- Response: { video_id, status, file_path }
- Errors: 400 unsupported format, 413 too large, 500 storage failure

GET /api/v1/videos/{id}/status
- Response: { status, progress, stages }
- Errors: 404 not found

### 4.4 Tracking APIs

GET /api/v1/tracking/{employeeId}
- Response: movement logs, zones, timeline, confidence history
- Errors: 404 employee not found

### 4.5 Attendance APIs

GET /api/v1/attendance
- Query: date, employee_id, department
- Response: list of attendance records

GET /api/v1/attendance/{employeeId}
- Response: attendance summary and timeline for one employee

### 4.6 Reports APIs

GET /api/v1/reports
- Query: from, to, type
- Response: report list

GET /api/v1/reports/{id}
- Response: report file path, summary, download URL

### 4.7 Analytics APIs

GET /api/v1/dashboard
- Response: total_employees, present_today, absent_today, average_hours, weekly_trend, recent_activity, department_breakdown

### 4.8 Recommended Response Format

```json
{
  "success": true,
  "data": {},
  "message": "OK",
  "error": null
}
```

---

## 5. Complete Frontend Design

### 5.1 App Router Structure

```text
/app
  /login
  /register
  /dashboard
  /employees
  /employees/[id]
  /attendance
  /reports
  /upload
  /settings
```

### 5.2 Component Structure

- Layout: `AppShell`, `Navbar`, `Sidebar`
- Dashboard: `StatCard`, `AttendanceChart`, `RecentActivity`, `LiveStatusGrid`
- Employees: `EmployeeTable`, `EmployeeCard`, `EmployeeTimeline`
- Upload: `VideoDropzone`, `ProcessingStatus`
- Attendance: `AttendanceTable`, `AttendanceFilter`
- Reports: `ReportChart`, `ReportExport`

### 5.3 State Management

- React Query for server state.
- Local component state for form UI.
- `AuthContext` or `useAuth` for session state.

### 5.4 Service Layer Example

```ts
// src/services/api.ts
export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
  withCredentials: true,
});

export async function getDashboard() {
  const { data } = await api.get('/api/v1/dashboard');
  return data;
}
```

### 5.5 Hook Example

```ts
// src/hooks/useDashboard.ts
export function useDashboard() {
  return useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboard,
  });
}
```

### 5.6 Mock Data

Use `src/app/mock/*.json` until backend is ready.

---

## 6. Complete Backend Design

### 6.1 FastAPI Structure

```text
backend/app/
  main.py
  config.py
  database.py
  dependencies.py
  models/
  schemas/
  services/
  routers/
  utils/
```

### 6.2 Controllers (Routers)

- `auth.py` → login/register/refresh-token
- `employees.py` → CRUD and profile endpoints
- `videos.py` → uploads, status, processing trigger
- `attendance.py` → attendance list and summaries
- `tracking.py` → movement and timeline details
- `reports.py` → report listing and download endpoints

### 6.3 Services

- `auth_service.py`
- `employee_service.py`
- `video_service.py`
- `attendance_service.py`
- `report_service.py`

### 6.4 Schemas

- `auth.py`: `UserRegister`, `UserLogin`, `TokenResponse`
- `employee.py`: `EmployeeCreate`, `EmployeeResponse`
- `video.py`: `VideoUploadResponse`, `VideoStatusResponse`
- `attendance.py`: `AttendanceSummary`, `AttendanceRecordResponse`
- `report.py`: `ReportResponse`

### 6.5 Database Layer

Use SQLAlchemy sessions and Alembic migrations.

### 6.6 Utility Modules

- `security.py`: JWT create/verify, password hashing
- `file_storage.py`: MinIO or local file save/load logic
- `export.py`: CSV/PDF/Excel generation

### 6.7 Example Skeleton

```python
# backend/app/routers/auth.py
@router.post('/login')
def login(payload: UserLogin, db: Session = Depends(get_db)):
    return auth_service.login(db, payload)
```

```python
# backend/app/services/auth_service.py
class AuthService:
    def login(self, db, payload):
        user = db.query(User).filter(User.email == payload.email).first()
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=401, detail='Invalid credentials')
        return create_token(user)
```

---

## 7. Complete Video Processing Pipeline

### 7.1 Frame Extraction Pipeline

1. Upload MP4 video to `storage/videos/` or MinIO.
2. Open with OpenCV.
3. Read original FPS.
4. Extract one frame every `N = fps / target_fps` frames.
5. Save to `storage/frames/{video_id}/frame_{n}.jpg`.
6. Record metadata: duration, width, height, total_frames, timestamps.

### 7.2 OpenCV Implementation

```python
cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
interval = max(1, int(round(fps / target_fps)))
frame_idx = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    if frame_idx % interval == 0:
        cv2.imwrite(path, frame)
    frame_idx += 1
```

### 7.3 FFmpeg Implementation

```bash
ffmpeg -i input.mp4 -vf fps=1/3 storage/frames/%04d.jpg
```

### 7.4 Storage Strategy

- Raw video: `storage/videos/{video_id}/video.mp4`
- Frames: `storage/frames/{video_id}/frame_0001.jpg`
- Face crops: `storage/faces/{employee_id}/{video_id}/face_0001.jpg`
- Metadata: `storage/metadata/{video_id}.json`

### 7.5 Performance Optimizations

- Use GPU where available for YOLOv8/InsightFace.
- Sample at 1–2 FPS for production.
- Save only detections and crops, not every frame in DB.
- Use background jobs and chunked processing.

---

## 8. Complete Person Detection System

### 8.1 YOLOv8 Model Loading

```python
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
```

### 8.2 Inference Pipeline

1. Accept `FrameData`.
2. Run `model(frame.image, conf=0.45, verbose=False)`.
3. Keep only class `person`.
4. Create bounding boxes and crops.

### 8.3 Bounding Box Generation

Use `(x1, y1, x2, y2)` from YOLO outputs.

### 8.4 Confidence Thresholds

- Person detection: `0.45` minimum
- Face detection: `0.80`
- Recognition match: `0.60`

### 8.5 Performance Tuning

- Use `yolov8s.pt` for better recall on office CCTV.
- Resize frames to `640x640` for inference.
- Skip repeated frames when motion is low.

---

## 9. Complete Face Detection System

### 9.1 RetinaFace Pipeline

- For each person crop, run RetinaFace.
- Extract largest face and 5-point landmarks.
- Crop to `112x112` aligned face patch.

### 9.2 Cropping Strategy

```python
face_crop = aligned_face_image
```

### 9.3 Storage Strategy

Store face crops at:
`storage/faces/{employee_id}/{video_id}/frame_{n}_face_{m}.jpg`

### 9.4 Face Quality Validation

Reject if:
- face area too small
- confidence < 0.8
- landmarks invalid
- crop blurry or partially occluded

---

## 10. Complete Face Recognition System

### 10.1 InsightFace Embedding Generation

```python
embedding = insightface_model.get_embedding(face_crop)
embedding = embedding / np.linalg.norm(embedding)
```

### 10.2 Face Comparison

Use cosine similarity:

$$
\text{similarity}(a, b) = \frac{a \cdot b}{\|a\| \|b\|}
$$

### 10.3 Similarity Thresholds

- Match if similarity > 0.60
- Use `0.68` for higher precision in production

### 10.4 Employee Matching

- Load all stored embeddings from `employee_faces`.
- Compare against each registered face embedding.
- Assign best match; if none exceed threshold, mark as unknown.

### 10.5 Duplicate Prevention

- Reject duplicate embeddings within cosine threshold of 0.92.
- Require manual approval for new employees not in DB.

---

## 11. Complete Tracking System

### 11.1 DeepSORT Track Assignment

- Convert detection boxes to `[x1, y1, x2, y2, confidence]` format.
- Feed to `DeepSort` tracker.
- Assign stable track IDs across frames.

### 11.2 Track Persistence

Store every track update as a `tracking_logs` row.

### 11.3 Re-identification

When a face is recognized, map `track_id -> employee_id` in the tracker state.

### 11.4 Movement History Generation

Generate timeline entries such as:
- `entry` at entrance zone
- `break_start` at cafeteria zone
- `exit` at main exit

---

## 12. Complete Attendance Engine

### 12.1 Entry Detection

- First timestamp where an employee appears in a tracked sequence.
- Mark as `entry_time`.

### 12.2 Exit Detection

- Last timestamp when employee is seen before the track disappears.

### 12.3 Break Detection

- If there is a gap of > 15 minutes between consecutive detections, treat as a break.

### 12.4 Working Hours Calculation

```text
working_minutes = (last_seen - first_seen) - break_minutes
working_hours = working_minutes / 60
```

### 12.5 Attendance Percentage

```text
attendance_pct = present_days / total_work_days * 100
```

### 12.6 Pseudocode

```python
for employee in grouped_tracks:
    first_seen = min(track.timestamp)
    last_seen = max(track.timestamp)
    gaps = detect_gaps(employee.tracks)
    break_minutes = sum(gap.duration_minutes for gap in gaps if gap.duration_minutes >= 15)
    working_minutes = (last_seen - first_seen).total_seconds() / 60 - break_minutes
    create_attendance_record(employee, first_seen, last_seen, break_minutes, working_minutes)
```

---

## 13. Complete Reporting Engine

Generate:
- Daily report
- Weekly report
- Monthly report
- Employee report
- Attendance analytics
- Timeline report
- PDF export
- Excel export

Recommended outputs:
- `reports/{date}/daily_summary.csv`
- `reports/{date}/employee_timeline.pdf`
- `reports/{date}/attendance_dashboard.xlsx`

---

## 14. Complete Dashboard Analytics

KPIs:
- Total employees
- Present today
- Absent today
- Average working hours
- Late arrivals
- Videos processed

Charts:
- Weekly attendance trend
- Department presence breakdown
- Hourly occupancy heatmap
- Employee presence ratio

---

## 15. Complete Team Structure

Team size = 6

1. Frontend Lead
   - Builds Next.js app, routing, UI, hooks, dashboards.
2. Backend Lead
   - FastAPI, SQLAlchemy, auth, API contracts, deployment wiring.
3. Video Processing Engineer
   - Frame extraction, storage, FFmpeg/OpenCV pipeline.
4. Detection Engineer
   - YOLOv8 + RetinaFace integration and detections.
5. Recognition Engineer
   - InsightFace embeddings, matching, employee registration.
6. Tracking & Reports Engineer
   - DeepSORT, attendance logic, reporting, analytics.

Parallel work plan:
- Frontend and backend can be developed in parallel after API contract freeze.
- AI pipeline can be developed independently with mocked inputs.
- Reports and analytics depend on stable attendance outputs.

---

## 16. Complete Git Workflow

### 16.1 Branch Strategy

- `main` → production-ready code
- `develop` → integration branch
- `feat/frontend-ui`
- `feat/backend-api`
- `feat/video-processor`
- `feat/detection`
- `feat/recognition`
- `feat/tracking`

### 16.2 PR Strategy

- one feature branch per engineer
- PR to `develop`
- requires at least one reviewer
- CI checks must pass

### 16.3 Merge Strategy

- squash and merge for small features
- merge commit for release branches

### 16.4 Release Strategy

- tag releases as `v1.0.0`, `v1.1.0`, etc.
- deploy only from `main`

---

## 17. Complete Testing Strategy

- Frontend: React Testing Library + Playwright
- Backend: pytest + HTTPX
- API: FastAPI TestClient
- AI Module: synthetic videos and sample images
- Integration: end-to-end pipeline tests
- E2E: Playwright with real login and upload flow

Recommended tests:
- login and JWT refresh
- employee CRUD
- video upload and status polling
- frame extraction on sample MP4
- person and face detection on sample image
- recognition match threshold logic
- attendance summary calculation

---

## 18. Complete Deployment Plan

### 18.1 Docker

Use `docker-compose.yml` with services:
- postgres
- redis
- minio
- backend
- frontend

### 18.2 Production Architecture

```text
Client -> Nginx / Traefik -> Next.js Frontend
                           -> FastAPI Backend
                           -> PostgreSQL
                           -> Redis/Celery
                           -> MinIO
```

### 18.3 Suggested Compose Services

```yaml
services:
  postgres:
    image: postgres:16
  redis:
    image: redis:7
  minio:
    image: minio/minio
  backend:
    build: ./backend
  frontend:
    build: ./frontend
```

---

## 19. Complete Implementation Roadmap

### Week 1
Tasks:
- initialize repo and folders
- configure Docker Compose
- install dependencies
- configure env files
- create DB schema
Deliverables:
- working local dev stack
Dependencies:
- Docker, Python 3.10+, Node.js 20+
Risks:
- dependency conflicts, GPU model download time

### Week 2
Tasks:
- backend auth and employee CRUD
- create frontend shell pages
- set up API client and React Query
Deliverables:
- login/register flow and dashboard skeleton
Dependencies:
- DB schema and env config
Risks:
- stale mock data mismatch

### Week 3
Tasks:
- implement frame extraction
- implement YOLOv8 + RetinaFace
- implement face crop storage
Deliverables:
- working AI detection pipeline on sample video
Dependencies:
- video sample assets
Risks:
- model weights download and memory usage

### Week 4
Tasks:
- implement InsightFace matching
- implement DeepSORT tracking
- implement attendance calculations
Deliverables:
- identified employees and attendance records
Dependencies:
- face embeddings DB
Risks:
- threshold tuning and false positives

### Week 5
Tasks:
- integrate backend with AI pipeline
- implement reports and dashboard analytics
- add export flow
Deliverables:
- end-to-end processing and reporting
Dependencies:
- stable attendance engine
Risks:
- processing latency and storage growth

### Week 6
Tasks:
- optimize, harden, test, deploy
- add monitoring and runbooks
Deliverables:
- production-ready MVP
Dependencies:
- staging deployment environment
Risks:
- production security and performance tuning

---

## 20. Step-by-Step Build Guide

### Step 1 — Create the project

```bash
mkdir employee-tracking-system
cd employee-tracking-system
mkdir -p attendance-tracking/{backend,ai_pipeline,src,storage,docs,scripts,tests}
```

### Step 2 — Initialize frontend

```bash
cd attendance-tracking
npx create-next-app@latest . --ts --tailwind --eslint --app --src-dir --import-alias "@/*"
npm install @tanstack/react-query axios recharts lucide-react tailwind-merge clsx
```

### Step 3 — Initialize backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 4 — Install AI dependencies

```bash
cd ../ai_pipeline
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 5 — Start PostgreSQL, Redis, MinIO

```bash
docker compose up -d postgres redis minio
```

### Step 6 — Create DB schema

```bash
cd ../backend
alembic init alembic
alembic revision --autogenerate -m "initial_schema"
alembic upgrade head
```

### Step 7 — Implement authentication and employees

- Create JWT utilities
- Create login/register routes
- Create employee CRUD routes

### Step 8 — Implement video upload

- Save file to MinIO or `storage/videos`
- Create `videos` row
- Queue Celery task

### Step 9 — Implement AI processing pipeline

- Frame extraction
- Person detection
- Face detection
- Face recognition
- Tracking
- Attendance calculation

### Step 10 — Wire backend to AI pipeline

```python
from ai_pipeline.pipeline import run_pipeline
```

### Step 11 — Build frontend routes

- Login/Register
- Dashboard
- Employees
- Upload
- Attendance
- Reports

### Step 12 — Connect frontend to API

- Replace mocks with `useQuery()` and `axios`

### Step 13 — Add tests

```bash
pytest
npx playwright test
```

### Step 14 — Build and deploy

```bash
npm run build
docker compose up --build -d
```

---

## Implementation Checklist

- [ ] Create Docker Compose services
- [ ] Configure PostgreSQL and MinIO
- [ ] Implement JWT auth
- [ ] Implement employee and video CRUD
- [ ] Build AI pipeline modules
- [ ] Store embeddings and attendance events
- [ ] Create dashboard and reports UI
- [ ] Add tests and CI
- [ ] Deploy to production

This blueprint is the complete implementation guide for the project and can be used as the source of truth by the 6-person team.
