"""
Tool 3: Criteria Manager
Loads user job preferences from criteria.yaml and uses an LLM
to filter/score job results against those preferences.
"""

import os
import yaml
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

DEFAULT_CRITERIA_PATH = "data/criteria.yaml"

DEFAULT_CRITERIA = {
    "target_roles": [
        "software engineer", "software developer", "data analyst",
        "business analyst", "sales representative", "account executive",
        "project coordinator", "operations analyst", "product analyst",
    ],
    "experience_level": ["entry-level", "junior", "associate", "new grad", "0-2 years"],
    "min_salary": 45000,
    "preferred_locations": ["remote", "hybrid"],
    "avoid_keywords": ["senior", "lead", "principal", "director", "10+ years", "7+ years", "5+ years"],
    "preferred_industries": ["tech", "software", "finance", "consulting", "retail", "healthcare"],
    "notes": "Open to relocation for the right opportunity. Prefer companies with growth potential."
}


class CriteriaManager:
    def __init__(self, criteria_path: str = DEFAULT_CRITERIA_PATH):
        self.criteria_path = criteria_path
        self.criteria = self._load_criteria()
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.1,
        )

    def _load_criteria(self) -> dict:
        """Load criteria from YAML, falling back to defaults."""
        if os.path.exists(self.criteria_path):
            try:
                with open(self.criteria_path, "r") as f:
                    loaded = yaml.safe_load(f)
                    if loaded:
                        return loaded
            except Exception as e:
                print(f"Warning: couldn't load criteria.yaml: {e}")
        return DEFAULT_CRITERIA

    def save_criteria(self, criteria: dict):
        """Save updated criteria to YAML."""
        os.makedirs("data", exist_ok=True)
        with open(self.criteria_path, "w") as f:
            yaml.dump(criteria, f, default_flow_style=False)
        self.criteria = criteria

    def filter(self, jobs_text: str) -> str:
        """Use LLM to filter/score jobs against the user's criteria."""
        criteria_str = yaml.dump(self.criteria, default_flow_style=False)

        prompt = f"""You are a job fit evaluator. A user has these job search criteria:

{criteria_str}

Here are the job listings to evaluate:

{jobs_text}

For each job, give a fit rating (✅ Great fit / ⚠️ Partial fit / ❌ Poor fit) and a one-sentence reason.
Flag any jobs that contain avoid_keywords. Highlight jobs that match preferred_locations or are remote/hybrid.
If salary info is available, flag jobs below the min_salary threshold.

Format your response clearly, job by job."""

        try:
            response = self.llm.invoke(prompt)
            criteria_summary = (
                f"**Your active criteria:**\n"
                f"- 🎯 Target roles: {', '.join(self.criteria.get('target_roles', [])[:4])}...\n"
                f"- 💰 Min salary: ${self.criteria.get('min_salary', 'N/A'):,}\n"
                f"- 📍 Location pref: {', '.join(self.criteria.get('preferred_locations', []))}\n"
                f"- 🚫 Avoid: {', '.join(self.criteria.get('avoid_keywords', [])[:3])}...\n\n"
            )
            return criteria_summary + response.content
        except Exception as e:
            return f"⚠️ Error filtering jobs: {e}"

    def get_summary(self) -> str:
        """Return a readable summary of current criteria."""
        c = self.criteria
        return (
            f"**Your current job search criteria:**\n"
            f"- 🎯 Target roles: {', '.join(c.get('target_roles', []))}\n"
            f"- 📊 Experience level: {', '.join(c.get('experience_level', []))}\n"
            f"- 💰 Minimum salary: ${c.get('min_salary', 0):,}/yr\n"
            f"- 📍 Preferred locations: {', '.join(c.get('preferred_locations', []))}\n"
            f"- 🚫 Keywords to avoid: {', '.join(c.get('avoid_keywords', []))}\n"
            f"- 🏭 Preferred industries: {', '.join(c.get('preferred_industries', []))}\n"
            f"- 📝 Notes: {c.get('notes', 'None')}"
        )
