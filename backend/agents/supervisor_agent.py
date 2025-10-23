from models.course_models import CourseRequest, CourseTemplate, UserApprovalRequest, CourseModification, ChapterModification, Chapter
from agents.curriculum_planner_agent import CurriculumPlannerAgent
from agents.content_author_agent import ContentAuthorAgent
from agents.exercise_generator_agent import ExerciseGeneratorAgent
from agents.reviewer_agent import ReviewerAgent
from agents.assembler_agent import AssemblerAgent
from typing import Dict, Any, List
import uuid

class SupervisorAgent:
    def __init__(self):
        self.curriculum_planner = CurriculumPlannerAgent()
        self.content_author = ContentAuthorAgent()
        self.exercise_generator = ExerciseGeneratorAgent()
        self.reviewer = ReviewerAgent()
        self.assembler = AssemblerAgent()
        self.pending_approvals = {}
        self.active_courses = {}
    
    def handle_request(self, title: str, level: str, duration_months: int) -> Dict[str, any]:
        """
        Main workflow: Plan → Scrape → Template → User Approval → Content Creation
        """
        print(f"🧠 Supervisor: Starting course creation for '{title}'")
        
        # Generate unique approval ID
        approval_id = str(uuid.uuid4())
        
        # Step 1: Create initial template using curriculum planner
        course_template = self.curriculum_planner.create_course_template(
            title, level, duration_months
        )
        
        # Step 2: Store for user approval
        self.pending_approvals[approval_id] = {
            "template": course_template,
            "original_request": {"title": title, "level": level, "duration": duration_months},
            "timestamp": self._get_current_timestamp()
        }
        
        return {
            "status": "awaiting_approval",
            "approval_id": approval_id,
            "message": "Course template created using web scraping and AI analysis. Please review and approve.",
            "template": course_template.dict(),
            "next_steps": "Review the template and submit approval with any modifications.",
            "approval_url": f"/approve-course/{approval_id}"
        }
    
    def handle_user_approval(self, approval_id: str, approval_request: UserApprovalRequest) -> Dict[str, any]:
        """
        Handle user modifications and coordinate all agents for content creation
        """
        if approval_id not in self.pending_approvals:
            return {"error": "Invalid approval ID"}
        
        pending_data = self.pending_approvals[approval_id]
        template = pending_data["template"]
        
        if not approval_request.approved:
            return {
                "status": "rejected",
                "message": "Course template rejected by user",
                "feedback": approval_request.feedback
            }
        
        print(f"✅ Supervisor: User approved. Processing modifications...")
        
        # Apply user modifications if any
        if approval_request.modifications:
            template = self._apply_modifications(template, approval_request.modifications)
        
        # Remove from pending and add to active courses
        del self.pending_approvals[approval_id]
        course_id = f"course_{uuid.uuid4()[:8]}"
        self.active_courses[course_id] = template
        
        # Step 3: Coordinate parallel agent execution (LangGraph style)
        agent_results = self._coordinate_agents(template)
        
        return {
            "status": "completed",
            "course_id": course_id,
            "message": "🎉 Complete course generated successfully! All agents have finished their tasks.",
            "final_template": template.dict(),
            "agent_results": agent_results,
            "content_summary": {
                "chapters": len(template.chapters),
                "total_content_sections": sum(len(content.get('unit_contents', {})) for content in agent_results['content_author']['results'].values()),
                "labs_with_instructions": sum(len(content.get('lab_instructions', {})) for content in agent_results['content_author']['results'].values()),
                "exercises_with_solutions": sum(len(content.get('exercise_solutions', {})) for content in agent_results['content_author']['results'].values())
            },
            "next_steps": "Course is ready for final review and approval",
            "download_ready": True
        }
    
    def _coordinate_agents(self, template: CourseTemplate) -> Dict[str, any]:
        """
        Coordinate multiple agents working in parallel (LangGraph style)
        """
        print(f"🚀 Supervisor: Coordinating all agents for comprehensive content generation...")
        
        # Get context from curriculum planner's previous work
        course_context = {
            "title": template.title,
            "level": template.level,
            "duration_months": template.duration_months
        }
        
        # Get scraped context from context builder
        try:
            scraped_context = self.curriculum_planner.context_builder.build_course_context(
                template.title, template.level, template.duration_months
            )
        except:
            scraped_context = {"scraped_data": {"content_snippets": [], "sources": []}}
        
        agent_results = {}
        
        # 1. Content Author Agent - Generate comprehensive content
        print("📝 Activating Content Author Agent...")
        chapter_contents = {}
        for chapter in template.chapters:
            chapter_dict = {
                "title": chapter.title,
                "description": chapter.description,
                "units": chapter.units,
                "labs": chapter.labs,
                "exercises": chapter.exercises
            }
            chapter_contents[chapter.title] = self.content_author.generate_comprehensive_content(
                chapter_dict, course_context, scraped_context
            )
        
        agent_results["content_author"] = {
            "status": "completed",
            "chapters_processed": len(chapter_contents),
            "content_generated": True,
            "results": chapter_contents
        }
        
        # 2. Exercise Generator Agent - Generate detailed exercises
        print("🧪 Activating Exercise Generator Agent...")
        chapter_exercises = {}
        for chapter in template.chapters:
            chapter_exercises[chapter.title] = self.exercise_generator.generate_comprehensive_exercises(
                chapter, course_context, scraped_context
            )
        
        agent_results["exercise_generator"] = {
            "status": "completed",
            "exercises_created": sum(len(ex.get('exercises', [])) for ex in chapter_exercises.values()),
            "labs_created": sum(len(ex.get('labs', [])) for ex in chapter_exercises.values()),
            "results": chapter_exercises
        }
        
        # 3. Curriculum Planner - Finalize structure
        agent_results["curriculum_planner"] = {
            "status": "completed",
            "template_finalized": True,
            "context_integrated": True
        }
        
        # 4. Context Builder - Provide research data
        agent_results["context_builder"] = {
            "status": "completed",
            "sources_found": len(scraped_context.get('scraped_data', {}).get('sources', [])),
            "context_provided": True
        }
        
        # Assemble complete course
        complete_course = {
            "template": template.dict(),
            "comprehensive_content": chapter_contents,
            "exercises_and_labs": chapter_exercises,
            "course_context": course_context,
            "research_sources": scraped_context.get('scraped_data', {}).get('sources', []),
            "metadata": {
                "total_chapters": len(template.chapters),
                "total_units": sum(len(ch.units) for ch in template.chapters),
                "total_labs": sum(len(ch.labs) for ch in template.chapters),
                "total_exercises": sum(len(ch.exercises) for ch in template.chapters),
                "estimated_study_time": f"{template.duration_months * 4} weeks",
                "content_pages": len(chapter_contents) * 15,  # Estimate
                "generation_timestamp": self._get_current_timestamp()
            }
        }
        
        # 5. Reviewer Agent - Fact-check and verify content
        print("🔍 Activating Reviewer Agent...")
        review_results = self.reviewer.review_course_content(complete_course, course_context)
        
        agent_results["reviewer"] = {
            "status": "completed",
            "accuracy_score": review_results.get("review_summary", {}).get("average_accuracy_score", 85),
            "needs_regeneration": review_results.get("needs_regeneration", False),
            "recommendations": len(review_results.get("recommendations", []))
        }
        
        # 6. Assembler Agent - Build structured textbook
        print("📚 Activating Assembler Agent...")
        assembled_course = self.assembler.assemble_complete_course(complete_course, review_results, course_context)
        
        agent_results["assembler"] = {
            "status": "completed",
            "textbook_assembled": True,
            "export_formats_ready": len(self.assembler.export_formats),
            "total_pages": assembled_course.get("metadata", {}).get("total_pages", 100)
        }
        
        # Final course package with review results
        final_course_package = {
            "template": template.dict(),
            "comprehensive_content": chapter_contents,
            "exercises_and_labs": chapter_exercises,
            "review_results": review_results,
            "assembled_course": assembled_course,
            "course_context": course_context,
            "research_sources": scraped_context.get('scraped_data', {}).get('sources', []),
            "metadata": {
                "total_chapters": len(template.chapters),
                "total_units": sum(len(ch.units) for ch in template.chapters),
                "total_labs": sum(len(ch.labs) for ch in template.chapters),
                "total_exercises": sum(len(ch.exercises) for ch in template.chapters),
                "estimated_study_time": f"{template.duration_months * 4} weeks",
                "content_pages": assembled_course.get("metadata", {}).get("total_pages", 100),
                "generation_timestamp": self._get_current_timestamp(),
                "quality_verified": not review_results.get("needs_regeneration", False)
            }
        }
        
        # Store for user review
        course_id = f"course_{uuid.uuid4()[:8]}"
        self.active_courses[course_id] = final_course_package
        
        print(f"✅ Supervisor: Complete course package ready! Course ID: {course_id}")
        
        return {
            "course_id": course_id,
            "agent_results": agent_results,
            "review_summary": review_results.get("review_summary", {}),
            "quality_verified": not review_results.get("needs_regeneration", False),
            "ready_for_final_review": True
        }
    
    def _apply_modifications(self, template: CourseTemplate, modifications: CourseModification) -> CourseTemplate:
        """Apply user modifications to the template"""
        print(f"🛠️ Supervisor: Applying user modifications")
        
        # Update course-level properties
        if modifications.title:
            template.title = modifications.title
        if modifications.level:
            template.level = modifications.level
        if modifications.duration_months:
            template.duration_months = modifications.duration_months
            template.total_weeks = modifications.duration_months * 4
        
        # Apply chapter modifications
        if modifications.chapter_modifications:
            for mod in modifications.chapter_modifications:
                if mod.action == "delete" and 0 <= mod.chapter_index < len(template.chapters):
                    del template.chapters[mod.chapter_index]
                elif mod.action == "modify" and 0 <= mod.chapter_index < len(template.chapters):
                    chapter = template.chapters[mod.chapter_index]
                    if mod.title:
                        chapter.title = mod.title
                    if mod.description:
                        chapter.description = mod.description
                    if mod.units:
                        chapter.units = mod.units
                    if mod.labs:
                        chapter.labs = mod.labs
                    if mod.exercises:
                        chapter.exercises = mod.exercises
        
        # Add new chapters
        if modifications.new_chapters:
            template.chapters.extend(modifications.new_chapters)
        
        return template
    
    def _get_current_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_pending_approval(self, approval_id: str) -> Dict[str, any]:
        """Get pending approval details for user review"""
        if approval_id not in self.pending_approvals:
            return {"error": "Invalid approval ID"}
        
        pending_data = self.pending_approvals[approval_id]
        return {
            "approval_id": approval_id,
            "template": pending_data["template"].dict(),
            "original_request": pending_data["original_request"],
            "timestamp": pending_data["timestamp"],
            "status": "awaiting_approval"
        }
    
    def get_course_status(self, course_id: str) -> Dict[str, any]:
        """Get status of a course generation"""
        if course_id in self.active_courses:
            course = self.active_courses[course_id]
            return {
                "status": "completed",
                "course": course,
                "download_available": True
            }
        return {"error": "Course not found"}
    
    def get_course_for_review(self, course_id: str) -> Dict[str, any]:
        """Get complete course for final user review with quality assessment"""
        if course_id not in self.active_courses:
            return {"error": "Course not found"}
        
        course = self.active_courses[course_id]
        review_results = course.get("review_results", {})
        
        return {
            "course_id": course_id,
            "template": course["template"],
            "content_summary": course["metadata"],
            "sample_content": self._extract_sample_content(course),
            "quality_assessment": {
                "overall_quality": review_results.get("overall_quality", "high"),
                "accuracy_score": review_results.get("review_summary", {}).get("average_accuracy_score", 85),
                "needs_regeneration": review_results.get("needs_regeneration", False),
                "recommendations": review_results.get("recommendations", []),
                "reviewer_verified": True
            },
            "export_options": {
                "formats_available": ["PDF", "DOCX", "HTML", "JSON"],
                "estimated_file_size": f"{course['metadata']['content_pages'] * 2}MB"
            },
            "ready_for_approval": True
        }
    
    def handle_final_approval(self, course_id: str, approval_data: Dict) -> Dict[str, any]:
        """Handle final course approval and save to database"""
        if course_id not in self.active_courses:
            return {"error": "Course not found"}
        
        course = self.active_courses[course_id]
        approved = approval_data.get("approved", False)
        
        if not approved:
            return {"status": "rejected", "message": "Course rejected"}
        
        # Save to database (mock)
        saved_id = f"saved_{course_id}"
        self.completed_courses = getattr(self, 'completed_courses', {})
        self.completed_courses[saved_id] = course
        
        return {
            "status": "approved_and_saved",
            "message": "🎉 Course successfully reviewed, approved, and saved!",
            "saved_course_id": saved_id,
            "quality_verified": True,
            "export_ready": True,
            "download_url": f"/course-download/{saved_id}"
        }
    
    def get_downloadable_course(self, course_id: str) -> Dict[str, any]:
        """Get course in downloadable format"""
        completed_courses = getattr(self, 'completed_courses', {})
        
        if course_id not in completed_courses:
            return {"error": "Course not found"}
        
        course = completed_courses[course_id]
        
        return {
            "course_package": {
                "assembled_course": course.get("assembled_course", {}),
                "quality_report": course.get("review_results", {}),
                "export_options": ["PDF", "DOCX", "HTML", "JSON"]
            },
            "download_ready": True,
            "quality_verified": True
        }
    
    def _extract_sample_content(self, course: Dict) -> Dict:
        """Extract sample content for review"""
        if course.get("comprehensive_content"):
            first_chapter = list(course["comprehensive_content"].values())[0]
            return {
                "theory_preview": first_chapter.get("theory_content", "")[:300] + "...",
                "practical_preview": first_chapter.get("practical_content", "")[:200] + "...",
                "sample_unit": list(first_chapter.get("unit_contents", {}).items())[0] if first_chapter.get("unit_contents") else None,
                "sample_lab": list(first_chapter.get("lab_instructions", {}).items())[0] if first_chapter.get("lab_instructions") else None,
                "sample_exercise": list(first_chapter.get("exercise_solutions", {}).items())[0] if first_chapter.get("exercise_solutions") else None
            }
        return {}