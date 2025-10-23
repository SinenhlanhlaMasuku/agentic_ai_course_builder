from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from models.course_models import CourseRequest, UserApprovalRequest
from agents.supervisor_agent import SupervisorAgent
import os

# Create templates configuration
templates = Jinja2Templates(directory="templates")

app = FastAPI(
    title="Agentic AI Course Builder",
    description="Multi-agent system for automated course creation",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize supervisor
supervisor = SupervisorAgent()

# Database connection removed for now - using in-memory storage

@app.post("/course")
async def create_course(request: CourseRequest):
    """
    Start course creation workflow
    """
    try:
        result = supervisor.handle_request(
            request.title, 
            request.level, 
            request.duration_months
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/test", response_class=HTMLResponse)
async def test_interface(request: Request):
    """Serve the test interface"""
    return templates.TemplateResponse("test_interface.html", {"request": request})

@app.get("/approval-interface", response_class=HTMLResponse)
async def approval_interface(request: Request):
    """Serve the approval interface"""
    return templates.TemplateResponse("approval_interface.html", {"request": request})

@app.get("/approval/{approval_id}")
async def get_approval_details(approval_id: str):
    """
    Get pending approval details for user review
    """
    try:
        result = supervisor.get_pending_approval(approval_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/approve-course/{approval_id}")
async def approve_course(approval_id: str, approval_request: UserApprovalRequest):
    """
    Handle user approval/modification of course template
    """
    try:
        result = supervisor.handle_user_approval(approval_id, approval_request)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "Agentic AI Course Builder API - Multi-Agent System"}

@app.get("/course-status/{course_id}")
async def get_course_status(course_id: str):
    """
    Get status of course generation
    """
    try:
        result = supervisor.get_course_status(course_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/course-review/{course_id}")
async def get_course_for_review(course_id: str):
    """
    Get complete course for final review
    """
    try:
        result = supervisor.get_course_for_review(course_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/course-final-approval/{course_id}")
async def final_course_approval(course_id: str, approval_data: dict):
    """
    Handle final course approval and save to database
    """
    try:
        result = supervisor.handle_final_approval(course_id, approval_data)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/course-download/{course_id}")
async def download_course(course_id: str):
    """
    Download finalized course content
    """
    try:
        result = supervisor.get_downloadable_course(course_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/course-review-interface", response_class=HTMLResponse)
async def course_review_interface(request: Request):
    """Serve the course review interface"""
    return templates.TemplateResponse("course_review.html", {"request": request})

@app.get("/health")
async def health_check():
    return {"status": "healthy", "agents_ready": True}