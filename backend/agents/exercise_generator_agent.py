import openai
from config import Config
from typing import List, Dict
import json

class ExerciseGeneratorAgent:
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=Config.OPENAI_API_KEY) if Config.OPENAI_API_KEY else None
    
    def generate_comprehensive_exercises(self, chapter: Dict, course_context: Dict, scraped_context: Dict) -> Dict:
        """
        Generate comprehensive exercises and labs for a complete chapter
        """
        print(f"🧪 Exercise Generator: Creating comprehensive exercises and labs for '{chapter['title']}'")
        
        # Generate exercises for each exercise in the chapter
        detailed_exercises = self._generate_detailed_exercises(chapter['exercises'], course_context, scraped_context)
        
        # Generate lab procedures for each lab
        detailed_labs = self._generate_detailed_labs(chapter['labs'], course_context, scraped_context)
        
        # Generate assessment materials
        assessments = self._generate_assessments(chapter, course_context)
        
        # Generate auto-check scripts (for programming courses)
        auto_checks = self._generate_auto_checks(chapter, course_context)
        
        return {
            "chapter_title": chapter['title'],
            "exercises": detailed_exercises,
            "labs": detailed_labs,
            "assessments": assessments,
            "auto_checks": auto_checks,
            "total_exercises": len(detailed_exercises),
            "total_labs": len(detailed_labs),
            "estimated_completion_time": self._calculate_completion_time(detailed_exercises, detailed_labs)
        }
    
    def _generate_detailed_exercises(self, exercises: List[str], course_context: Dict, scraped_context: Dict) -> Dict[str, Dict]:
        """
        Generate detailed exercises with solutions and explanations
        """
        detailed_exercises = {}
        
        for exercise in exercises:
            if self.openai_client:
                try:
                    prompt = f"""
                    Create a comprehensive exercise for: "{exercise}"
                    Course: {course_context.get('title', '')}
                    Level: {course_context.get('level', 'intermediate')}
                    
                    Include:
                    1. Problem Statement (clear and specific)
                    2. Learning Objectives
                    3. Prerequisites
                    4. Step-by-step Instructions
                    5. Sample Input/Output (if applicable)
                    6. Complete Solution with Explanation
                    7. Alternative Solutions
                    8. Common Mistakes to Avoid
                    9. Extension Challenges
                    10. Grading Rubric
                    
                    Make it practical, educational, and industry-relevant.
                    """
                    
                    response = self.openai_client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.7,
                        max_tokens=1500
                    )
                    
                    detailed_exercises[exercise] = {
                        "content": response.choices[0].message.content,
                        "difficulty": self._determine_difficulty(exercise, course_context.get('level')),
                        "estimated_time": "45-60 minutes",
                        "type": "practical",
                        "auto_gradable": self._is_auto_gradable(exercise, course_context)
                    }
                    
                except Exception as e:
                    detailed_exercises[exercise] = self._generate_mock_exercise_detail(exercise, course_context)
            else:
                detailed_exercises[exercise] = self._generate_mock_exercise_detail(exercise, course_context)
        
        return detailed_exercises
    
    def _generate_detailed_labs(self, labs: List[str], course_context: Dict, scraped_context: Dict) -> Dict[str, Dict]:
        """
        Generate detailed lab procedures with setup and validation
        """
        detailed_labs = {}
        
        for lab in labs:
            if self.openai_client:
                try:
                    prompt = f"""
                    Create a comprehensive lab procedure for: "{lab}"
                    Course: {course_context.get('title', '')}
                    Level: {course_context.get('level', 'intermediate')}
                    
                    Include:
                    1. Lab Objectives
                    2. Equipment/Software Requirements
                    3. Pre-lab Preparation
                    4. Detailed Step-by-step Procedure
                    5. Expected Results at Each Step
                    6. Troubleshooting Guide
                    7. Data Collection Templates
                    8. Analysis Questions
                    9. Lab Report Requirements
                    10. Safety Considerations (if applicable)
                    
                    Make it hands-on, practical, and industry-standard.
                    """
                    
                    response = self.openai_client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.7,
                        max_tokens=1800
                    )
                    
                    detailed_labs[lab] = {
                        "procedure": response.choices[0].message.content,
                        "duration": "2-3 hours",
                        "difficulty": course_context.get('level', 'intermediate'),
                        "type": "hands-on",
                        "group_size": "2-4 students",
                        "equipment_needed": self._extract_equipment_needs(lab, course_context)
                    }
                    
                except Exception as e:
                    detailed_labs[lab] = self._generate_mock_lab_detail(lab, course_context)
            else:
                detailed_labs[lab] = self._generate_mock_lab_detail(lab, course_context)
        
        return detailed_labs
    
    def _generate_assessments(self, chapter: Dict, course_context: Dict) -> Dict:
        """
        Generate assessment materials for the chapter
        """
        return {
            "quiz_questions": self._generate_quiz_questions(chapter, course_context),
            "project_assignments": self._generate_project_assignments(chapter, course_context),
            "rubrics": self._generate_grading_rubrics(chapter, course_context)
        }
    
    def _generate_quiz_questions(self, chapter: Dict, course_context: Dict) -> List[Dict]:
        """
        Generate quiz questions for the chapter
        """
        questions = []
        
        # Generate different types of questions
        question_types = ["multiple_choice", "short_answer", "coding", "scenario"]
        
        for i, q_type in enumerate(question_types[:3]):
            questions.append({
                "id": f"q_{i+1}",
                "type": q_type,
                "question": f"Sample {q_type.replace('_', ' ')} question about {chapter['title']}",
                "answer": "Sample answer",
                "points": 10,
                "difficulty": course_context.get('level', 'intermediate')
            })
        
        return questions
    
    def _generate_project_assignments(self, chapter: Dict, course_context: Dict) -> List[Dict]:
        """
        Generate project assignments
        """
        return [{
            "title": f"{chapter['title']} Capstone Project",
            "description": f"Comprehensive project applying {chapter['title']} concepts",
            "requirements": ["Implement core concepts", "Document your approach", "Present results"],
            "duration": "1-2 weeks",
            "deliverables": ["Source code", "Documentation", "Presentation"]
        }]
    
    def _generate_grading_rubrics(self, chapter: Dict, course_context: Dict) -> Dict:
        """
        Generate grading rubrics
        """
        return {
            "exercise_rubric": {
                "correctness": "40%",
                "code_quality": "30%",
                "documentation": "20%",
                "creativity": "10%"
            },
            "lab_rubric": {
                "procedure_followed": "30%",
                "results_accuracy": "40%",
                "analysis_quality": "20%",
                "report_quality": "10%"
            }
        }
    
    def _generate_auto_checks(self, chapter: Dict, course_context: Dict) -> Dict:
        """
        Generate automated checking scripts for programming exercises
        """
        if "programming" in course_context.get('title', '').lower() or "code" in course_context.get('title', '').lower():
            return {
                "unit_tests": "Sample unit test framework",
                "code_style_checks": "Automated style validation",
                "performance_tests": "Performance benchmarking"
            }
        return {}
    
    def _determine_difficulty(self, exercise: str, level: str) -> str:
        """
        Determine exercise difficulty based on content and course level
        """
        if "basic" in exercise.lower() or level == "beginner":
            return "Easy"
        elif "advanced" in exercise.lower() or level == "advanced":
            return "Hard"
        return "Medium"
    
    def _is_auto_gradable(self, exercise: str, course_context: Dict) -> bool:
        """
        Determine if exercise can be auto-graded
        """
        programming_keywords = ["code", "program", "script", "function", "algorithm"]
        return any(keyword in exercise.lower() for keyword in programming_keywords)
    
    def _extract_equipment_needs(self, lab: str, course_context: Dict) -> List[str]:
        """
        Extract equipment needs based on lab content
        """
        if "network" in lab.lower():
            return ["Network cables", "Routers", "Switches", "Computers"]
        elif "programming" in course_context.get('title', '').lower():
            return ["Computer", "IDE/Text Editor", "Compiler/Interpreter"]
        return ["Computer", "Internet access"]
    
    def _calculate_completion_time(self, exercises: Dict, labs: Dict) -> str:
        """
        Calculate total estimated completion time
        """
        exercise_time = len(exercises) * 45  # 45 minutes per exercise
        lab_time = len(labs) * 150  # 2.5 hours per lab
        total_minutes = exercise_time + lab_time
        
        hours = total_minutes // 60
        return f"{hours} hours"
    
    def _generate_mock_exercise_detail(self, exercise: str, course_context: Dict) -> Dict:
        """
        Generate mock detailed exercise
        """
        return {
            "content": f"Comprehensive exercise for {exercise}. Includes problem statement, solution, and detailed explanation.",
            "difficulty": course_context.get('level', 'intermediate'),
            "estimated_time": "45-60 minutes",
            "type": "practical",
            "auto_gradable": False
        }
    
    def _generate_mock_lab_detail(self, lab: str, course_context: Dict) -> Dict:
        """
        Generate mock detailed lab
        """
        return {
            "procedure": f"Detailed lab procedure for {lab}. Includes setup, step-by-step instructions, and validation.",
            "duration": "2-3 hours",
            "difficulty": course_context.get('level', 'intermediate'),
            "type": "hands-on",
            "group_size": "2-4 students",
            "equipment_needed": ["Computer", "Software"]
        }
    
    def generate_exercises(self, chapter_title: str, level: str, exercise_count: int = 3) -> List[Dict]:
        """
        Legacy method for backward compatibility
        """
        print(f"💪 Exercise Generator: Creating {exercise_count} exercises for '{chapter_title}'")
        
        if not self.openai_client:
            return self._generate_mock_exercises(chapter_title, level, exercise_count)
        
        try:
            prompt = f"""
            Create {exercise_count} educational exercises for: "{chapter_title}"
            Level: {level}
            
            For each exercise, include:
            1. Exercise Title
            2. Description
            3. Instructions
            4. Expected Solution
            5. Difficulty Level (Easy/Medium/Hard)
            
            Make them practical and engaging for {level} students.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1000
            )
            
            return self._parse_exercises(response.choices[0].message.content, chapter_title)
            
        except Exception as e:
            print(f"Exercise generation failed: {e}")
            return self._generate_mock_exercises(chapter_title, level, exercise_count)
    
    def _parse_exercises(self, content: str, chapter_title: str) -> List[Dict]:
        """Parse AI-generated exercises into structured format"""
        # Simple parsing - can be enhanced
        exercises = []
        lines = content.split('\n')
        
        current_exercise = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            if line.lower().startswith('exercise') or line.lower().startswith('problem'):
                if current_exercise:
                    exercises.append(current_exercise)
                current_exercise = {"title": line, "description": "", "instructions": ""}
            elif line.lower().startswith('description'):
                current_exercise["description"] = line
            elif line.lower().startswith('instructions'):
                current_exercise["instructions"] = line
            elif line.lower().startswith('solution'):
                current_exercise["solution"] = line
                current_exercise["difficulty"] = "Medium"  # Default
        
        if current_exercise:
            exercises.append(current_exercise)
            
        return exercises if exercises else self._generate_mock_exercises(chapter_title, "intermediate", 3)
    
    def _generate_mock_exercises(self, chapter_title: str, level: str, count: int) -> List[Dict]:
        """Generate mock exercises"""
        exercises = []
        for i in range(count):
            exercises.append({
                "title": f"Exercise {i+1}: {chapter_title} Practice",
                "description": f"Practice your {chapter_title} skills with this {level.lower()} level exercise",
                "instructions": f"Complete the following tasks related to {chapter_title}",
                "solution": "Sample solution will be provided here",
                "difficulty": ["Easy", "Medium", "Hard"][i % 3]
            })
        return exercises