from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class CourseRequest(BaseModel):
    title: str
    level: str  # "beginner" | "intermediate" | "advanced" 
    duration_months: int

class Chapter(BaseModel):
    title: str
    description: str
    units: List[str]
    labs: List[str]
    exercises: List[str]

class CourseTemplate(BaseModel):
    title: str
    level: str
    duration_months: int
    chapters: List[Chapter]
    total_weeks: int
    estimated_hours_per_week: int

class ChapterModification(BaseModel):
    chapter_index: int
    title: Optional[str] = None
    description: Optional[str] = None
    units: Optional[List[str]] = None
    labs: Optional[List[str]] = None
    exercises: Optional[List[str]] = None
    action: str = "modify"  # "modify", "delete", "add"

class CourseModification(BaseModel):
    title: Optional[str] = None
    level: Optional[str] = None
    duration_months: Optional[int] = None
    chapter_modifications: Optional[List[ChapterModification]] = None
    new_chapters: Optional[List[Chapter]] = None

class UserApprovalRequest(BaseModel):
    approved: bool
    modifications: Optional[CourseModification] = None
    feedback: Optional[str] = None

class ApprovalResponse(BaseModel):
    approval_id: str
    template: CourseTemplate
    status: str
    message: str
    next_steps: str