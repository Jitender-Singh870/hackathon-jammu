# 🚀 HackEval - AI-Powered Hackathon Project Evaluator

An intelligent pre-selection system for hackathon projects that uses **OpenAI GPT** and **DistilBERT/RoBERTa** models to evaluate submissions across multiple criteria including uniqueness, clarity, relevancy, feasibility, and potential impact.

![HackEval](https://img.shields.io/badge/AI-Powered-00f3ff?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge)
![Flask](https://img.shields.io/badge/Flask-3.0-green?style=for-the-badge)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Transformers-yellow?style=for-the-badge)

## ✨ Features

### 🤖 Dual AI Evaluation System
- **OpenAI GPT Integration**: Natural language understanding for comprehensive project analysis
- **BERT-Based Evaluation**: DistilBERT/RoBERTa models for semantic analysis and scoring
- **Plagiarism Detection**: Checks for existing similar projects and originality
- **Multi-Criteria Scoring**: Evaluates on 5 key dimensions

### 📊 Evaluation Criteria
1. **Uniqueness** (20%) - Innovation and originality of the idea
2. **Clarity** (20%) - How well the problem and solution are articulated
3. **Relevancy** (20%) - How well the solution addresses the problem
4. **Feasibility** (20%) - Practicality and implementability
5. **Potential** (20%) - Impact and scalability potential

### 🎨 Modern Technological UI
- Cyberpunk-inspired design with animated backgrounds
- Real-time rankings dashboard
- Project management interface
- Responsive and mobile-friendly
- Smooth animations and transitions

## 📋 Prerequisites

- Python 3.8 or higher
- Node.js (optional, for serving frontend)
- OpenAI API key
- 4GB+ RAM (for running BERT models)
- Modern web browser

## 🛠️ Installation

### 1. Clone the Repository

```powershell
git clone <your-repo-url>
cd "New one"
```

### 2. Backend Setup

#### Create and activate virtual environment

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### Install dependencies

```powershell
pip install -r requirements.txt
```

#### Configure environment variables

Create a `.env` file in the `backend` directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
MODEL_PATH=./models/trained_evaluator
```

To get an OpenAI API key:
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys
4. Create a new secret key

### 3. Download Pre-trained Models

The BERT models will be automatically downloaded on first run. However, you can pre-download them:

```powershell
python -c "from transformers import AutoTokenizer, AutoModel; AutoTokenizer.from_pretrained('distilbert-base-uncased'); AutoModel.from_pretrained('distilbert-base-uncased')"
```

### 4. Initialize Database

The database (JSON-based) will be created automatically on first run. The directory structure will be:

```
backend/
  data/
    projects.json
```

## 🚀 Running the Application

### Start the Backend Server

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python app.py
```

The API server will start on `http://localhost:5000`

You should see:
```
============================================================
🚀 Hackathon Project Evaluator API
============================================================
Server running on http://0.0.0.0:5000
Health check: http://0.0.0.0:5000/api/health
============================================================

✓ BERT Evaluator initialized
✓ OpenAI Evaluator initialized
```

### Serve the Frontend

#### Option 1: Using Python HTTP Server

```powershell
cd frontend
python -m http.server 8000
```

Then open `http://localhost:8000` in your browser.

#### Option 2: Using VS Code Live Server

1. Install the "Live Server" extension in VS Code
2. Right-click on `frontend/index.html`
3. Select "Open with Live Server"

#### Option 3: Direct File Access

Simply open `frontend/index.html` in your web browser. Note: CORS might be an issue with this method.

## 📖 Usage Guide

### Adding a Project

1. Navigate to **Add Project** page
2. Fill in:
   - Team Name
   - Project Title
   - Category
   - Problem Statement (detailed description)
   - Proposed Solution (technical details)
3. Click **Submit Project**

### Evaluating a Project

1. Go to **All Projects** page
2. Find your project
3. Click **Evaluate Now**
4. Wait 30-60 seconds for AI analysis
5. View comprehensive evaluation results

### Viewing Rankings

1. Home page shows top-ranked evaluated projects
2. Projects ranked by combined AI scores
3. Click **View Details** to see full evaluation breakdown

## 🔧 API Documentation

### Health Check
```
GET /api/health
```

### Get All Projects
```
GET /api/projects
```

### Get Single Project
```
GET /api/projects/{id}
```

### Add Project
```
POST /api/projects
Content-Type: application/json

{
  "team_name": "Team Alpha",
  "project_title": "AI Assistant",
  "problem_statement": "...",
  "solution": "...",
  "category": "AI/ML"
}
```

### Evaluate Project
```
POST /api/projects/{id}/evaluate
```

### Get Rankings
```
GET /api/rankings
```

### Delete Project
```
DELETE /api/projects/{id}
```

## 🧪 Testing the System

### 1. Test with Sample Project

```powershell
# From backend directory
python test_sample.py
```

This will add a sample project and evaluate it.

### 2. Manual Testing

1. Add a project through the UI
2. Evaluate it
3. Check the rankings
4. View the detailed evaluation

## 🎨 Customization

### Changing Evaluation Weights

Edit `backend/config.py`:

```python
EVALUATION_CATEGORIES = {
    'uniqueness': {'weight': 0.25, 'description': '...'},
    'clarity': {'weight': 0.20, 'description': '...'},
    # ... adjust weights (must sum to 1.0)
}
```

### Switching to RoBERTa

Edit `backend/config.py`:

```python
MODEL_NAME = 'roberta-base'  # Instead of 'distilbert-base-uncased'
```

### Customizing UI Theme

Edit `frontend/styles.css`:

```css
:root {
    --primary-color: #00f3ff;  /* Change primary color */
    --secondary-color: #ff00ff; /* Change secondary color */
    /* ... other colors */
}
```

## 📊 Model Training (Optional)

To fine-tune the BERT model on your own hackathon data:

1. Prepare training data in the format:
```json
[
  {
    "problem": "...",
    "solution": "...",
    "scores": {
      "uniqueness": 8.5,
      "clarity": 9.0,
      "relevancy": 8.0,
      "feasibility": 7.5,
      "potential": 8.0
    }
  }
]
```

2. Place data in `backend/data/training_data.json`

3. Run training script:
```powershell
python backend/train_model.py
```

## 🐛 Troubleshooting

### BERT Model Not Loading
- Ensure you have enough RAM (4GB+)
- Check internet connection for model download
- Try using a smaller model like `distilbert-base-uncased`

### OpenAI API Errors
- Verify your API key in `.env`
- Check your OpenAI account has credits
- Ensure you're using the correct model name

### CORS Errors
- Make sure backend is running on port 5000
- Check that CORS is enabled in `app.py`
- Use proper HTTP server (not direct file access)

### Port Already in Use
```powershell
# Change port in backend/config.py
PORT = 5001  # Use different port
```

## 📁 Project Structure

```
hackathon/
├── backend/
│   ├── app.py                 # Flask API server
│   ├── config.py              # Configuration
│   ├── openai_evaluator.py    # OpenAI integration
│   ├── bert_evaluator.py      # BERT model evaluator
│   ├── project_manager.py     # Data management
│   ├── requirements.txt       # Python dependencies
│   ├── .env                   # Environment variables
│   └── data/
│       └── projects.json      # Projects database
├── frontend/
│   ├── index.html            # Home/Rankings page
│   ├── projects.html         # All projects page
│   ├── add-project.html      # Add project form
│   ├── project.html          # Project details page
│   ├── styles.css            # Styling
│   └── app.js                # Frontend logic
└── README.md
```

## 🌟 Features Roadmap

- [ ] User authentication and team accounts
- [ ] Export evaluations to PDF
- [ ] Batch evaluation of multiple projects
- [ ] Custom evaluation criteria
- [ ] Integration with GitHub for code analysis
- [ ] Advanced plagiarism detection with code similarity
- [ ] Machine learning model training on historical data

## 📄 License

MIT License - feel free to use this for your hackathons!

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 💬 Support

If you encounter any issues:
1. Check the troubleshooting section
2. Review console logs for errors
3. Ensure all dependencies are installed
4. Verify API keys are correct

## 🙏 Acknowledgments

- OpenAI for GPT models
- HuggingFace for transformer models
- Flask community
- All hackathon organizers and participants

---

**Built with ❤️ for the hackathon community**

Made by: Your Team Name
Date: February 2026
