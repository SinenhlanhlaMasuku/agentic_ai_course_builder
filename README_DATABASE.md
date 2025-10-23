# Database Setup Guide

## Quick Start with Docker

### 1. Start PostgreSQL
```bash
# From project root directory
docker-compose up -d

# Check if container is running
docker ps
```

### 2. Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Start the API
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Test the Interface
Open: http://localhost:8000/test

## DBeaver Connection Setup

### Connection Details:
- **Host**: localhost
- **Port**: 5432
- **Database**: course_builder
- **Username**: admin
- **Password**: password123

### Steps:
1. Open DBeaver
2. Click "New Database Connection"
3. Select "PostgreSQL"
4. Enter the connection details above
5. Test connection and save

## Database Schema

### Tables:
- **courses**: Main course information
- **course_approvals**: Pending course approvals
- **chapters**: Course chapters with content
- **exercises**: Chapter exercises with solutions

### Sample Queries:
```sql
-- View all courses
SELECT * FROM courses;

-- View course with chapters
SELECT c.title, ch.title as chapter_title, ch.content 
FROM courses c 
JOIN chapters ch ON c.id = ch.course_id 
WHERE c.id = 'your-course-id';

-- View exercises for a chapter
SELECT * FROM exercises WHERE chapter_id = 'your-chapter-id';
```

## API Endpoints

- `POST /course` - Create new course
- `GET /course-status/{id}` - Get course details
- `GET /courses` - List all courses
- `GET /test` - Test interface

## Troubleshooting

### Database Connection Issues:
```bash
# Check if PostgreSQL is running
docker logs course_builder_db

# Restart database
docker-compose restart postgres
```

### Reset Database:
```bash
# Stop and remove containers
docker-compose down -v

# Start fresh
docker-compose up -d
```