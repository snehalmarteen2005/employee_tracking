# Employee Tracking & Attendance System

An AI-powered employee attendance tracking system utilizing video processing to detect and track employee presence.

## Setup Instructions (for fresh clones)

Follow these steps exactly to get your local environment running smoothly and perfectly mirroring the production data state.

### 1. Start Infrastructure (PostgreSQL & Redis)
Ensure Docker is installed and running, then start the required databases from the root directory:
```bash
docker compose up -d
```

### 2. Backend Setup
Open a terminal and navigate to the `backend/` directory:
```bash
cd backend
python -m venv venv

# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Initialize & Seed Database (CRITICAL)
If you just cloned this project, your database is empty. You MUST initialize the tables and seed the initial users and employees.
From the `backend/` directory, run:
```bash
# This creates the schema AND adds default mock employees + admin user
python init_db.py
```
*(Note: If you are setting up for the first time, `init_db.py` handles everything safely for you. However, if you are pulling new changes on an existing database, you MUST run `alembic upgrade head` to apply new schema migrations.)*

### 4. Start the Backend API
From the `backend/` directory, ensure your virtual environment is active and run:
```bash
python -m uvicorn app.main:app --reload
```
The API will be available at `http://localhost:8000/api/docs`.

### 5. Frontend Setup
Open a new terminal in the root `attendance-tracking` directory:
```bash
npm install
npm run dev
```

### 6. Log In
Open your browser to `http://localhost:3000`. Use the default admin credentials created by the seed script:
- **Email:** `admin@localhost`
- **Password:** `adminpass`

### Note on Video Processing
Video processing now runs via FastAPI `BackgroundTasks`. When you upload a video in the UI, it will automatically start processing. You **do not** need to start a separate Celery worker or ensure Redis is running just to process videos. However, if you are working on the Celery pipeline directly, you can still run `celery -A app.celery_app worker --loglevel=info --pool=solo` in a separate terminal.
