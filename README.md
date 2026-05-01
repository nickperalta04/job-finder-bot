# 🔭 Job Finder Bot

> An AI-powered job search assistant built with LangChain and Google Gemini. Upload your resume, set your criteria, and let the bot search live job postings, evaluate your fit, and save your favorites — all through a conversational Gradio interface.

[![Live Demo](https://img.shields.io/badge/🤗%20Hugging%20Face-Live%20Demo-yellow)](https://huggingface.co/spaces/YOUR_USERNAME/job-finder-bot)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![LangChain](https://img.shields.io/badge/LangChain-0.2+-green)](https://langchain.com)
[![Gradio](https://img.shields.io/badge/Gradio-4.0+-orange)](https://gradio.app)

---

## Overview

Job Finder Bot is a conversational AI assistant that helps early-career job seekers — people targeting entry-level roles in software, data analysis, business, and sales — cut through the noise of modern job hunting. You describe what you want in plain English, upload your resume, and the bot handles the rest: searching live job boards, checking your resume fit, filtering results against your personal criteria, and bookmarking your favorites.

**Who is this for?** Recent graduates and career changers who find job searching overwhelming, repetitive, and hard to personalize at scale.

---

## The Problem

Job searching in 2024 is broken. Candidates spend hours manually searching Indeed and LinkedIn, copy-pasting their resume into "fit analyzers," and maintaining spreadsheets of interesting roles. The process is especially painful for entry-level candidates who face broad job boards that mix junior and senior roles, and have no easy way to filter by their actual qualifications.

This bot solves that by combining three things that usually require separate tools: live job discovery, resume-aware fit analysis, and personal criteria filtering — all in one conversational interface that remembers context across turns.

---

## How It Works

```
User Message
     │
     ▼
┌─────────────────────────────────┐
│     LangChain Tool-Calling      │
│          Agent (Gemini)         │
└──────┬──────┬──────┬────────────┘
       │      │      │      │
       ▼      ▼      ▼      ▼
  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
  │ Search │ │Resume  │ │Criteria│ │  Save  │
  │  Jobs  │ │  RAG   │ │Filter  │ │  Job   │
  │        │ │        │ │        │ │  CSV   │
  │Adzuna  │ │FAISS + │ │criteria│ │logs/   │
  │  API   │ │Gemini  │ │.yaml   │ │saved_  │
  │        │ │Embeds  │ │  LLM   │ │jobs.csv│
  └────────┘ └────────┘ └────────┘ └────────┘
```

### Tool Routing Logic

The Gemini agent decides which tool(s) to call based on intent:

| User says... | Agent routes to... |
|---|---|
| "Find Python jobs in Austin" | `search_jobs` |
| "Do I qualify for this role?" | `analyze_resume` |
| "Filter these by my criteria" | `filter_jobs_by_criteria` |
| "Save that second one" | `save_job` |

### The 4 Tools

1. **`search_jobs`** — Hits the [SerpApi Google Jobs API](https://serpapi.com/google-jobs-api) which aggregates postings from Indeed, LinkedIn, Glassdoor, and more. Parses title, company, location, salary, work type (remote/hybrid), benefits highlights, and a direct apply link.

2. **`analyze_resume`** — Runs retrieval-augmented generation (RAG) over your uploaded PDF resume using FAISS vector search + Google Embeddings. Answers questions like "what's my strongest skill?" or "do I qualify for this data engineer role?"

3. **`filter_jobs_by_criteria`** — Loads your personal `criteria.yaml` file (min salary, preferred remote/hybrid, keywords to avoid, target roles) and uses the LLM to score each job result as ✅ Great fit / ⚠️ Partial fit / ❌ Poor fit.

4. **`save_job`** — Appends a bookmarked job to `logs/saved_jobs.csv` with timestamp, title, company, location, URL, and optional notes. Also doubles as conversation logging to `logs/conversations.jsonl`.

---

## Sample Conversations

### Tool 1: Job Search
```
User: Find me entry-level data analyst jobs in Seattle

Bot: Found 4,312 total listings — here are the top 5:

1. **Data Analyst I** 
   🏢 Amazon  |  📍 Seattle, WA  |  💰 $72,000 – $98,000/yr
   _Analyze large datasets to drive business decisions across our logistics team..._
   🔗 Apply here

2. **Junior Business Analyst**
   🏢 Expedia Group  |  📍 Seattle, WA  |  💰 $65,000 – $80,000/yr
   ...

Want me to filter these against your criteria, or check your resume fit?
```

### Tool 2: Resume Analysis
```
User: Do I have the right skills for a data analyst role?

Bot: Based on your resume, you have several strong qualifications for data analyst positions:
- You have experience with Python and SQL, which are the most commonly required skills
- Your internship at [Company] involved working with Excel dashboards and reporting
- However, I don't see any mention of Tableau or Power BI — these appear in ~60% of 
  the analyst postings we've been looking at. Consider highlighting any exposure or 
  adding a quick certification.
```

### Tool 3: Criteria Filtering
```
User: Filter those Seattle results against my criteria

Bot: **Your active criteria:**
- 🎯 Target roles: data analyst, business analyst...
- 💰 Min salary: $45,000
- 📍 Location pref: remote, hybrid

1. **Data Analyst I at Amazon** — ✅ Great fit
   Salary is well above your minimum, role matches target list, and hybrid work is available.

2. **Senior Data Analyst at Boeing** — ❌ Poor fit
   "Senior" is in your avoid keywords — this likely requires 5+ years of experience.
```

### Tool 4: Job Saving
```
User: Save the first Amazon one

Bot: ✅ Saved! "Data Analyst I" at Amazon has been added to your job list.
📁 You can find all saved jobs in logs/saved_jobs.csv
You currently have 3 saved job(s).
```

---

## Key Findings / What I Learned

**What surprised me:** LangChain's tool-calling agent is remarkably good at extracting implicit intent. When a user says "find me something remote in data," it correctly infers `query="data analyst"` and `location="USA"` with remote preference — without explicit instructions in the tool signature. The Gemini model handles ambiguous routing gracefully.

**What was harder than expected:** FAISS vector search quality depends heavily on chunk size and overlap. Initial chunking at 1000 characters produced poor resume retrieval (it would return irrelevant sections). Reducing to 500-character chunks with 80-character overlap significantly improved relevance. Another challenge was Adzuna's salary data — many listings omit it entirely, so the criteria filter has to gracefully handle missing fields.

**What I'd do differently:** Add a structured "job card" memory so the agent can reference previous results by number ("save the third one") without re-searching. I'd also add email notifications when new jobs matching criteria are posted, using a scheduled cron job.

---

## How to Run

### Prerequisites
- Python 3.10+
- A [Google Gemini API key](https://aistudio.google.com/app/apikey) (free)
- A [SerpApi key](https://serpapi.com/users/sign_up) (free, 100 searches/month, no credit card)

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/job-finder-bot
cd job-finder-bot

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API keys
cp .env.example .env
# Edit .env with your Gemini and Adzuna keys

# 5. (Optional) Edit your job criteria
nano data/criteria.yaml

# 6. Launch the app
python app.py
```

Then open [http://localhost:7860](http://localhost:7860) in your browser.

### Upload Your Resume
Use the **📄 Upload Resume** panel in the sidebar to upload your PDF. The bot will automatically index it for analysis.

---

## Deploying to Hugging Face Spaces

```bash
# Install Hugging Face CLI
pip install huggingface_hub

# Login
huggingface-cli login

# Create a new Space (select "Gradio" type)
# Then push your repo:
git remote add space https://huggingface.co/spaces/YOUR_USERNAME/job-finder-bot
git push space main
```

Add your API keys as **Secrets** in the Space settings (Settings → Repository secrets). Never hardcode keys.

---

## Project Structure

```
job-finder-bot/
├── app.py              # Gradio UI + chat interface
├── agent.py            # LangChain agent + tool wiring
├── tools/
│   ├── job_search.py   # Tool 1: Adzuna API search
│   ├── resume_rag.py   # Tool 2: PDF resume RAG
│   ├── criteria.py     # Tool 3: Criteria filter
│   └── job_saver.py    # Tool 4: Save to CSV
├── data/
│   └── criteria.yaml   # Your personal job preferences
├── logs/               # Auto-created at runtime
│   ├── conversations.jsonl
│   └── saved_jobs.csv
├── requirements.txt
├── .env.example
└── README.md
```

---

## Who Would Care

This tool is built for **early-career job seekers** — recent graduates, bootcamp alumni, and career changers targeting their first professional role. It's particularly useful for people applying to 50+ positions who need to move fast without losing personalization. Recruiters or career coaches could also use it to help clients run targeted searches. Anyone who has spent a Saturday afternoon manually searching job boards and copy-pasting their resume will immediately see the value.
