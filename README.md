# Blake Recruiting Platform

> Automated lead discovery and outreach platform for PA/NP recruiting

## Overview

Blake Recruiting Platform is a full-stack software solution that automatically identifies private practices, PE-funded healthcare companies, and physician-owners aggressively hiring Physician Assistants (PAs) and Nurse Practitioners (NPs). The platform extracts hiring lead contact information and sends personalized outreach emails.

## Key Features

- 🔍 **Automated Lead Discovery** - Search job boards and practice websites for direct employer postings
- 🎯 **Smart Filtering** - Exclude recruiter/agency postings, target private practices only
- 📊 **Intelligent Ranking** - Score leads by urgency, compensation, volume, and expansion signals
- 👤 **Contact Extraction** - Identify and verify physician-owners, practice managers, and administrators
- ✉️ **Automated Outreach** - Send personalized emails using Blake's template
- 📈 **Dashboard & Analytics** - Review leads, track emails, measure conversion rates

## Tech Stack

### Backend
- **Python 3.11+** - Core application logic
- **FastAPI** - REST API framework
- **PostgreSQL** - Primary database
- **Redis** - Caching and job queue
- **Celery** - Background task processing
- **Playwright** - Browser automation for scraping
- **BeautifulSoup4** - HTML parsing
- **OpenAI API** - AI-powered contact extraction

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **shadcn/ui** - Component library
- **Recharts** - Analytics visualization
- **React Query** - Data fetching

## Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Redis 7+
- Docker (optional)

### Backend Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your credentials

# Run database migrations
alembic upgrade head

# Start Redis
redis-server

# Start Celery worker
celery -A app.celery worker --loglevel=info

# Start API server
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set environment variables
cp .env.example .env.local
# Edit .env.local with API endpoint

# Start development server
npm run dev
```

### Docker Setup

```bash
# Build and run all services
docker-compose up --build

# Access application at http://localhost:3000
```

## Cost Optimization

Phase 1 uses cost-optimized approach:
- **Free scraping** for job boards (Indeed, ZipRecruiter, LinkedIn) - No API costs
- **Hunter.io free tier** (25 searches/month) for email verification
- **Deferred Clearbit** to Phase 2 if needed
- **Monthly savings: ~$650/month**

## API Documentation

Full API documentation available at: `http://localhost:8000/docs`

### Key Endpoints

- `POST /api/search` - Start lead discovery search
- `GET /api/leads` - List all leads with filters
- `GET /api/leads/{id}` - Get lead details
- `POST /api/leads/{id}/approve` - Approve lead for outreach
- `POST /api/leads/{id}/skip` - Skip lead
- `POST /api/email/send` - Send outreach email
- `GET /api/analytics` - Get performance metrics

## License

Proprietary - All rights reserved

---

**Version:** 1.0.0  
**Last Updated:** December 2025

