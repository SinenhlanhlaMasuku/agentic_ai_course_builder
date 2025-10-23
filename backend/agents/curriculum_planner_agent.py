from models.course_models import CourseTemplate, Chapter
from agents.context_builder_agent import ContextBuilderAgent
from typing import List, Dict

class CurriculumPlannerAgent:
    def __init__(self):
        self.context_builder = ContextBuilderAgent()
    
    def create_course_template(self, title: str, level: str, duration_months: int) -> CourseTemplate:
        """
        Create detailed course template using web-scraped context
        """
        print(f"Curriculum Planner: Creating template for {title}...")
        
        # Get context from web scraping (handle any errors gracefully)
        try:
            context = self.context_builder.build_course_context(title, level, duration_months)
        except Exception as e:
            print(f"Context building failed, using defaults: {e}")
            context = self._get_default_context(title, level, duration_months)
        
        # Generate chapters based on context
        chapters = self._generate_chapters_safe(context, title, level, duration_months)
        
        return CourseTemplate(
            title=title,
            level=level,
            duration_months=duration_months,
            chapters=chapters,
            total_weeks=duration_months * 4,
            estimated_hours_per_week=self._calculate_weekly_hours(level)
        )
    
    def _generate_chapters_safe(self, context: Dict, title: str, level: str, duration: int) -> List[Chapter]:
        """Safe chapter generation with fallbacks"""
        
        chapters = []
        
        # Determine number of chapters based on duration (more precise)
        if duration == 1:
            num_chapters = 4
        elif duration == 2:
            num_chapters = 5
        elif duration == 3:
            num_chapters = 6
        elif duration == 4:
            num_chapters = 7
        elif duration <= 6:
            num_chapters = 8
        else:
            num_chapters = min(10, duration + 2)  # Cap at 10 chapters
        
        # Get chapter themes with fallback
        chapter_themes = self._get_chapter_themes_safe(context, title, level, num_chapters)
        
        for i, chapter_theme in enumerate(chapter_themes):
            chapter_num = i + 1
            
            # Generate specific content based on course topic
            units, labs, exercises = self._generate_specific_content(title, chapter_theme, chapter_num, level)
            
            chapters.append(Chapter(
                title=f"Chapter {chapter_num}: {chapter_theme}",
                description=f"Master {chapter_theme} through comprehensive theory, hands-on labs, and practical exercises designed for {level} level students.",
                units=units,
                labs=labs,
                exercises=exercises
            ))
        
        return chapters
    
    def _get_chapter_themes_safe(self, context: Dict, title: str, level: str, num_chapters: int) -> List[str]:
        """Safely get chapter themes with multiple fallback options"""
        
        # Try to get from recommended structure
        try:
            recommended = context.get("recommended_structure", {})
            if "chapter_themes" in recommended and recommended["chapter_themes"]:
                themes = recommended["chapter_themes"]
                if len(themes) >= num_chapters:
                    return themes[:num_chapters]
        except:
            pass
        
        # Try to get from scraped data
        try:
            scraped = context.get("scraped_data", {})
            if "common_chapters" in scraped and scraped["common_chapters"]:
                themes = scraped["common_chapters"]
                if len(themes) >= num_chapters:
                    return themes[:num_chapters]
        except:
            pass
        
        # Use level-based default themes
        return self._get_level_based_themes(title, level, num_chapters)
    
    def _get_level_based_themes(self, title: str, level: str, num_chapters: int) -> List[str]:
        """Get themes based on course topic and level"""
        
        # Topic-specific themes
        topic_themes = self._get_topic_specific_themes(title.lower(), level, num_chapters)
        if topic_themes:
            return topic_themes[:num_chapters]
        
        # Fallback to generic themes
        base_themes = {
            "beginner": [
                "Introduction and Setup",
                "Core Fundamentals",
                "Basic Implementation",
                "First Projects",
                "Best Practices",
                "Next Steps"
            ],
            "intermediate": [
                "Advanced Fundamentals",
                "Core Architecture", 
                "Practical Implementation",
                "Real-world Applications",
                "Optimization Techniques",
                "Advanced Projects",
                "Integration Patterns",
                "Performance Tuning"
            ],
            "advanced": [
                "Expert Architecture",
                "Advanced Implementation",
                "Performance Optimization", 
                "Scalability Patterns",
                "Industry Best Practices",
                "Cutting-edge Techniques",
                "System Design",
                "Leadership & Strategy"
            ]
        }
        
        themes = base_themes.get(level, base_themes["intermediate"])
        return themes[:num_chapters]
    
    def _get_topic_specific_themes(self, title: str, level: str, num_chapters: int) -> List[str]:
        """Generate topic-specific chapter themes based on course duration"""
        
        topic_maps = {
            "python": {
                "beginner": ["Python Setup and Environment", "Variables and Data Types", "Control Structures", "Functions and Modules", "File Handling", "Error Handling", "Basic Projects", "Next Steps"],
                "intermediate": ["Object-Oriented Programming", "Advanced Data Structures", "Web Development with Flask", "Database Integration", "API Development", "Testing and Debugging", "Package Management", "Deployment Strategies"],
                "advanced": ["Advanced Python Patterns", "Concurrency and Threading", "Performance Optimization", "Machine Learning Integration", "Microservices Architecture", "Production Deployment", "Code Quality", "System Design"]
            },
            "networking": {
                "beginner": ["Network Fundamentals", "OSI Model and Protocols", "IP Addressing and Subnetting", "Routing Basics", "Switching Concepts", "Network Security Basics", "Troubleshooting", "Network Management"],
                "intermediate": ["Advanced Routing Protocols", "VLAN Configuration", "Network Security Implementation", "Wireless Networking", "Network Troubleshooting", "Network Monitoring", "Quality of Service", "Network Design"],
                "advanced": ["Enterprise Network Design", "Software Defined Networking", "Network Automation", "Advanced Security Protocols", "Cloud Networking", "Network Optimization", "Performance Tuning", "Future Technologies"]
            },
            "javascript": {
                "beginner": ["JavaScript Fundamentals", "DOM Manipulation", "Event Handling", "Functions and Scope", "Arrays and Objects", "Basic Projects", "Debugging", "Best Practices"],
                "intermediate": ["Asynchronous JavaScript", "ES6+ Features", "React Fundamentals", "State Management", "API Integration", "Modern Build Tools", "Testing", "Performance"],
                "advanced": ["Advanced React Patterns", "Node.js Backend", "TypeScript Integration", "Performance Optimization", "Testing Strategies", "Production Deployment", "Architecture", "Scalability"]
            },
            "cybersecurity": {
                "beginner": ["Security Fundamentals", "Threat Landscape", "Basic Cryptography", "Network Security", "Incident Response", "Security Policies", "Risk Assessment", "Compliance Basics"],
                "intermediate": ["Penetration Testing", "Vulnerability Assessment", "Security Architecture", "Digital Forensics", "Risk Management", "Compliance Frameworks", "Security Tools", "Incident Handling"],
                "advanced": ["Advanced Threat Hunting", "Security Automation", "Cloud Security", "Zero Trust Architecture", "Security Leadership", "Emerging Threats", "Strategic Planning", "Security Governance"]
            }
        }
        
        # Find matching topic
        for topic, levels in topic_maps.items():
            if topic in title.lower():
                available_themes = levels.get(level, levels.get("intermediate", []))
                # Ensure we have enough themes and return exactly num_chapters
                if len(available_themes) >= num_chapters:
                    return available_themes[:num_chapters]
                else:
                    # Extend with generic themes if needed
                    extended_themes = available_themes + [f"Advanced {topic.title()} Topic {i+1}" for i in range(len(available_themes), num_chapters)]
                    return extended_themes[:num_chapters]
        
        return None
    
    def _generate_specific_content(self, title: str, chapter_theme: str, chapter_num: int, level: str) -> tuple:
        """Generate specific units, labs, and exercises based on topic and theme"""
        
        # Topic-specific content generation
        if "python" in title.lower():
            return self._generate_python_content(chapter_theme, chapter_num, level)
        elif "network" in title.lower():
            return self._generate_networking_content(chapter_theme, chapter_num, level)
        elif "javascript" in title.lower():
            return self._generate_javascript_content(chapter_theme, chapter_num, level)
        elif "security" in title.lower() or "cybersecurity" in title.lower():
            return self._generate_security_content(chapter_theme, chapter_num, level)
        else:
            return self._generate_generic_content(chapter_theme, chapter_num, level)
    
    def _generate_python_content(self, theme: str, chapter_num: int, level: str) -> tuple:
        """Generate Python-specific content"""
        
        content_map = {
            "Python Setup and Environment": {
                "units": ["Installing Python and IDE Setup", "Virtual Environments and Package Management", "Python Interpreter and REPL"],
                "labs": ["Lab: Setting up Development Environment", "Lab: Creating Your First Python Project"],
                "exercises": ["Exercise: Python Installation Verification", "Exercise: Package Installation with pip"]
            },
            "Variables and Data Types": {
                "units": ["Numeric Types and Operations", "Strings and String Methods", "Boolean Logic and Comparisons"],
                "labs": ["Lab: Data Type Manipulation", "Lab: Building a Simple Calculator"],
                "exercises": ["Exercise: Variable Assignment Practice", "Exercise: String Formatting Challenges"]
            },
            "Object-Oriented Programming": {
                "units": ["Classes and Objects", "Inheritance and Polymorphism", "Encapsulation and Abstraction"],
                "labs": ["Lab: Building a Class Hierarchy", "Lab: Implementing Design Patterns"],
                "exercises": ["Exercise: Class Design Challenge", "Exercise: Inheritance Implementation"]
            }
        }
        
        if theme in content_map:
            content = content_map[theme]
            return content["units"], content["labs"], content["exercises"]
        
        return self._generate_generic_content(theme, chapter_num, level)
    
    def _generate_networking_content(self, theme: str, chapter_num: int, level: str) -> tuple:
        """Generate Networking-specific content"""
        
        content_map = {
            "Network Fundamentals": {
                "units": ["Network Topologies and Architectures", "Network Devices and Components", "Network Communication Principles"],
                "labs": ["Lab: Network Topology Design", "Lab: Cable Testing and Configuration"],
                "exercises": ["Exercise: Network Device Identification", "Exercise: Topology Troubleshooting"]
            },
            "IP Addressing and Subnetting": {
                "units": ["IPv4 Address Structure", "Subnetting Techniques", "VLSM and CIDR"],
                "labs": ["Lab: IP Address Configuration", "Lab: Subnet Design Implementation"],
                "exercises": ["Exercise: Subnetting Calculations", "Exercise: IP Address Planning"]
            },
            "Routing Basics": {
                "units": ["Static Routing Configuration", "Dynamic Routing Protocols", "Route Selection and Metrics"],
                "labs": ["Lab: Router Configuration", "Lab: Routing Protocol Setup"],
                "exercises": ["Exercise: Route Table Analysis", "Exercise: Routing Troubleshooting"]
            }
        }
        
        if theme in content_map:
            content = content_map[theme]
            return content["units"], content["labs"], content["exercises"]
        
        return self._generate_generic_content(theme, chapter_num, level)
    
    def _generate_javascript_content(self, theme: str, chapter_num: int, level: str) -> tuple:
        """Generate JavaScript-specific content"""
        
        content_map = {
            "JavaScript Fundamentals": {
                "units": ["Variables and Data Types", "Operators and Expressions", "Control Flow Statements"],
                "labs": ["Lab: Interactive Web Page", "Lab: Form Validation Script"],
                "exercises": ["Exercise: Variable Manipulation", "Exercise: Conditional Logic Practice"]
            },
            "DOM Manipulation": {
                "units": ["Selecting DOM Elements", "Modifying Element Properties", "Event Handling Basics"],
                "labs": ["Lab: Dynamic Content Generator", "Lab: Interactive To-Do List"],
                "exercises": ["Exercise: Element Selection Practice", "Exercise: Event Handler Implementation"]
            },
            "React Fundamentals": {
                "units": ["Components and JSX", "Props and State Management", "Component Lifecycle"],
                "labs": ["Lab: React Component Library", "Lab: State Management Application"],
                "exercises": ["Exercise: Component Creation", "Exercise: State Update Patterns"]
            }
        }
        
        if theme in content_map:
            content = content_map[theme]
            return content["units"], content["labs"], content["exercises"]
        
        return self._generate_generic_content(theme, chapter_num, level)
    
    def _generate_security_content(self, theme: str, chapter_num: int, level: str) -> tuple:
        """Generate Cybersecurity-specific content"""
        
        content_map = {
            "Security Fundamentals": {
                "units": ["CIA Triad and Security Principles", "Threat Actors and Attack Vectors", "Security Controls and Frameworks"],
                "labs": ["Lab: Security Assessment Tools", "Lab: Vulnerability Scanning"],
                "exercises": ["Exercise: Risk Assessment", "Exercise: Security Policy Review"]
            },
            "Network Security": {
                "units": ["Firewall Configuration", "Intrusion Detection Systems", "VPN Implementation"],
                "labs": ["Lab: Firewall Rule Configuration", "Lab: IDS Setup and Monitoring"],
                "exercises": ["Exercise: Network Security Analysis", "Exercise: Security Rule Creation"]
            },
            "Penetration Testing": {
                "units": ["Reconnaissance Techniques", "Vulnerability Exploitation", "Post-Exploitation Activities"],
                "labs": ["Lab: Ethical Hacking Simulation", "Lab: Penetration Testing Report"],
                "exercises": ["Exercise: Vulnerability Assessment", "Exercise: Exploit Development"]
            }
        }
        
        if theme in content_map:
            content = content_map[theme]
            return content["units"], content["labs"], content["exercises"]
        
        return self._generate_generic_content(theme, chapter_num, level)
    
    def _generate_generic_content(self, theme: str, chapter_num: int, level: str) -> tuple:
        """Generate generic content as fallback"""
        
        units = [
            f"{theme} - Core Concepts",
            f"{theme} - Practical Implementation",
            f"{theme} - Advanced Techniques"
        ]
        
        labs = [
            f"Lab {chapter_num}.1: {theme} Hands-on Practice",
            f"Lab {chapter_num}.2: {theme} Real-world Application"
        ]
        
        exercises = [
            f"Exercise {chapter_num}.1: {theme} Fundamentals",
            f"Exercise {chapter_num}.2: {theme} Problem Solving"
        ]
        
        return units, labs, exercises
    
    def _get_default_context(self, title: str, level: str, duration: int) -> Dict:
        """Provide default context when scraping fails"""
        return {
            "course_title": title,
            "level": level,
            "duration_months": duration,
            "scraped_data": {},
            "recommended_structure": {
                "chapter_themes": self._get_level_based_themes(title, level, 6),
                "learning_objectives": [f"Learn {title} at {level} level"]
            }
        }
    
    def _calculate_weekly_hours(self, level: str) -> int:
        """Calculate estimated hours per week based on level"""
        hours_map = {
            "beginner": 5,
            "intermediate": 7, 
            "advanced": 10
        }
        return hours_map.get(level, 6)