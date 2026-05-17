# 🪝 HookSpy — Real-time Webhook Relay & Inspector

![HookSpy Dashboard](screenshot.png)

A developer tool to capture, inspect, replay, and diff incoming webhook payloads in real-time. Think RequestBin meets ngrok dashboard.

## What It Does

1. You sign up and create an **endpoint** (e.g. `https://hookspy.dev/hook/abc123`)
2. You give that URL to any service that sends webhooks — Stripe, GitHub, Razorpay, etc.
3. Every request that hits your endpoint is **captured** and shown on a **real-time dashboard**
4. You can **inspect** headers/body, **replay** requests to another URL, **diff** two payloads, and **filter/search** through history

## Architecture

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  React SPA   │◄──►│  FastAPI      │◄──►│  PostgreSQL   │
│  (Frontend)  │    │  (Backend)    │    │  (JSONB store)│
└──────────────┘    └──────┬───────┘    └──────────────┘
                           │
                    ┌──────▼───────┐
                    │    Redis      │
                    │  (Pub/Sub)   │
                    └──────────────┘
```

- **FastAPI** — REST API + SSE streaming + catch-all webhook receiver
- **PostgreSQL** — Stores users, endpoints, captured requests (JSONB for headers/body)
- **Redis** — Pub/Sub for pushing new captures to connected SSE clients in real-time
- **React** — Dashboard with split-pane layout, JSON tree viewer, diff viewer

## Tech Stack

| Layer      | Technology                              |
|------------|-----------------------------------------|
| Backend    | Python 3.11, FastAPI, SQLAlchemy 2.0, Alembic |
| Database   | PostgreSQL 15 with JSONB columns        |
| Cache/PubSub | Redis 7                               |
| Auth       | JWT (access + refresh tokens) via python-jose |
| Frontend   | React 18, React Router, Axios           |
| Deployment | Docker Compose                          |

---

## Prerequisites — Install These First

### 1. Python 3.11+
```bash
# Check if you have it
python3 --version

# If not, install:
# Ubuntu/Debian
sudo apt update && sudo apt install python3.11 python3.11-venv python3-pip

# macOS
brew install python@3.11

# Windows — download from https://www.python.org/downloads/
# IMPORTANT: check "Add Python to PATH" during install
```

### 2. Node.js 18+ and npm
```bash
# Check
node --version
npm --version

# Install:
# Ubuntu/Debian
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# macOS
brew install node

# Windows — download from https://nodejs.org/
```

### 3. PostgreSQL 15
```bash
# Ubuntu/Debian
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql

# macOS
brew install postgresql@15
brew services start postgresql@15

# Windows — download installer from https://www.postgresql.org/download/windows/
```

### 4. Redis 7
```bash
# Ubuntu/Debian
sudo apt install redis-server
sudo systemctl start redis

# macOS
brew install redis
brew services start redis

# Windows — Redis doesn't run natively on Windows.
# Use WSL2 (Windows Subsystem for Linux) and install there,
# OR use Docker (see Docker section below)
```

### 5. Docker & Docker Compose (RECOMMENDED — skips steps 3 & 4)
```bash
# If you use Docker, you DON'T need to install PostgreSQL or Redis separately.
# Docker runs them in containers.

# Install Docker Desktop:
# https://www.docker.com/products/docker-desktop/
# It includes Docker Compose.

# Verify:
docker --version
docker compose version
```

---

## Option A: Run With Docker (EASIEST)

```bash
# 1. Clone the project
git clone <your-repo-url>
cd hookspy

# 2. Start everything (builds + runs backend, frontend, postgres, redis)
docker compose up --build

# 3. Open browser
# Frontend: http://localhost:3000
# Backend API docs: http://localhost:8000/docs

# To stop:
docker compose down

# To stop AND delete all data:
docker compose down -v
```

That's it. Docker handles everything.

---

## Option B: Run Without Docker (Manual Setup)

### Step 1: Create the database

```bash
# Open PostgreSQL shell
sudo -u postgres psql    # Linux
psql postgres            # macOS

