# Blake Recruiting Platform - Setup Guide

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Python 3.11+ (for local development)
- Node.js 18+ (for local development)
- PostgreSQL 14+ (if not using Docker)
- Redis 7+ (if not using Docker)

### Using Docker (Recommended)

1. **Clone and navigate to project**
   ```bash
   cd BlakeRecruitingJob
   ```

2. **Set up environment variables**
   ```bash
   cp backend/.env.example backend/.env
   # Edit backend/.env with your credentials
   ```

3. **Start all services**
   ```bash
   docker-compose up --build
   ```

4. **Run database migrations**
   ```bash
   docker-compose exec backend alembic upgrade head
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Local Development Setup

#### Backend

1. **Create virtual environment**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**
   ```bash
   playwright install chromium
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start Redis** (if not using Docker)
   ```bash
   redis-server
   ```

7. **Start Celery worker** (in separate terminal)
   ```bash
   celery -A app.celery_app worker --loglevel=info
   ```

8. **Start API server**
   ```bash
   uvicorn app.main:app --reload
   ```

#### Frontend

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env.local
   # Edit .env.local if needed (defaults should work)
   ```

4. **Start development server**
   ```bash
   npm run dev
   ```

## Environment Variables

### Backend (.env)

Required:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `FROM_EMAIL` - Email service credentials
- `OPENAI_API_KEY` - OpenAI API key for contact extraction
- `SECRET_KEY` - Secret key for security

Optional:
- `HUNTER_IO_API_KEY` - Hunter.io API key (free tier: 25 searches/month)
- `LINKEDIN_EMAIL`, `LINKEDIN_PASSWORD` - For LinkedIn scraping

### Frontend (.env.local)

- `VITE_API_URL` - Backend API URL (default: http://localhost:8000/api/v1)

## First Steps

1. **Start a search**
   - Navigate to http://localhost:3000/discover
   - Enter keywords: "Physician Assistant, Nurse Practitioner"
   - Click "Start Search"

2. **Review leads**
   - Go to Dashboard
   - Review discovered leads
   - Approve or skip leads

3. **Send emails**
   - Approve leads with contacts
   - Send outreach emails

4. **View analytics**
   - Check Analytics page for performance metrics

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify database exists: `createdb blake_recruiting`

### Redis Connection Issues
- Ensure Redis is running
- Check REDIS_URL in .env
- Test connection: `redis-cli ping`

### Playwright Issues
- Install browsers: `playwright install chromium`
- On Linux, may need: `playwright install-deps chromium`

### Celery Not Processing Tasks
- Ensure Redis is running
- Check Celery worker logs
- Verify CELERY_BROKER_URL in .env

## Cost Optimization

This implementation uses:
- **Free scraping** for job boards (no paid APIs)
- **Hunter.io free tier** (25 searches/month)
- **No Clearbit** (deferred to Phase 2)

Monthly API costs: **$0-50** (vs $650+ with paid APIs)

