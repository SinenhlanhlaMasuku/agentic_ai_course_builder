import openai
from config import Config
from typing import List, Dict
import json

class ContentAuthorAgent:
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=Config.OPENAI_API_KEY) if Config.OPENAI_API_KEY else None
    
    def generate_comprehensive_content(self, chapter: Dict, course_context: Dict, scraped_context: Dict) -> Dict:
        """
        Generate complete chapter content including theory, practical examples, labs, and exercises
        """
        print(f"📝 Content Author: Creating comprehensive content for '{chapter['title']}'")
        
        # Generate theoretical content
        theory_content = self._generate_theory_content(chapter, course_context, scraped_context)
        
        # Generate practical examples
        practical_content = self._generate_practical_content(chapter, course_context)
        
        # Generate unit-specific content
        unit_contents = self._generate_unit_contents(chapter['units'], course_context)
        
        # Generate lab instructions
        lab_instructions = self._generate_lab_instructions(chapter['labs'], course_context)
        
        # Generate exercise solutions
        exercise_solutions = self._generate_exercise_solutions(chapter['exercises'], course_context)
        
        return {
            "chapter_title": chapter['title'],
            "chapter_description": chapter['description'],
            "theory_content": theory_content,
            "practical_content": practical_content,
            "unit_contents": unit_contents,
            "lab_instructions": lab_instructions,
            "exercise_solutions": exercise_solutions,
            "learning_objectives": self._generate_learning_objectives(chapter, course_context),
            "key_takeaways": self._generate_key_takeaways(chapter, course_context),
            "estimated_study_time": self._calculate_study_time(chapter),
            "citations": self._extract_citations(scraped_context)
        }
    
    def _generate_theory_content(self, chapter: Dict, course_context: Dict, scraped_context: Dict) -> str:
        """Generate theoretical content using AI or fallback"""
        
        if not self.openai_client:
            return self._generate_mock_theory(chapter['title'], course_context.get('level', 'intermediate'))
        
        try:
            # Use scraped context to enhance content
            context_info = scraped_context.get('scraped_data', {}).get('content_snippets', [])
            context_text = "\n".join(context_info[:3]) if context_info else ""
            
            prompt = f"""
            Create comprehensive theoretical content for: "{chapter['title']}"
            Course Level: {course_context.get('level', 'intermediate')}
            Course Topic: {course_context.get('title', '')}
            
            Context from research:
            {context_text}
            
            Generate detailed theoretical content including:
            1. Core Concepts and Definitions
            2. Fundamental Principles
            3. Historical Context (if relevant)
            4. Theoretical Framework
            5. Connections to Other Topics
            
            Make it comprehensive, educational, and appropriate for {course_context.get('level')} level students.
            Use clear explanations and build concepts progressively.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=2000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Theory generation failed: {e}")
            return self._generate_mock_theory(chapter['title'], course_context.get('level', 'intermediate'))
    
    def _generate_practical_content(self, chapter: Dict, course_context: Dict) -> str:
        """Generate practical examples and applications"""
        
        if not self.openai_client:
            return self._generate_mock_practical(chapter['title'], course_context.get('level', 'intermediate'))
        
        try:
            prompt = f"""
            Create practical examples and applications for: "{chapter['title']}"
            Course: {course_context.get('title', '')}
            Level: {course_context.get('level', 'intermediate')}
            
            Include:
            1. Real-world Examples
            2. Code Examples (if programming course)
            3. Step-by-step Demonstrations
            4. Common Use Cases
            5. Best Practices
            6. Common Pitfalls to Avoid
            
            Make examples concrete, actionable, and relevant to industry practices.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Practical content generation failed: {e}")
            return self._generate_mock_practical(chapter['title'], course_context.get('level', 'intermediate'))
    
    def _generate_unit_contents(self, units: List[str], course_context: Dict) -> Dict[str, str]:
        """Generate detailed content for each unit"""
        unit_contents = {}
        
        for unit in units:
            if self.openai_client:
                try:
                    prompt = f"""
                    Create detailed educational content for unit: "{unit}"
                    Course: {course_context.get('title', '')}
                    Level: {course_context.get('level', 'intermediate')}
                    
                    Provide:
                    - Detailed explanation
                    - Key concepts
                    - Examples
                    - Learning outcomes
                    
                    Keep it focused and comprehensive.
                    """
                    
                    response = self.openai_client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.7,
                        max_tokens=800
                    )
                    
                    unit_contents[unit] = response.choices[0].message.content
                    
                except Exception as e:
                    unit_contents[unit] = f"Detailed content for {unit}. This covers the essential concepts, practical applications, and key learning outcomes for this unit."
            else:
                unit_contents[unit] = f"Comprehensive educational content for {unit}. This unit covers essential concepts, practical applications, and hands-on examples."
        
        return unit_contents
    
    def _generate_lab_instructions(self, labs: List[str], course_context: Dict) -> Dict[str, Dict]:
        """Generate detailed lab instructions"""
        lab_instructions = {}
        
        for lab in labs:
            if self.openai_client:
                try:
                    prompt = f"""
                    Create detailed lab instructions for: "{lab}"
                    Course: {course_context.get('title', '')}
                    Level: {course_context.get('level', 'intermediate')}
                    
                    Include:
                    1. Objective
                    2. Prerequisites
                    3. Step-by-step Instructions
                    4. Expected Outcomes
                    5. Troubleshooting Tips
                    6. Evaluation Criteria
                    
                    Make it practical and hands-on.
                    """
                    
                    response = self.openai_client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.7,
                        max_tokens=1000
                    )
                    
                    lab_instructions[lab] = {
                        "instructions": response.choices[0].message.content,
                        "duration": "2-3 hours",
                        "difficulty": course_context.get('level', 'intermediate')
                    }
                    
                except Exception as e:
                    lab_instructions[lab] = {
                        "instructions": f"Comprehensive lab instructions for {lab}. Includes objectives, step-by-step procedures, and evaluation criteria.",
                        "duration": "2-3 hours",
                        "difficulty": course_context.get('level', 'intermediate')
                    }
            else:
                lab_instructions[lab] = {
                    "instructions": f"Detailed hands-on lab for {lab}. Includes practical exercises, step-by-step guidance, and real-world applications.",
                    "duration": "2-3 hours",
                    "difficulty": course_context.get('level', 'intermediate')
                }
        
        return lab_instructions
    
    def _generate_exercise_solutions(self, exercises: List[str], course_context: Dict) -> Dict[str, Dict]:
        """Generate exercises with solutions"""
        exercise_solutions = {}
        
        for exercise in exercises:
            if self.openai_client:
                try:
                    prompt = f"""
                    Create exercise with solution for: "{exercise}"
                    Course: {course_context.get('title', '')}
                    Level: {course_context.get('level', 'intermediate')}
                    
                    Provide:
                    1. Problem Statement
                    2. Requirements
                    3. Sample Solution
                    4. Explanation
                    5. Alternative Approaches
                    
                    Make it challenging but achievable.
                    """
                    
                    response = self.openai_client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.7,
                        max_tokens=800
                    )
                    
                    exercise_solutions[exercise] = {
                        "problem": response.choices[0].message.content,
                        "difficulty": course_context.get('level', 'intermediate'),
                        "estimated_time": "30-45 minutes"
                    }
                    
                except Exception as e:
                    exercise_solutions[exercise] = {
                        "problem": f"Comprehensive exercise for {exercise}. Includes problem statement, requirements, and detailed solution.",
                        "difficulty": course_context.get('level', 'intermediate'),
                        "estimated_time": "30-45 minutes"
                    }
            else:
                exercise_solutions[exercise] = {
                    "problem": f"Practical exercise for {exercise}. Includes clear problem statement, requirements, and step-by-step solution.",
                    "difficulty": course_context.get('level', 'intermediate'),
                    "estimated_time": "30-45 minutes"
                }
        
        return exercise_solutions
    
    def _generate_learning_objectives(self, chapter: Dict, course_context: Dict) -> List[str]:
        """Generate learning objectives for the chapter"""
        return [
            f"Understand the core concepts of {chapter['title']}",
            f"Apply {chapter['title']} principles in practical scenarios",
            f"Analyze and solve problems related to {chapter['title']}",
            f"Evaluate different approaches in {chapter['title']}"
        ]
    
    def _generate_key_takeaways(self, chapter: Dict, course_context: Dict) -> List[str]:
        """Generate key takeaways for the chapter"""
        return [
            f"Master the fundamental concepts of {chapter['title']}",
            f"Gain practical experience through hands-on exercises",
            f"Understand real-world applications and best practices",
            f"Build foundation for advanced topics"
        ]
    
    def _calculate_study_time(self, chapter: Dict) -> str:
        """Calculate estimated study time"""
        base_time = 4  # hours
        unit_time = len(chapter.get('units', [])) * 1.5
        lab_time = len(chapter.get('labs', [])) * 2
        exercise_time = len(chapter.get('exercises', [])) * 0.75
        
        total_time = base_time + unit_time + lab_time + exercise_time
        return f"{int(total_time)} hours"
    
    def _extract_citations(self, scraped_context: Dict) -> List[str]:
        """Extract citations from scraped context"""
        sources = scraped_context.get('scraped_data', {}).get('sources', [])
        return sources[:5] if sources else []
    
    def generate_lesson_content(self, chapter_title: str, level: str, context: Dict) -> Dict:
        """Legacy method for backward compatibility"""
        mock_chapter = {'title': chapter_title, 'units': [], 'labs': [], 'exercises': []}
        mock_context = {'title': 'Course', 'level': level}
        return self.generate_comprehensive_content(mock_chapter, mock_context, context)
    
    def _extract_sections(self, content: str) -> List[Dict]:
        """Extract sections from generated content"""
        # Simple section extraction - can be enhanced
        lines = content.split('\n')
        sections = []
        current_section = ""
        
        for line in lines:
            if line.strip() and not line.startswith(' '):
                if current_section:
                    sections.append({"title": "Section", "content": current_section})
                current_section = line
            else:
                current_section += "\n" + line
        
        if current_section:
            sections.append({"title": "Section", "content": current_section})
            
        return sections[:5]  # Limit to 5 sections
    
    def _generate_mock_theory(self, chapter_title: str, level: str) -> str:
        """Generate mock theoretical content"""
        return f"""
        # {chapter_title} - Theoretical Foundation
        
        ## Introduction
        This chapter covers the fundamental concepts of {chapter_title} designed for {level} level students.
        
        ## Core Concepts
        - Key principles and definitions
        - Theoretical framework
        - Foundational knowledge
        
        ## Advanced Topics
        - Complex scenarios and applications
        - Integration with other concepts
        - Future developments
        
        ## Summary
        Understanding {chapter_title} is essential for mastering this subject area.
        """
    
    def _generate_mock_practical(self, chapter_title: str, level: str) -> str:
        """Generate mock practical content"""
        return f"""
        # {chapter_title} - Practical Applications
        
        ## Real-World Examples
        Practical implementations of {chapter_title} in industry settings.
        
        ## Hands-On Demonstrations
        Step-by-step examples showing how to apply concepts.
        
        ## Best Practices
        - Industry standards
        - Common patterns
        - Performance considerations
        
        ## Common Pitfalls
        - Mistakes to avoid
        - Troubleshooting tips
        - Debugging strategies
        """
    
    def _generate_mock_content(self, chapter_title: str, level: str) -> Dict:
        """Generate mock content when AI is unavailable - legacy method"""
        return {
            "chapter_title": chapter_title,
            "level": level,
            "content": f"This is mock content for {chapter_title} at {level} level. In production, this would be AI-generated comprehensive educational material.",
            "sections": [
                {"title": "Introduction", "content": f"Learn the basics of {chapter_title}"},
                {"title": "Core Concepts", "content": "Deep dive into fundamental concepts"},
                {"title": "Practical Examples", "content": "Hands-on coding examples"},
                {"title": "Summary", "content": "Key takeaways and next steps"}
            ],
            "estimated_reading_time": "30 minutes"
        }