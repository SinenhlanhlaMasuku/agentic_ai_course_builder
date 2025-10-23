import asyncpg
import os
from typing import Optional, Dict, Any, List
import json
import uuid
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
        self.database_url = os.getenv("DATABASE_URL", "postgresql://admin:password123@localhost:5432/course_builder")
    
    async def connect(self):
        """Initialize database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(self.database_url, min_size=1, max_size=10)
            print("✅ Database connected successfully")
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            raise
    
    async def disconnect(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
    
    async def create_course_approval(self, course_data: Dict[str, Any]) -> str:
        """Create a course approval record"""
        approval_id = str(uuid.uuid4())
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO course_approvals (id, course_data) VALUES ($1, $2)",
                approval_id, json.dumps(course_data)
            )
        return approval_id
    
    async def get_course_approval(self, approval_id: str) -> Optional[Dict[str, Any]]:
        """Get course approval by ID"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM course_approvals WHERE id = $1", approval_id
            )
            if row:
                return {
                    "id": str(row["id"]),
                    "course_data": row["course_data"],
                    "status": row["status"],
                    "created_at": row["created_at"].isoformat()
                }
        return None
    
    async def create_course(self, title: str, level: str, duration_months: int) -> str:
        """Create a new course"""
        course_id = str(uuid.uuid4())
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO courses (id, title, level, duration_months, status) VALUES ($1, $2, $3, $4, $5)",
                course_id, title, level, duration_months, "generating"
            )
        return course_id
    
    async def update_course_status(self, course_id: str, status: str):
        """Update course status"""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE courses SET status = $1, updated_at = CURRENT_TIMESTAMP WHERE id = $2",
                status, course_id
            )
    
    async def get_course(self, course_id: str) -> Optional[Dict[str, Any]]:
        """Get course with chapters and exercises"""
        async with self.pool.acquire() as conn:
            # Get course info
            course_row = await conn.fetchrow("SELECT * FROM courses WHERE id = $1", course_id)
            if not course_row:
                return None
            
            # Get chapters
            chapters_rows = await conn.fetch(
                "SELECT * FROM chapters WHERE course_id = $1 ORDER BY chapter_order", course_id
            )
            
            chapters = []
            for chapter_row in chapters_rows:
                # Get exercises for this chapter
                exercises_rows = await conn.fetch(
                    "SELECT * FROM exercises WHERE chapter_id = $1 ORDER BY exercise_order", 
                    chapter_row["id"]
                )
                
                exercises = [
                    {
                        "id": str(ex["id"]),
                        "title": ex["title"],
                        "content": ex["content"],
                        "solution": ex["solution"],
                        "order": ex["exercise_order"]
                    }
                    for ex in exercises_rows
                ]
                
                chapters.append({
                    "id": str(chapter_row["id"]),
                    "title": chapter_row["title"],
                    "content": chapter_row["content"],
                    "order": chapter_row["chapter_order"],
                    "exercises": exercises
                })
            
            return {
                "id": str(course_row["id"]),
                "title": course_row["title"],
                "level": course_row["level"],
                "duration_months": course_row["duration_months"],
                "status": course_row["status"],
                "created_at": course_row["created_at"].isoformat(),
                "updated_at": course_row["updated_at"].isoformat(),
                "chapters": chapters
            }
    
    async def add_chapter(self, course_id: str, title: str, content: str, order: int) -> str:
        """Add a chapter to a course"""
        chapter_id = str(uuid.uuid4())
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO chapters (id, course_id, title, content, chapter_order) VALUES ($1, $2, $3, $4, $5)",
                chapter_id, course_id, title, content, order
            )
        return chapter_id
    
    async def add_exercise(self, chapter_id: str, title: str, content: str, solution: str, order: int) -> str:
        """Add an exercise to a chapter"""
        exercise_id = str(uuid.uuid4())
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO exercises (id, chapter_id, title, content, solution, exercise_order) VALUES ($1, $2, $3, $4, $5, $6)",
                exercise_id, chapter_id, title, content, solution, order
            )
        return exercise_id
    
    async def get_all_courses(self) -> List[Dict[str, Any]]:
        """Get all courses summary"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("SELECT * FROM courses ORDER BY created_at DESC")
            return [
                {
                    "id": str(row["id"]),
                    "title": row["title"],
                    "level": row["level"],
                    "duration_months": row["duration_months"],
                    "status": row["status"],
                    "created_at": row["created_at"].isoformat()
                }
                for row in rows
            ]

# Global database instance
db = DatabaseManager()