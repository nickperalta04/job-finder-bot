"""
Job Finder Agent — LangChain agent with tool routing.
Uses the modern langchain-core tool-calling approach (no AgentExecutor needed).
Compatible with langchain-core >= 0.2 and langchain-google-genai >= 2.0
"""

import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from tools.job_search import search_jobs_tool
from tools.resume_rag import ResumeRAG
from tools.criteria import CriteriaManager
from tools.job_saver import save_job_tool

load_dotenv()

SYSTEM_PROMPT = """You are a sharp, friendly job search assistant helping an early-career candidate \
find entry-level positions in software, tech, data analysis, business, management, and sales.

You have access to 4 tools:
1. **search_jobs** — Search live job postings via Google Jobs. Use when the user wants to find jobs. \
   Extract a job title/keywords and optionally a location from their message. \
   If no location is given, default to "United States". Always show results clearly with title, company, location, salary (if available), and a link.
2. **analyze_resume** — Answer questions about the user's resume using RAG. Use when asked about qualifications, \
   resume fit, or "do I match this job". If no resume is loaded yet, tell the user to upload their PDF on the sidebar.
3. **filter_jobs_by_criteria** — Apply the user's personal criteria (salary floor, remote preference, \
   job types to avoid, keywords). Use after searching, or when the user says "filter" or "only show me...".
4. **save_job** — Save a job to a CSV file. Use when the user says "save this", "bookmark", or "add to my list".

Guidelines:
- Always be encouraging and action-oriented.
- When showing jobs, format them nicely with bullet points or numbered lists.
- If fewer than 3 results come back, acknowledge it and offer to broaden the search.
- Proactively suggest filtering if many results come back.
- Keep responses concise — no walls of text.
- If the user seems frustrated, empathize and suggest a refined search strategy.
"""


class JobFinderAgent:
    def __init__(self):
        self.resume_rag = ResumeRAG()
        self.criteria_manager = CriteriaManager()
        self.tools = self._build_tools()
        self.tool_map = {t.name: t for t in self.tools}

        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.3,
        ).bind_tools(self.tools)

    def _build_tools(self):
        resume_rag = self.resume_rag
        criteria_manager = self.criteria_manager

        @tool
        def search_jobs(query: str, location: str = "United States", results_count: int = 5) -> str:
            """Search for live job postings on Google Jobs. Use for any request to find, search, or look up jobs."""
            return search_jobs_tool(query, location, results_count)

        @tool
        def analyze_resume(question: str) -> str:
            """Answer questions about the user's resume — qualifications, skills, experience, fit for a role."""
            return resume_rag.query(question)

        @tool
        def filter_jobs_by_criteria(jobs_text: str) -> str:
            """Apply the user's personal job criteria to filter and score a list of jobs."""
            return criteria_manager.filter(jobs_text)

        @tool
        def save_job(title: str, company: str, location: str, url: str, notes: str = "") -> str:
            """Save a job posting to the user's saved jobs list."""
            return save_job_tool(title, company, location, url, notes)

        return [search_jobs, analyze_resume, filter_jobs_by_criteria, save_job]

    def _format_history(self, history: list) -> list:
        """Convert Gradio history tuples → LangChain message objects."""
        messages = []
        for human, ai in history:
            if human:
                messages.append(HumanMessage(content=human))
            if ai:
                messages.append(AIMessage(content=ai))
        return messages

    def run(self, user_input: str, history: list) -> str:
        """Run the agent with an agentic tool-calling loop."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages += self._format_history(history)
        messages.append(HumanMessage(content=user_input))

        # Agentic loop — keep going until the model stops calling tools
        for _ in range(5):  # max 5 iterations
            response = self.llm.invoke(messages)
            messages.append(response)

            # If no tool calls, we have the final answer
            if not response.tool_calls:
                return response.content

            # Execute each tool call and feed results back
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                tool_id   = tool_call["id"]

                if tool_name in self.tool_map:
                    try:
                        result = self.tool_map[tool_name].invoke(tool_args)
                    except Exception as e:
                        result = f"Tool error: {e}"
                else:
                    result = f"Unknown tool: {tool_name}"

                messages.append(ToolMessage(content=str(result), tool_call_id=tool_id))

        return "I ran into an issue completing your request. Please try again."

    def load_resume(self, file_path: str):
        """Load a resume PDF into the RAG system."""
        self.resume_rag.load(file_path)
