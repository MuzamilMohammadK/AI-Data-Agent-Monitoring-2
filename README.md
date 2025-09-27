# AI Data Agent Platform

A conversational interface platform where users can upload Excel files and ask complex business questions about their data in natural language. The system analyzes uploaded data and provides answers with relevant charts and tables using GenAI.

## Features
- **File Upload**: Accepts any Excel file format, handles unnamed columns/sheets, dirty/inconsistent data.
- **Natural Language Queries**: AI-powered query processing using OpenAI GPT for understanding user questions.
- **Data Analysis**: Converts Excel to SQL database, executes queries, generates charts and tables.
- **Web Interface**: React frontend for easy interaction.

## Tech Stack
- **Frontend**: React
- **Backend**: Python (FastAPI)
- **Database**: SQLite (dynamic tables per upload)
- **AI**: OpenAI GPT-4 via LangChain

## Setup and Run

### Prerequisites
- Python 3.8+
- Node.js 14+
- OpenAI API Key (set in `backend/.env`)

### Installation
1. Clone the repo: `git clone <repo-url>`
2. Backend:
   ```bash
   cd ai-data-agent/backend
   pip install -r requirements.txt
   ```
3. Frontend:
   ```bash
   cd ai-data-agent/frontend
   npm install
   ```

### Run
1. Start backend: `cd backend && uvicorn main:app --reload --port 8000`
2. Start frontend: `cd frontend && npm start`
3. Open http://localhost:3000

### Usage
- Upload an Excel file.
- Ask questions like "What is the total sales by region?" or "Show me a chart of monthly revenue."
- View responses with tables and charts.

## Deployment
- Frontend: Deploy to Vercel/Netlify.
- Backend: Deploy to Render/Heroku.
- Database: SQLite (file-based, no external DB needed).

## Building Standalone Executable (Windows)
To create a standalone EXE file for Windows distribution:

1. Install Nuitka: `pip install nuitka`
2. Build the executable: `python -m nuitka --onefile --windows-disable-console --enable-plugin=tk-interop --include-data-dir=backend/.env=backend/.env --include-data-dir=frontend/build=frontend/build main.py`
3. The EXE will be generated in the current directory.

Note: Requires Windows environment for building. For cross-platform, consider using PyInstaller or similar.

## GitHub Repo
[Link to GitHub Repo]

## Contact
vikas@bulba.app
