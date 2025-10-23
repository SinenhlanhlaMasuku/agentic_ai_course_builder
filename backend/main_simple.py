from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from models.course_models import CourseRequest, UserApprovalRequest, ApprovalResponse
from agents.supervisor_agent import SupervisorAgent
from database import db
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

@app.on_event("startup")
async def startup_event():
    """Initialize database connection on startup"""
    await db.connect()

@app.on_event("shutdown")
async def shutdown_event():
    """Close database connection on shutdown"""
    await db.disconnect()

@app.get("/")
async def root():
    return {"message": "Agentic AI Course Builder API - Database Connected!"}

@app.get("/test", response_class=HTMLResponse)
async def test_interface(request: Request):
    """Serve the test interface"""
    return templates.TemplateResponse("test_interface.html", {"request": request})

@app.post("/course")
async def create_course(request: CourseRequest):
    """
    Start multi-agent course creation workflow:
    User Request → Supervisor → Planner + Context Agents → Scraping → Template
    """
    try:
        # Trigger the multi-agent workflow
        result = supervisor.handle_request(
            request.title, 
            request.level, 
            request.duration_months
        )
        
        # The supervisor handles approval storage in memory
        # No need to store in database for approvals
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/course-status/{course_id}")
async def get_course_status(course_id: str):
    """Get course status from database"""
    try:
        course = await db.get_course(course_id)
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")
        return course
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/courses")
async def get_all_courses():
    """Get all courses summary"""
    try:
        courses = await db.get_all_courses()
        return {"courses": courses}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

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
        # Get from supervisor (in-memory storage)
        result = supervisor.get_pending_approval(approval_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except HTTPException:
        raise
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

@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "connected", "agents_ready": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8002)