import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import time
import asyncio
import aiohttp
from config import Config
import openai
import json

class ContextBuilderAgent:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        self.openai_client = openai.OpenAI(api_key=Config.OPENAI_API_KEY) if Config.OPENAI_API_KEY else None
        
    async def scrape_educational_sites(self, course_title: str, level: str) -> Dict[str, any]:
        """
        Scrape multiple educational sites for course content
        """
        print(f"🔍 Context Builder: Searching educational sites for {course_title}...")
        
        scraped_data = {
            "udemy_data": await self._scrape_udemy_patterns(course_title),
            "geeksforgeeks_data": await self._scrape_geeksforgeeks(course_title),
            "w3schools_data": await self._scrape_w3schools(course_title),
            "openai_suggestions": await self._get_ai_suggestions(course_title, level)
        }
        
        return scraped_data
    
    async def _scrape_udemy_patterns(self, course_title: str) -> Dict:
        """Extract course structure patterns from Udemy"""
        try:
            # Search Udemy for similar courses
            search_url = f"https://www.udemy.com/api-2.0/search-courses/"
            params = {
                'q': course_title,
                'skip_ajax': 'true',
                'src': 'ukw',
                'p': '1'
            }
            
            # Note: Udemy API requires authentication. For now, we'll use mock data
            # In production, you'd use official API with credentials
            
            return {
                "popular_topics": self._mock_udemy_topics(course_title),
                "course_structures": [
                    "Introduction → Fundamentals → Advanced Topics → Projects",
                    "Theory → Practice → Real-world Applications",
                    "Step-by-step Learning Path"
                ],
                "average_duration": "8-10 weeks",
                "common_modules": ["Setup", "Core Concepts", "Projects", "Advanced Techniques"]
            }
        except Exception as e:
            print(f"Udemy scraping failed: {e}")
            return {"error": "Udemy data unavailable"}
    
    async def _scrape_geeksforgeeks(self, course_title: str) -> Dict:
        """Scrape GeeksforGeeks for programming concepts"""
        try:
            # Mock implementation - in production, use actual scraping
            return {
                "programming_concepts": self._mock_gfg_content(course_title),
                "practice_questions": [
                    f"Basic {course_title} problems",
                    f"Intermediate {course_title} challenges",
                    f"Advanced {course_title} projects"
                ],
                "learning_path": "Beginner → Intermediate → Advanced → Expert"
            }
        except Exception as e:
            print(f"GeeksforGeeks scraping failed: {e}")
            return {"error": "GeeksforGeeks data unavailable"}
    
    async def _scrape_w3schools(self, course_title: str) -> Dict:
        """Scrape W3Schools for web technologies"""
        try:
            # Mock implementation
            return {
                "tutorial_structure": ["Learn by Examples", "Try it Yourself", "Exercises"],
                "reference_materials": ["Syntax", "Examples", "Best Practices"],
                "quiz_patterns": ["Multiple Choice", "Code Exercises", "Projects"]
            }
        except Exception as e:
            print(f"W3Schools scraping failed: {e}")
            return {"error": "W3Schools data unavailable"}
    
    async def _get_ai_suggestions(self, course_title: str, level: str) -> Dict:
        """Get AI-powered course structure suggestions"""
        if not self.openai_client:
            return {"error": "OpenAI API key not configured"}
        
        try:
            prompt = f"""
            Create a comprehensive course structure for "{course_title}" at {level} level.
            Include:
            1. Key learning objectives
            2. Recommended chapter sequence
            3. Practical exercises and labs
            4. Assessment methods
            5. Project ideas
            
            Return as JSON format.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"OpenAI suggestions failed: {e}")
            return {"error": "AI suggestions unavailable"}
    
    def _mock_udemy_topics(self, course_title: str) -> List[str]:
        """Mock Udemy topics based on course title"""
        topics_map = {
            "python": ["Variables", "Functions", "OOP", "Libraries", "Projects"],
            "machine learning": ["Data Preprocessing", "Algorithms", "Model Training", "Deployment"],
            "web development": ["HTML/CSS", "JavaScript", "Frameworks", "APIs", "Deployment"],
            "data science": ["Pandas", "Visualization", "Statistics", "Machine Learning"]
        }
        
        for key, topics in topics_map.items():
            if key in course_title.lower():
                return topics
        return ["Fundamentals", "Core Concepts", "Advanced Topics", "Projects"]
    
    def _mock_gfg_content(self, course_title: str) -> List[str]:
        """Mock GeeksforGeeks content"""
        return [
            "Basic Syntax and Structure",
            "Common Algorithms",
            "Problem Solving Techniques",
            "Optimization Methods"
        ]
    
    def build_course_context(self, course_title: str, level: str, duration_months: int) -> Dict[str, any]:
   
    # Run async scraping
        scraped_data = asyncio.run(self.scrape_educational_sites(course_title, level))
    
    # Generate recommended structure
        recommended_structure = self._generate_ai_enhanced_structure(
        course_title, level, duration_months, scraped_data
                    )
    
        return {
        "course_title": course_title,
        "level": level,
        "duration_months": duration_months,
        "scraped_data": scraped_data,  # This is the key change - was "scraped_templates"
        "recommended_structure": recommended_structure
              }
    
    def _generate_ai_enhanced_structure(self, title: str, level: str, duration: int, scraped_data: Dict) -> Dict:
        """Generate structure using AI-enhanced analysis"""
        
        # Use AI suggestions if available
        ai_suggestions = scraped_data.get("openai_suggestions", {})
        
        if "error" not in ai_suggestions:
            # Use AI-generated structure
            return ai_suggestions
        
        # Fallback to rule-based structure
        return self._generate_rule_based_structure(title, level, duration, scraped_data)
    
    def _generate_rule_based_structure(self, title: str, level: str, duration: int, scraped_data: Dict) -> Dict:
        """Generate structure based on rules and scraped data"""
        
        # Calculate structure based on duration and level
        if duration <= 2:
            num_chapters = 4
            weeks_per_chapter = 2
        elif duration <= 4:
            num_chapters = 6
            weeks_per_chapter = 2
        else:
            num_chapters = 8
            weeks_per_chapter = duration * 4 // num_chapters
        
        return {
            "suggested_chapter_count": num_chapters,
            "weeks_per_chapter": weeks_per_chapter,
            "learning_objectives": [
                f"Master fundamental {title} concepts",
                f"Apply {title} in practical scenarios",
                f"Build real-world {title} projects",
                f"Prepare for advanced {title} topics"
            ],
            "assessment_methods": ["Quizzes", "Projects", "Code Reviews", "Final Exam"],
            "resources_needed": ["Code Editor", "Online Compiler", "Reference Materials"]
        }