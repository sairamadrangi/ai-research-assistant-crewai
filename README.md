# 🔎 AI Research Assistant – Multi-Agent System

An AI research team built with **CrewAI**. Enter any topic and four specialised agents
work together, one after another, to produce a sourced research report that you can
read in the browser and download as a PDF.

## ✨ Features
- Four collaborating AI agents (sequential workflow)
- Live web search with the Serper (Google) API
- Fact-checking of key claims before the report is written
- Source titles and clickable links
- Real-time agent status (Waiting → Working → Completed)
- Professional PDF export with clickable references
- Clean Streamlit interface

## 🤖 The Four Agents
| Agent | Job |
|---|---|
| **Research Agent** | Searches the web and collects information with source titles and URLs |
| **Analysis Agent** | Finds key findings, compares perspectives and extracts insights |
| **Fact-Checker Agent** | Verifies important claims with new searches and flags weak ones |
| **Report Writer Agent** | Writes the final structured report with references |

**Workflow:** Topic → Research → Analysis → Fact-Check → Report → PDF

## 🛠️ Tech Stack
Python · CrewAI · Google Gemini · Serper API · Streamlit · ReportLab

## 📁 Project Structure
```
AI_Research_Assistant/
├── app.py             # Streamlit user interface
├── agents.py          # Gemini LLM setup + the 4 agents
├── tasks.py           # The 4 tasks (outputs are shared between agents)
├── crew.py            # Builds and runs the crew, tracks agent status
├── pdf_generator.py   # Creates the PDF report with ReportLab
├── check_setup.py     # Tests your API keys
├── requirements.txt   # Dependencies
├── .env.example       # Template for your API keys
└── .gitignore
```

## 🚀 Installation (Windows PowerShell)
```powershell
# 1. Check Python (3.10 - 3.13 required)
python --version

# 2. Download the project and open its folder
git clone https://github.com/<your-username>/ai-research-assistant-crewai.git
cd ai-research-assistant-crewai

# 3. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1
#   (if blocked: Set-ExecutionPolicy -Scope Process Bypass)

# 4. Install dependencies
pip install -r requirements.txt
```

## 🔑 API Keys
1. Copy `.env.example` to a new file named `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Open `.env` and add your keys:
   - **Gemini:** https://aistudio.google.com/apikey
   - **Serper:** https://serper.dev

> ⚠️ Never upload your `.env` file. It is already listed in `.gitignore`.

### Changing the model
The model name is set in `.env` (`GEMINI_MODEL`). If Google retires a model, pick a
current one from https://ai.google.dev/gemini-api/docs/models and update that line.

## ✅ Test Your Setup
```powershell
python check_setup.py
```
You should see `OK` for both Serper and Gemini.

## ▶️ Run the App
```powershell
streamlit run app.py
```
Then:
1. Enter a research topic, e.g. `Electric vehicle market trends in 2026`
2. Click **Generate Research Report**
3. Watch the four agents work
4. Read the report, check the sources, and click **Download PDF**

## 💡 Tips
- Use a specific topic (e.g. "Impact of AI on healthcare diagnostics") rather than a broad one like "AI".
- Only one research run can happen at a time.
- A report can take a few minutes because every agent makes several searches and LLM calls.

## 🩺 Troubleshooting
| Problem | Fix |
|---|---|
| `Authentication failed` | Check the keys in `.env` and run `python check_setup.py` |
| `Model unavailable or retired` | Update `GEMINI_MODEL` in `.env` |
| `Rate limit or quota reached` | Wait a minute and try again (free-tier limits) |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt` |

## 🔒 Security
- API keys live only in `.env`, which is never committed.
- If a key is ever exposed, delete it in the provider's dashboard and create a new one.

## 📄 License
Free to use for learning and personal projects.