# Run these SQL commands:
CREATE USER hookspy_user WITH PASSWORD 'hookspy_pass';
CREATE DATABASE hookspy_db OWNER hookspy_user;
GRANT ALL PRIVILEGES ON DATABASE hookspy_db TO hookspy_user;
\q
```

### Step 2: Set up the backend

```bash
cd backend

# Create a virtual environment (isolated Python packages)
python3 -m venv venv

# Activate it:
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows

# Install all Python packages
pip install -r requirements.txt

# Create a .env file (copy from example)
cp .env.example .env
# Edit .env if your PostgreSQL/Redis settings differ

# Run database migrations (creates tables)
alembic upgrade head

# Start the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API is now at http://localhost:8000
API docs at http://localhost:8000/docs

### Step 3: Set up the frontend

```bash
# Open a NEW terminal
cd frontend

# Install JavaScript packages
npm install

# Start the dev server
npm start
```

The frontend is now at http://localhost:3000

### Step 4: Verify Redis is running

```bash
redis-cli ping
# Should print: PONG
```

---

## How To Use It

1. Open http://localhost:3000
2. Click "Sign Up" — create an account
3. Click "New Endpoint" — you get a unique URL like `http://localhost:8000/hook/abc123`
4. Send a test webhook to it:
   ```bash
   curl -X POST http://localhost:8000/hook/abc123 \
     -H "Content-Type: application/json" \
     -d '{"event": "payment.success", "amount": 4999}'
   ```
5. Watch it appear on your dashboard instantly
6. Click any request to see full headers, body, timing
7. Hit "Replay" to re-send it somewhere
8. Select two requests and click "Diff" to compare them

---

## Project Structure

```
hookspy/
├── docker-compose.yml          # Runs everything with one command
├── README.md                   # You are here
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt        # Python packages
│   ├── .env.example            # Environment variables template
│   ├── alembic.ini             # Database migration config
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       └── 001_initial.py  # Creates all tables
│   └── app/
│       ├── main.py             # FastAPI app entry point
│       ├── core/
│       │   ├── config.py       # Settings from .env
│       │   ├── database.py     # PostgreSQL connection
│       │   ├── redis.py        # Redis connection
│       │   └── security.py     # JWT token creation/verification
│       ├── models/
│       │   ├── user.py         # User table
│       │   ├── endpoint.py     # Endpoint table
│       │   └── capture.py      # Captured request table
│       ├── routers/
│       │   ├── auth.py         # Sign up, login, refresh token
│       │   ├── endpoints.py    # CRUD for webhook endpoints
│       │   ├── captures.py     # List, filter, search captures
│       │   ├── webhook.py      # Catch-all route that captures incoming hooks
│       │   ├── replay.py       # Replay a captured request
│       │   └── sse.py          # Server-Sent Events stream
│       └── services/
│           ├── capture_service.py  # Business logic for captures
│           └── replay_service.py   # HTTP replay logic
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   └── src/
│       ├── index.js
│       ├── App.js              # Routes
│       ├── components/
│       │   ├── Navbar.jsx
│       │   ├── EndpointList.jsx
│       │   ├── CaptureTimeline.jsx
│       │   ├── PayloadViewer.jsx
│       │   ├── DiffViewer.jsx
│       │   ├── ReplayModal.jsx
│       │   └── JsonTree.jsx
│       ├── pages/
│       │   ├── Landing.jsx
│       │   ├── Login.jsx
│       │   ├── Signup.jsx
│       │   ├── Dashboard.jsx
│       │   └── Simulator.jsx
│       ├── hooks/
│       │   ├── useSSE.js       # Server-Sent Events hook
│       │   └── useAuth.js      # Auth context
│       └── utils/
│           ├── api.js          # Axios instance with JWT
│           └── diff.js         # JSON diff utility
│
└── nginx/
    └── nginx.conf              # Reverse proxy config (production)
```
