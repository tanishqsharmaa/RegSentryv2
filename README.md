# 🛡️ RegSentry — Regulatory Change Intelligence Platform

**Automated Detection, Analysis & Alerting for Regulatory Changes**

RegSentry (RICS MVP) is a full-stack application that monitors regulatory sources, detects changes in documents, classifies impact, generates AI-powered summaries, and sends email alerts to stakeholders.

---

## 📑 Table of Contents

- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Getting Started](#-getting-started)
  - [Docker (Recommended)](#option-1--docker-recommended)
  - [Manual Setup](#option-2--manual-setup)
- [Environment Variables](#-environment-variables)
- [Running the Application](#-running-the-application)
- [API Documentation](#-api-documentation)
- [Frontend Pages](#-frontend-pages)
- [Useful Commands](#-useful-commands)
- [Testing](#-testing)

---

## 🧱 Tech Stack

| Layer      | Technology                                       |
| ---------- | ------------------------------------------------ |
| **Frontend** | Next.js 16, React 19, TypeScript, Tailwind CSS 4 |
| **Backend**  | FastAPI 0.115, Python 3.11+, Uvicorn              |
| **Database** | PostgreSQL 16, SQLAlchemy 2 (async), Alembic      |
| **AI / NLP** | OpenAI (GPT-4o-mini), Sentence-Transformers, scikit-learn |
| **Email**    | Resend                                            |
| **DevOps**   | Docker, Docker Compose                            |

---

## 📁 Project Structure

```
RICS MVP/
├── docker-compose.yml          # Orchestrates all services
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env.example            # Template for backend env vars
│   └── app/
│       ├── main.py             # FastAPI entry point
│       ├── api/                # Route handlers
│       │   ├── auth.py         # /api/auth — signup, login, me
│       │   ├── documents.py    # /api/documents — upload & manage
│       │   ├── sources.py      # /api/sources — regulatory sources
│       │   ├── recipients.py   # /api/recipients — alert recipients
│       │   ├── changes.py      # /api/changes — detected changes
│       │   ├── audit.py        # /api/audit — audit logs
│       │   └── subscription.py # /api/subscription — plans & billing
│       ├── core/               # Config, security, dependencies
│       ├── db/                 # Database models & session
│       ├── services/           # Business logic
│       │   ├── classifier.py   # Impact classification (NLP/ML)
│       │   ├── diff_engine.py  # Text diff & change detection
│       │   ├── ingestion.py    # Document parsing (PDF, DOCX)
│       │   ├── notifier.py     # Email alert delivery
│       │   ├── scheduler.py    # Background polling scheduler
│       │   ├── segmentation.py # Document section splitting
│       │   ├── summarizer.py   # AI-powered change summaries
│       │   └── versioning.py   # Document version tracking
│       └── templates/          # Email HTML templates
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── .env.local              # Frontend env vars
│   └── src/app/
│       ├── page.tsx            # Landing page
│       ├── login/              # Login page
│       ├── signup/             # Signup page
│       ├── dashboard/          # Main dashboard
│       ├── pricing/            # Pricing page
│       └── about/              # About page
```

---

## ✅ Prerequisites

- **Docker & Docker Compose** (for containerised setup), _or_
- **Python 3.11+** and **Node.js 18+** (for manual setup)
- **PostgreSQL 16** (if running without Docker)

---

## 🚀 Getting Started

### Option 1 — Docker (Recommended)

```bash
# Clone the repo
git clone <repo-url> && cd "RICS MVP"

# Start all services (DB + Backend + Frontend)
docker-compose up --build
```

Services will be available at:

| Service    | URL                                                 |
| ---------- | --------------------------------------------------- |
| Frontend   | [http://localhost:3000](http://localhost:3000)       |
| Backend API| [http://localhost:8000](http://localhost:8000)       |
| API Docs (Swagger) | [http://localhost:8000/docs](http://localhost:8000/docs) |
| API Docs (ReDoc)   | [http://localhost:8000/redoc](http://localhost:8000/redoc) |
| Health Check       | [http://localhost:8000/health](http://localhost:8000/health) |

---

### Option 2 — Manual Setup

#### 1. Database

```bash
# Create the PostgreSQL database
createdb regsentry
```

#### 2. Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate
# Activate (macOS/Linux)
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment variables
cp .env.example .env
# Edit .env with your values (see Environment Variables below)

# Run the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 3. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Set the API URL
# Create .env.local with:
# NEXT_PUBLIC_API_URL=http://localhost:8000

# Run the dev server
npm run dev
```

---

## 🔐 Environment Variables

### Backend (`backend/.env`)

| Variable              | Description                              | Default / Example                                         |
| --------------------- | ---------------------------------------- | --------------------------------------------------------- |
| `DATABASE_URL`        | Async PostgreSQL connection string       | `postgresql+asyncpg://postgres:postgres@localhost:5432/regsentry` |
| `DATABASE_URL_SYNC`   | Sync PostgreSQL connection string        | `postgresql://postgres:postgres@localhost:5432/regsentry`  |
| `SECRET_KEY`          | JWT signing secret (**change in prod!**) | `your-super-secret-key-change-me-in-production`           |
| `OPENAI_API_KEY`      | OpenAI API key _(optional)_              | `sk-...`                                                  |
| `OPENAI_MODEL`        | OpenAI model to use                      | `gpt-4o-mini`                                             |
| `RESEND_API_KEY`      | Resend email API key _(optional)_        | `re_...`                                                  |
| `FROM_EMAIL`          | Sender email address                     | `RegSentry <alerts@regsentry.com>`                        |
| `FRONTEND_URL`        | Frontend origin for CORS & email links   | `http://localhost:3000`                                   |
| `TRIAL_DAYS`          | Number of free trial days                | `30`                                                      |
| `POLL_INTERVAL_HOURS` | How often the scheduler polls sources    | `24`                                                      |
| `DEBUG`               | Enable debug mode                        | `true`                                                    |

### Frontend (`frontend/.env.local`)

| Variable              | Description              | Default                     |
| --------------------- | ------------------------ | --------------------------- |
| `NEXT_PUBLIC_API_URL`  | Backend API base URL     | `http://localhost:8000`     |

---

## ▶️ Running the Application

### Development

```bash
# ── Docker (all services) ──────────────────────
docker-compose up --build

# ── Backend only ───────────────────────────────
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# ── Frontend only ──────────────────────────────
cd frontend
npm run dev
```

### Production Build (Frontend)

```bash
cd frontend
npm run build
npm run start
```

---

## 📖 API Documentation

Once the backend is running, interactive docs are available at:

- **Swagger UI** → [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc** → [http://localhost:8000/redoc](http://localhost:8000/redoc)

### API Routers

| Route Prefix         | File                      | Description                                |
| -------------------- | ------------------------- | ------------------------------------------ |
| `/api/auth`          | `api/auth.py`             | User signup, login, profile                |
| `/api/documents`     | `api/documents.py`        | Upload, list, manage regulatory documents  |
| `/api/sources`       | `api/sources.py`          | Add & manage regulatory source URLs        |
| `/api/recipients`    | `api/recipients.py`       | Manage email alert recipients              |
| `/api/changes`       | `api/changes.py`          | View detected regulatory changes           |
| `/api/audit`         | `api/audit.py`            | Audit log endpoints                        |
| `/api/subscription`  | `api/subscription.py`     | Subscription plans & billing               |

---

## 🌐 Frontend Pages

| Path          | Description                          |
| ------------- | ------------------------------------ |
| `/`           | Landing / home page                  |
| `/login`      | User login                           |
| `/signup`     | User registration                    |
| `/dashboard`  | Main application dashboard           |
| `/pricing`    | Pricing plans                        |
| `/about`      | About the platform                   |

---

## 🛠️ Useful Commands

```bash
# ── Docker ─────────────────────────────────────
docker-compose up --build          # Start all services
docker-compose up -d               # Start in detached mode
docker-compose down                # Stop all services
docker-compose down -v             # Stop & remove volumes (resets DB)
docker-compose logs -f backend     # Tail backend logs
docker-compose logs -f frontend    # Tail frontend logs

# ── Backend ────────────────────────────────────
cd backend
pip install -r requirements.txt    # Install Python dependencies
uvicorn app.main:app --reload      # Start dev server (port 8000)
python seed_demo.py                # Seed demo data
python seed_documents.py           # Seed sample documents
python generate_docs.py            # Generate API documentation

# ── Frontend ───────────────────────────────────
cd frontend
npm install                        # Install Node dependencies
npm run dev                        # Start dev server (port 3000)
npm run build                      # Build for production
npm run start                      # Start production server
npm run lint                       # Run ESLint

# ── Database ───────────────────────────────────
createdb regsentry                 # Create PostgreSQL database
dropdb regsentry                   # Drop database (⚠️ destructive)

# ── Testing ────────────────────────────────────
cd backend
pytest                             # Run all backend tests
pytest -v                          # Verbose output
pytest --asyncio-mode=auto         # Run async tests
```

---

## 🧪 Testing

### Backend

```bash
cd backend
pytest                    # Run test suite
pytest -v                 # Verbose mode
pytest -x                 # Stop on first failure
pytest --cov=app          # With coverage report
```

### Frontend

```bash
cd frontend
npm run lint              # Lint check
npm run build             # Type-check + build validation
```

---

## 📜 License

This project is proprietary. All rights reserved.
