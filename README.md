# TalentForge Job Portal

**TalentForge** is a full‑stack job portal that connects job seekers and employers.  It provides a modern front‑end for browsing jobs and managing profiles together with a FastAPI back‑end that handles user management, job postings, resume uploads and application tracking.  The platform also includes an AI‑powered career assistant and machine‑learning models for resume screening and job matching.

## Key Features

* **User and Employer Accounts** – Separate authentication flows for job seekers and employers with JWT‑based session management.
* **Job Posting & Management** – Employers can create and edit job postings, view applications and download resumes.
* **Job Search & Applications** – Job seekers can browse vacancies, filter by category, upload multiple resumes and submit applications to roles.
* **Resume Screening & Job Matching** – The back‑end includes ML models (`job_match_idf.json`, `skill_weights.json`) that analyse resume content and compute fit scores for jobs.
* **AI Career Assistant** – A chat endpoint (`/chat`) exposes a retrieval‑augmented generator (RAG) that gives personalised career guidance and resume advice.  User resumes are added to the chat context so the assistant can suggest improvements.
* **Micro‑services style FastAPI back‑end** – Modular routers handle authentication, users, jobs, resumes, career resources, employers, applications, screening and the AI assistant.  SQLAlchemy and Pydantic handle ORM and data validation.
* **React + Vite Front‑end** – A modern React interface (generated from an Alpha template) with TypeScript and Tailwind CSS, allowing job seekers and employers to interact with the API seamlessly.
* **Containerised Deployment** – Dockerfiles are provided for both the front‑end and back‑end.  A `docker-compose.yml` orchestrates services for local development or production.

## Architecture

### Overview

The repository is split into two services:

| Component      | Description |
|---------------|-------------|
| **Back‑end (`backend/`)** | A FastAPI application that exposes REST endpoints and a chat endpoint for the AI assistant.  It uses SQLAlchemy to connect to a SQLite database (`careerai_db.db`) and includes multiple routers (e.g., `jobs.py`, `users.py`, `employers.py`, `resumes.py`, `applications.py`, `screening.py`, `assistant.py`).  The `ml` and `ml_models` folders store scripts and model weights used for resume screening and job matching.  During startup (`main.py`), directories for uploads, logs and ML models are created and sample jobs are seeded. |
| **Front‑end (`frontend/`)** | A Vite‑powered React application built with TypeScript, Tailwind CSS and PostCSS.  It consumes the FastAPI API and provides pages for job listings, employer dashboards and application forms.  The front‑end includes a `public/` folder for static assets, a `src/` directory for components and pages and a concise `README.md` describing how to run the client locally. |


### Data Flow

1. **Authentication** – Users and employers sign up and log in via the `/auth` router; JWT tokens are issued and required for protected endpoints.
2. **Job Management** – Employers create and manage job postings through the `/jobs` router.  Jobs are persisted in the database and made available to job seekers through the `/jobs` GET endpoints.
3. **Resume Upload & Screening** – Job seekers upload resumes through the `/resumes` router.  Uploaded PDF files are stored in the `uploads/resumes/` directory.  When applications are submitted, the `/screening` router invokes ML models in `ml_models/` to score applicant resumes against job descriptions.
4. **Applications & Matching** – The `/applications` router accepts job applications and links candidates with job postings.  Fit scores computed by the screening service help employers prioritise interviews.
5. **AI Assistant** – The `/assistant` router exposes a `/chat` POST endpoint.  It embeds the user’s resume text into the context and calls a retrieval‑augmented model (RAG) to generate career guidance, such as resume improvements or interview tips.

## Setup & Installation

### Prerequisites

* **Back‑end**: Python 3.9+ and pip or Docker
* **Front‑end**: Node.js 16+ and npm or Docker

### Running with Docker (recommended)

1. Clone this repository:

   ```bash
   git clone https://github.com/ishaq019/job-portal.git
   cd job-portal
   ```
2. Build and start the services:

   ```bash
   docker-compose up --build
   ```
   This will start the FastAPI back‑end at `http://localhost:8000` and the React front‑end at `http://localhost:5173` (ports may be overridden in the compose file).  Swagger API docs are available at `http://localhost:8000/docs`.

### Running manually

#### Back‑end

1. Navigate to the back‑end folder and install dependencies:

   ```bash
   cd backend
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Initialize ML dependencies (optional – downloads model weights):

   ```bash
   python install_ml_dependencies.py
   ```

3. Start the FastAPI server:

   ```bash
   uvicorn main:app --reload
   ```

   The API will be served at `http://localhost:8000`.

#### Front‑end

1. Navigate to the front‑end folder:

   ```bash
   cd frontend
   ```

2. Install dependencies and run the development server:

   ```bash
   npm install
   npm run dev
   ```

   The client will run at `http://localhost:5173` by default.

## Directory Structure

```text
job-portal/
├── backend/
│   ├── app/
│   │   ├── core/          # configuration and utility functions
│   │   ├── ml/            # machine learning pipeline code (embedding, matching)
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── routers/       # FastAPI routers for users, jobs, resumes, applications, etc.
│   │   ├── schemas/       # Pydantic schemas for request/response models
│   │   └── ...
│   ├── ml_models/         # pre‑trained ML model files used for job matching
│   ├── uploads/resumes/   # uploaded resume files
│   ├── logs/              # application logs
│   ├── main.py            # FastAPI entrypoint
│   └── requirements.txt   # Python dependencies
├── frontend/
│   ├── public/            # static assets (icons, manifest)
│   ├── src/               # React components and pages
│   ├── package.json       # Node dependencies and scripts
│   └── README.md          # front‑end specific instructions
├── docker-compose.yml     # orchestrates backend & frontend services
└── README.md (this file)
```

## License

This project is provided for educational purposes.  You are welcome to fork and modify it.  See individual source files for licence headers if present.
