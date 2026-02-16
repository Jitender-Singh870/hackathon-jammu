# 🚀 Quick Start Guide

## Get Started in 3 Steps

### Step 1: Setup Backend (5 minutes)

1. **Navigate to backend directory:**
   ```powershell
   cd backend
   ```

2. **Create virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configure OpenAI API Key:**
   - Copy `.env.example` to `.env`
   - Edit `.env` and add your OpenAI API key:
     ```
     OPENAI_API_KEY=sk-your-key-here
     ```

5. **Start the server:**
   ```powershell
   python app.py
   ```

   ✅ You should see:
   ```
   ✓ BERT Evaluator initialized
   ✓ OpenAI Evaluator initialized
   Server running on http://0.0.0.0:5000
   ```

### Step 2: Serve Frontend (1 minute)

Open a **new terminal** window:

```powershell
cd frontend
python -m http.server 8000
```

✅ Frontend will be available at `http://localhost:8000`

### Step 3: Use the App

1. **Open browser:** `http://localhost:8000`
2. **Add a project:** Click "Submit Project"
3. **Fill in details:**
   - Team name
   - Project title
   - Problem statement (be detailed!)
   - Solution (include technical details)
4. **Submit and evaluate**
5. **View results** on the rankings page!

## 🎯 What You Can Do

- ✅ Add hackathon projects
- ✅ AI-powered evaluation (OpenAI + BERT)
- ✅ Multi-criteria scoring
- ✅ Plagiarism detection
- ✅ Automatic rankings
- ✅ Beautiful cyberpunk UI
- ✅ Export/view detailed evaluations

## 🔑 Getting OpenAI API Key

1. Go to https://platform.openai.com/
2. Sign up or log in
3. Navigate to "API Keys"
4. Click "Create new secret key"
5. Copy and paste into `.env` file

**Note:** You'll need credits on your OpenAI account. New accounts get $5 free credit.

## 🧪 Test It Works

Run the test script:

```powershell
cd backend
python test_sample.py
```

This will:
1. Check API health
2. Add a sample project
3. Evaluate it with AI
4. Show you the results

## 💡 Tips

- **Detailed descriptions = Better scores:** The AI evaluates based on clarity and detail
- **Technical specificity matters:** Mention specific technologies and approaches
- **Problem-solution fit:** Make sure your solution clearly addresses the problem
- **Be realistic:** Overly ambitious claims will hurt feasibility scores

## 🐛 Troubleshooting

**Backend won't start?**
- Check Python version: `python --version` (need 3.8+)
- Make sure virtual environment is activated
- Verify all packages installed: `pip list`

**Can't connect to backend?**
- Ensure backend is running on port 5000
- Check firewall settings
- Try accessing `http://localhost:5000/api/health`

**OpenAI errors?**
- Verify API key is correct
- Check you have credits: https://platform.openai.com/usage
- Try the request again (sometimes timeout)

**Models downloading slowly?**
- First run downloads ~500MB of BERT models
- Be patient (5-10 minutes on slow connection)
- Models are cached for future use

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize evaluation criteria in `backend/config.py`
- Train custom model with your data (see `train_model.py`)
- Modify UI theme in `frontend/styles.css`

## 🎨 Screenshots

Check out the beautiful UI:
- **Home:** Rankings dashboard with animated cards
- **Projects:** Manage all submissions
- **Details:** Comprehensive evaluation breakdown
- **Add:** Clean, intuitive submission form

---

**Need help?** Check the README or review the console logs for errors.

**Enjoying it?** ⭐ Star the repo and share with your hackathon community!
