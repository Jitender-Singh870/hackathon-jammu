import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Model Configuration
MODEL_NAME = 'distilbert-base-uncased'  # Can be changed to 'roberta-base'
MODEL_PATH = os.getenv('MODEL_PATH', './models/trained_evaluator')

# Evaluation Categories
EVALUATION_CATEGORIES = {
    'uniqueness': {
        'weight': 0.20,
        'description': 'How unique and innovative is the idea?'
    },
    'clarity': {
        'weight': 0.20,
        'description': 'How clear is the problem statement and solution?'
    },
    'relevancy': {
        'weight': 0.20,
        'description': 'How relevant is the solution to the problem?'
    },
    'feasibility': {
        'weight': 0.20,
        'description': 'How feasible is the implementation?'
    },
    'potential': {
        'weight': 0.20,
        'description': 'What is the potential impact and scalability?'
    }
}

# Server Configuration
HOST = '0.0.0.0'
PORT = 5000
DEBUG = True

# Database (using JSON for simplicity)
PROJECTS_DB = './data/projects.json'
