# Study Buddy AI — Python Project

A beginner-friendly study companion built with Python and Streamlit.

## Features
- Ask for simple explanations of study topics
- Generate practice questions
- Create revision notes
- Build a basic study timetable
- Save study sessions and completed topics locally in `study_progress.json`

## 1. Install Python
Install Python 3.10 or newer. During installation on Windows, select **Add Python to PATH**.

## 2. Open the project folder
Open Command Prompt or the VS Code terminal in this folder.

## 3. Create and activate a virtual environment (recommended)

Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 4. Install the packages
```bash
pip install -r requirements.txt
```

## 5. Run the app
```bash
streamlit run app.py
```
Streamlit will open the app in your browser. If it does not, open the local URL printed in the terminal (usually http://localhost:8501).

## Optional: enable AI-powered answers
The app works in basic offline mode without an API key. To enable AI responses, create an API key in your OpenAI developer account and set it as an environment variable. API usage may incur charges.

Windows PowerShell (current terminal only):
```powershell
$env:OPENAI_API_KEY="your_api_key_here"
streamlit run app.py
```

macOS / Linux:
```bash
export OPENAI_API_KEY="your_api_key_here"
streamlit run app.py
```

Never paste your API key into a public GitHub repository. Do not commit `.env` files or secrets.

## Project structure
```text
study_buddy_agent/
├── app.py
├── requirements.txt
├── README.md
└── study_progress.json   # created automatically after saving progress
```

## How it works
- Streamlit creates the web interface.
- Python functions handle the study tools and save progress.
- When `OPENAI_API_KEY` is set, the app can use an AI model for explanations, quizzes, and revision notes.
- Without a key, it uses built-in starter templates.

## Possible future improvements
- Interactive multiple-choice quizzes with automatic scoring
- PDF notes upload and summarization
- Reminders and weekly progress charts
- Separate student accounts and cloud database storage
