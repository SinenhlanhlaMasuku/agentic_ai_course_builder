from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

# Create templates directory
os.makedirs("backend/templates", exist_ok=True)

# Create test interface HTML
TEST_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Course Builder - Test Interface</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, select, textarea { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        button { background: #007bff; color: white; padding: 12px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
        button:hover { background: #0056b3; }
        .result { margin-top: 20px; padding: 20px; background: #f8f9fa; border-radius: 5px; white-space: pre-wrap; }
        .step { margin: 30px 0; padding: 20px; border-left: 4px solid #007bff; background: #f8f9fa; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎓 AI Course Builder Test Interface</h1>
        <p>Create custom courses using AI agents and web scraping</p>
        
        <div class="step">
            <h2>Step 1: Create Course Template</h2>
            <div class="form-group">
                <label>Course Title:</label>
                <input type="text" id="title" placeholder="e.g., Python Machine Learning, Web Development" value="Python Programming">
            </div>
            <div class="form-group">
                <label>Level:</label>
                <select id="level">
                    <option value="beginner">Beginner</option>
                    <option value="intermediate" selected>Intermediate</option>
                    <option value="advanced">Advanced</option>
                </select>
            </div>
            <div class="form-group">
                <label>Duration (months):</label>
                <input type="number" id="duration" min="1" max="12" value="3">
            </div>
            <button onclick="createCourse()">Create Course Template</button>
            <div id="step1Result" class="result"></div>
        </div>

        <div class="step">
            <h2>Step 2: Review & Approve Template</h2>
            <div class="form-group">
                <label>Approval ID (from Step 1):</label>
                <input type="text" id="approvalId" placeholder="Paste approval_id here">
            </div>
            <div class="form-group">
                <label>Modifications (optional):</label>
                <textarea id="modifications" rows="3" placeholder='{"chapters": ["Add more practical examples"]}'></textarea>
            </div>
            <button onclick="approveCourse()">Approve & Generate Content</button>
            <div id="step2Result" class="result"></div>
        </div>

        <div class="step">
            <h2>Step 3: View Generated Course</h2>
            <div class="form-group">
                <label>Course ID (from Step 2):</label>
                <input type="text" id="courseId" placeholder="Paste course_id here">
            </div>
            <button onclick="getCourse()">View Course Content</button>
            <div id="step3Result" class="result"></div>
        </div>
    </div>

    <script>
        async function createCourse() {
            const title = document.getElementById('title').value;
            const level = document.getElementById('level').value;
            const duration = document.getElementById('duration').value;
            
            const resultDiv = document.getElementById('step1Result');
            resultDiv.innerHTML = 'Creating course template...';
            
            try {
                const response = await fetch('/course', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({title, level, duration_months: parseInt(duration)})
                });
                
                const data = await response.json();
                resultDiv.innerHTML = JSON.stringify(data, null, 2);
                
                // Auto-fill approval ID for next step
                if (data.approval_id) {
                    document.getElementById('approvalId').value = data.approval_id;
                }
            } catch (error) {
                resultDiv.innerHTML = 'Error: ' + error;
            }
        }

        async function approveCourse() {
            const approvalId = document.getElementById('approvalId').value;
            const modifications = document.getElementById('modifications').value;
            
            const resultDiv = document.getElementById('step2Result');
            resultDiv.innerHTML = 'Generating course content...';
            
            try {
                const mods = modifications ? JSON.parse(modifications) : {};
                const response = await fetch(`/approve-course/${approvalId}`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({modifications: mods})
                });
                
                const data = await response.json();
                resultDiv.innerHTML = JSON.stringify(data, null, 2);
                
                // Auto-fill course ID for next step
                if (data.course_id) {
                    document.getElementById('courseId').value = data.course_id;
                }
            } catch (error) {
                resultDiv.innerHTML = 'Error: ' + error;
            }
        }

        async function getCourse() {
            const courseId = document.getElementById('courseId').value;
            
            const resultDiv = document.getElementById('step3Result');
            resultDiv.innerHTML = 'Loading course...';
            
            try {
                const response = await fetch(`/course-status/${courseId}`);
                const data = await response.json();
                resultDiv.innerHTML = JSON.stringify(data, null, 2);
            } catch (error) {
                resultDiv.innerHTML = 'Error: ' + error;
            }
        }
    </script>
</body>
</html>
"""

# Write the HTML template
with open("backend/templates/test_interface.html", "w") as f:
    f.write(TEST_HTML)