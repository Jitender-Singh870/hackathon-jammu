"""
Sample test script to verify the evaluation system works correctly.
"""

import requests
import json
import time

API_URL = "http://localhost:5000/api"

def test_health():
    """Test if the API is running."""
    print("🔍 Testing API health...")
    try:
        response = requests.get(f"{API_URL}/health")
        data = response.json()
        print(f"✓ API is healthy!")
        print(f"  - BERT Available: {data['bert_available']}")
        print(f"  - OpenAI Available: {data['openai_available']}")
        return True
    except Exception as e:
        print(f"✗ API health check failed: {e}")
        return False

def test_add_project():
    """Test adding a sample project."""
    print("\n📝 Testing project submission...")
    
    sample_project = {
        "team_name": "Test Team Alpha",
        "project_title": "Smart Campus Navigation",
        "category": "AI/ML",
        "problem_statement": """
        Students and visitors on large university campuses often struggle to navigate 
        between buildings, find available study spaces, and locate campus resources. 
        Current solutions like static maps are outdated and don't provide real-time 
        information about space availability or optimal routes.
        """,
        "solution": """
        We propose a mobile application that uses computer vision and machine learning 
        to provide augmented reality navigation on campus. The app will:
        
        1. Use AR to overlay directional arrows on the camera view
        2. Integrate with IoT sensors to show real-time room availability
        3. Provide optimal routes based on current building occupancy
        4. Include features like class schedule integration and friend location sharing
        5. Use historical data to predict busy times and suggest alternative routes
        
        Technology stack: React Native, TensorFlow Lite, ARCore/ARKit, Firebase, 
        Node.js backend with Express, and MongoDB for data storage.
        
        The solution addresses the core problem by providing intuitive, real-time 
        navigation while also adding value through smart features like availability 
        predictions and social integration.
        """
    }
    
    try:
        response = requests.post(
            f"{API_URL}/projects",
            json=sample_project,
            headers={"Content-Type": "application/json"}
        )
        data = response.json()
        
        if data['success']:
            project_id = data['project']['id']
            print(f"✓ Project added successfully! ID: {project_id}")
            return project_id
        else:
            print(f"✗ Failed to add project: {data.get('error')}")
            return None
    except Exception as e:
        print(f"✗ Error adding project: {e}")
        return None

def test_evaluate_project(project_id):
    """Test evaluating a project."""
    print(f"\n🤖 Testing project evaluation (ID: {project_id})...")
    print("   This may take 30-60 seconds...")
    
    try:
        response = requests.post(f"{API_URL}/projects/{project_id}/evaluate")
        data = response.json()
        
        if data['success']:
            print("✓ Project evaluated successfully!")
            
            evaluation = data['evaluation']
            print(f"\n📊 Evaluation Results:")
            print(f"   Overall Score: {evaluation['final_score']:.2f}/10")
            
            if evaluation.get('combined_scores'):
                print(f"\n   Category Scores:")
                for category, score in evaluation['combined_scores'].items():
                    if category != 'overall':
                        print(f"   - {category.title()}: {score:.2f}/10")
            
            if evaluation.get('plagiarism_check'):
                plag = evaluation['plagiarism_check']
                print(f"\n   Originality Score: {plag['originality_score']:.2f}/10")
                print(f"   Plagiarism Risk: {plag['plagiarism_risk']*100:.0f}%")
            
            return True
        else:
            print(f"✗ Evaluation failed: {data.get('error')}")
            return False
    except Exception as e:
        print(f"✗ Error during evaluation: {e}")
        return False

def test_get_rankings():
    """Test getting rankings."""
    print("\n🏆 Testing rankings retrieval...")
    
    try:
        response = requests.get(f"{API_URL}/rankings")
        data = response.json()
        
        if data['success']:
            rankings = data['rankings']
            print(f"✓ Retrieved {len(rankings)} ranked projects")
            
            for i, project in enumerate(rankings[:3], 1):
                print(f"\n   Rank {i}: {project['project_title']}")
                print(f"   Team: {project['team_name']}")
                print(f"   Score: {project['evaluation']['final_score']:.2f}/10")
            
            return True
        else:
            print(f"✗ Failed to get rankings: {data.get('error')}")
            return False
    except Exception as e:
        print(f"✗ Error getting rankings: {e}")
        return False

def main():
    print("=" * 60)
    print("🚀 HackEval Testing Suite")
    print("=" * 60)
    
    # Test 1: Health Check
    if not test_health():
        print("\n❌ Cannot proceed - API is not running!")
        print("   Please start the backend server first:")
        print("   cd backend && python app.py")
        return
    
    # Test 2: Add Project
    project_id = test_add_project()
    if not project_id:
        print("\n❌ Testing stopped - Could not add project")
        return
    
    # Test 3: Evaluate Project
    time.sleep(1)  # Brief pause
    if not test_evaluate_project(project_id):
        print("\n❌ Testing stopped - Evaluation failed")
        return
    
    # Test 4: Get Rankings
    time.sleep(1)
    test_get_rankings()
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)
    print(f"\n🌐 View the project in browser:")
    print(f"   http://localhost:8000/project.html?id={project_id}")
    print(f"\n📊 View rankings:")
    print(f"   http://localhost:8000/index.html")

if __name__ == "__main__":
    main()
