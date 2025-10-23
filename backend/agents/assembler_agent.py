from typing import Dict, List, Any
import json
from datetime import datetime

class AssemblerAgent:
    def __init__(self):
        self.export_formats = ["PDF", "DOCX", "HTML", "JSON"]
    
    def assemble_complete_course(self, complete_course: Dict, review_results: Dict, course_context: Dict) -> Dict:
        """
        Build structured textbook with ToC, chapters, labs, appendix
        """
        print(f"📚 Assembler Agent: Building structured textbook...")
        
        assembled_course = {
            "metadata": self._build_metadata(complete_course, course_context),
            "table_of_contents": self._build_toc(complete_course),
            "course_introduction": self._build_introduction(complete_course, course_context),
            "chapters": self._assemble_chapters(complete_course),
            "labs_section": self._assemble_labs(complete_course),
            "exercises_section": self._assemble_exercises(complete_course),
            "appendix": self._build_appendix(complete_course, review_results),
            "bibliography": self._build_bibliography(complete_course),
            "export_ready": True
        }
        
        return assembled_course
    
    def _build_metadata(self, complete_course: Dict, course_context: Dict) -> Dict:
        """Build course metadata"""
        return {
            "title": course_context.get("title", ""),
            "level": course_context.get("level", "intermediate"),
            "duration": f"{course_context.get('duration_months', 3)} months",
            "total_chapters": len(complete_course.get("template", {}).get("chapters", [])),
            "total_pages": complete_course.get("metadata", {}).get("content_pages", 100),
            "creation_date": datetime.now().strftime("%Y-%m-%d"),
            "version": "1.0",
            "authors": ["AI Course Builder System"],
            "target_audience": f"{course_context.get('level', 'intermediate').title()} level students"
        }
    
    def _build_toc(self, complete_course: Dict) -> Dict:
        """Build table of contents"""
        toc = {
            "course_introduction": {"page": 1, "sections": ["Overview", "Learning Objectives", "Prerequisites"]},
            "chapters": {},
            "labs_section": {"page": 0, "title": "Hands-on Labs"},
            "exercises_section": {"page": 0, "title": "Practice Exercises"},
            "appendix": {"page": 0, "sections": ["Resources", "Glossary", "References"]}
        }
        
        current_page = 5  # Start after introduction
        
        # Add chapters to TOC
        for i, chapter in enumerate(complete_course.get("template", {}).get("chapters", [])):
            chapter_title = chapter.get("title", f"Chapter {i+1}")
            toc["chapters"][chapter_title] = {
                "page": current_page,
                "sections": {
                    "Theory": current_page,
                    "Practical Examples": current_page + 5,
                    "Units": current_page + 10,
                    "Summary": current_page + 15
                }
            }
            current_page += 20  # Estimate 20 pages per chapter
        
        # Update other sections page numbers
        toc["labs_section"]["page"] = current_page
        toc["exercises_section"]["page"] = current_page + 30
        toc["appendix"]["page"] = current_page + 50
        
        return toc
    
    def _build_introduction(self, complete_course: Dict, course_context: Dict) -> Dict:
        """Build course introduction"""
        return {
            "course_overview": f"This comprehensive course covers {course_context.get('title', '')} at {course_context.get('level', 'intermediate')} level.",
            "learning_objectives": [
                f"Master fundamental concepts of {course_context.get('title', '')}",
                "Apply theoretical knowledge through practical exercises",
                "Complete hands-on labs and real-world projects",
                "Develop industry-relevant skills and best practices"
            ],
            "prerequisites": self._determine_prerequisites(course_context),
            "course_structure": {
                "total_chapters": len(complete_course.get("template", {}).get("chapters", [])),
                "estimated_study_time": complete_course.get("metadata", {}).get("estimated_study_time", "12 weeks"),
                "assessment_methods": ["Exercises", "Labs", "Projects", "Quizzes"]
            },
            "how_to_use": [
                "Read theory sections carefully",
                "Complete all practical examples",
                "Perform hands-on labs",
                "Practice with exercises",
                "Review key takeaways"
            ]
        }
    
    def _assemble_chapters(self, complete_course: Dict) -> Dict:
        """Assemble all chapters with full content"""
        assembled_chapters = {}
        
        for chapter_title, chapter_content in complete_course.get("comprehensive_content", {}).items():
            assembled_chapters[chapter_title] = {
                "title": chapter_title,
                "learning_objectives": chapter_content.get("learning_objectives", []),
                "theory_section": {
                    "content": chapter_content.get("theory_content", ""),
                    "key_concepts": self._extract_key_concepts(chapter_content.get("theory_content", ""))
                },
                "practical_section": {
                    "content": chapter_content.get("practical_content", ""),
                    "examples": self._extract_examples(chapter_content.get("practical_content", ""))
                },
                "units": chapter_content.get("unit_contents", {}),
                "key_takeaways": chapter_content.get("key_takeaways", []),
                "estimated_study_time": chapter_content.get("estimated_study_time", "4 hours"),
                "citations": chapter_content.get("citations", [])
            }
        
        return assembled_chapters
    
    def _assemble_labs(self, complete_course: Dict) -> Dict:
        """Assemble all lab procedures"""
        all_labs = {}
        
        for chapter_title, chapter_content in complete_course.get("comprehensive_content", {}).items():
            lab_instructions = chapter_content.get("lab_instructions", {})
            for lab_name, lab_details in lab_instructions.items():
                all_labs[f"{chapter_title} - {lab_name}"] = {
                    "chapter": chapter_title,
                    "lab_name": lab_name,
                    "instructions": lab_details.get("instructions", ""),
                    "duration": lab_details.get("duration", "2-3 hours"),
                    "difficulty": lab_details.get("difficulty", "intermediate"),
                    "equipment_needed": lab_details.get("equipment_needed", []),
                    "learning_outcomes": [f"Practical application of {chapter_title} concepts"]
                }
        
        return all_labs
    
    def _assemble_exercises(self, complete_course: Dict) -> Dict:
        """Assemble all exercises with solutions"""
        all_exercises = {}
        
        for chapter_title, chapter_content in complete_course.get("comprehensive_content", {}).items():
            exercise_solutions = chapter_content.get("exercise_solutions", {})
            for exercise_name, exercise_details in exercise_solutions.items():
                all_exercises[f"{chapter_title} - {exercise_name}"] = {
                    "chapter": chapter_title,
                    "exercise_name": exercise_name,
                    "problem": exercise_details.get("problem", ""),
                    "difficulty": exercise_details.get("difficulty", "intermediate"),
                    "estimated_time": exercise_details.get("estimated_time", "30-45 minutes"),
                    "solution_provided": True,
                    "auto_gradable": exercise_details.get("auto_gradable", False)
                }
        
        return all_exercises
    
    def _build_appendix(self, complete_course: Dict, review_results: Dict) -> Dict:
        """Build appendix with resources and references"""
        return {
            "glossary": self._build_glossary(complete_course),
            "additional_resources": self._compile_resources(complete_course),
            "troubleshooting_guide": self._build_troubleshooting_guide(),
            "quality_assurance": {
                "review_summary": review_results.get("review_summary", {}),
                "accuracy_verified": True,
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        }
    
    def _build_bibliography(self, complete_course: Dict) -> List[str]:
        """Build bibliography from all citations"""
        all_citations = []
        
        for chapter_content in complete_course.get("comprehensive_content", {}).values():
            citations = chapter_content.get("citations", [])
            all_citations.extend(citations)
        
        # Add research sources
        research_sources = complete_course.get("research_sources", [])
        all_citations.extend(research_sources)
        
        # Remove duplicates and format
        unique_citations = list(set(all_citations))
        return sorted(unique_citations)
    
    def _determine_prerequisites(self, course_context: Dict) -> List[str]:
        """Determine course prerequisites based on level"""
        level = course_context.get("level", "intermediate")
        title = course_context.get("title", "").lower()
        
        if level == "beginner":
            return ["Basic computer literacy", "Willingness to learn"]
        elif level == "intermediate":
            if "programming" in title:
                return ["Basic programming knowledge", "Familiarity with development tools"]
            elif "network" in title:
                return ["Basic networking concepts", "Understanding of computer systems"]
            return ["Foundational knowledge in the subject area"]
        else:  # advanced
            return ["Strong background in the subject", "Professional experience recommended", "Completion of intermediate level courses"]
    
    def _extract_key_concepts(self, content: str) -> List[str]:
        """Extract key concepts from content"""
        # Simple extraction - could be enhanced with NLP
        concepts = []
        if content:
            lines = content.split('\n')
            for line in lines:
                if line.strip().startswith('##') or line.strip().startswith('**'):
                    concepts.append(line.strip().replace('#', '').replace('*', '').strip())
        
        return concepts[:10]  # Limit to top 10
    
    def _extract_examples(self, content: str) -> List[str]:
        """Extract examples from practical content"""
        examples = []
        if content and "example" in content.lower():
            # Simple extraction
            examples.append("Practical examples included in content")
        
        return examples
    
    def _build_glossary(self, complete_course: Dict) -> Dict[str, str]:
        """Build glossary of terms"""
        # Mock glossary - would be enhanced with term extraction
        return {
            "API": "Application Programming Interface",
            "Framework": "A platform for developing software applications",
            "Algorithm": "A step-by-step procedure for solving a problem"
        }
    
    def _compile_resources(self, complete_course: Dict) -> List[Dict]:
        """Compile additional learning resources"""
        return [
            {"type": "documentation", "title": "Official Documentation", "url": "https://docs.example.com"},
            {"type": "tutorial", "title": "Interactive Tutorials", "url": "https://tutorials.example.com"},
            {"type": "community", "title": "Community Forums", "url": "https://community.example.com"}
        ]
    
    def _build_troubleshooting_guide(self) -> Dict:
        """Build troubleshooting guide"""
        return {
            "common_issues": [
                {"issue": "Setup problems", "solution": "Check system requirements"},
                {"issue": "Code not working", "solution": "Review syntax and logic"},
                {"issue": "Lab environment issues", "solution": "Restart environment and check connections"}
            ],
            "support_resources": [
                "Course discussion forum",
                "Instructor office hours",
                "Peer study groups"
            ]
        }
    
    def prepare_export(self, assembled_course: Dict, format_type: str = "JSON") -> Dict:
        """Prepare course for export in specified format"""
        
        export_data = {
            "format": format_type,
            "export_timestamp": datetime.now().isoformat(),
            "file_size_estimate": f"{len(str(assembled_course)) // 1024}KB",
            "export_ready": True
        }
        
        if format_type == "JSON":
            export_data["content"] = assembled_course
        elif format_type == "PDF":
            export_data["pdf_structure"] = self._prepare_pdf_structure(assembled_course)
        elif format_type == "DOCX":
            export_data["docx_structure"] = self._prepare_docx_structure(assembled_course)
        elif format_type == "HTML":
            export_data["html_structure"] = self._prepare_html_structure(assembled_course)
        
        return export_data
    
    def _prepare_pdf_structure(self, assembled_course: Dict) -> Dict:
        """Prepare structure for PDF export"""
        return {
            "title_page": assembled_course["metadata"],
            "table_of_contents": assembled_course["table_of_contents"],
            "chapters": list(assembled_course["chapters"].keys()),
            "appendix": assembled_course["appendix"],
            "page_count_estimate": assembled_course["metadata"]["total_pages"]
        }
    
    def _prepare_docx_structure(self, assembled_course: Dict) -> Dict:
        """Prepare structure for DOCX export"""
        return {
            "document_structure": "hierarchical",
            "styles": ["Heading 1", "Heading 2", "Normal", "Code"],
            "sections": len(assembled_course["chapters"]),
            "includes_toc": True
        }
    
    def _prepare_html_structure(self, assembled_course: Dict) -> Dict:
        """Prepare structure for HTML export"""
        return {
            "navigation": "sidebar",
            "responsive": True,
            "interactive_elements": ["code_highlighting", "collapsible_sections"],
            "css_framework": "bootstrap"
        }