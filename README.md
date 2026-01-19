# Agentic AI Course Builder

This project uses multiple AI agents working together to automatically create educational courses. Think of it as having a team of specialists - one for planning, one for writing content, one for creating exercises, and one for quality review.

## Getting Started

### Quick Setup (Recommended)
If you just want to try it out without dealing with database setup:

```bash
cd backend
pip install fastapi uvicorn jinja2 python-dotenv pydantic requests beautifulsoup4 openai
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Then open http://localhost:8000/test in your browser.

### Full Setup (With Database)
For the complete experience with data persistence:

```bash
# Start the database first
docker-compose up -d

# Install everything (warning: this might be tricky on Windows)
cd backend
pip install -r requirements.txt

# Run the full version
python -m uvicorn main_simple:app --host 127.0.0.1 --port 8002 --reload
```

### What You Can Access
- Main course builder: `http://localhost:8000/test`
- Template approval page: `http://localhost:8000/approval-interface`
- Final course review: `http://localhost:8000/course-review-interface`

## Current Issues (Being Honest Here)

### Installation Problems
The biggest headache right now is that some Python packages need Rust to compile, which fails on most Windows machines. I've been working around this by offering a simpler version that skips the problematic dependencies.

### What's Not Working Yet
- You need an OpenAI API key for the agents to work (add it to a `.env` file)
- Web scraping sometimes fails to install, so context gathering is limited
- The approval system currently just stores stuff in memory instead of the database
- PostgreSQL connection can be finicky if Docker isn't set up right
- Database tables don't always create themselves on first run

## What's Actually Working

### Done
- The multi-agent system is up and running (supervisor coordinates everything)
- Web interface for creating and reviewing courses
- Template approval workflow where you can modify the course structure
- Basic course organization with chapters, units, labs, and exercises
- REST API endpoints for everything

### Still Working On
- Making installation less painful (especially on Windows)
- Getting the database to work reliably
- Better error handling when API calls fail
- Making the agents communicate better with each other
- Improving the quality of generated content

### Known Issues
- Error handling is pretty basic right now
- No user accounts or login system
- Complex courses sometimes don't generate completely

## Setup Your Environment

Create a `.env` file in the backend folder:
```
OPENAI_API_KEY=your_actual_api_key_here
SCRAPING_ENABLED=true
MAX_SCRAPING_RESULTS=5
DATABASE_URL=postgresql://admin:password123@localhost:5432/course_builder
```

## What's Next
I'm focusing on fixing the Rust dependency mess first, then getting the database integration solid. After that, better error handling and making the agents work together more smoothly. The UI definitely needs work too, but functionality comes first.