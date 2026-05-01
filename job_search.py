"""
Tool 1: Job Search via SerpApi — Google Jobs API
Fetches live job postings aggregated from Google Jobs
(which pulls from Indeed, LinkedIn, Glassdoor, and more).

API Docs: https://serpapi.com/google-jobs-api
Sign up free (100 searches/month): https://serpapi.com/users/sign_up
"""

import requests
import os
from dotenv import load_dotenv

load_dotenv()

SERPAPI_BASE = "https://serpapi.com/search"


def search_jobs_tool(query: str, location: str = "United States", results_count: int = 5) -> str:
    """
    Search Google Jobs via SerpApi for live job postings.
    Returns a formatted string of results for the LLM to present.

    Args:
        query:         Job title or keywords (e.g. "entry level data analyst")
        location:      City, state, or country (e.g. "Seattle, WA" or "Remote")
        results_count: How many results to show (max 10)
    """
    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        return (
            "⚠️ SerpApi key is not configured. "
            "Please add SERPAPI_KEY to your .env file. "
            "Sign up for a free key (100 searches/month) at https://serpapi.com/users/sign_up"
        )

    # Build the query — prepend "entry level" if not already specified
    search_query = query
    entry_level_terms = ["entry", "junior", "associate", "new grad", "intern"]
    if not any(term in query.lower() for term in entry_level_terms):
        search_query = f"entry level {query}"

    params = {
        "engine": "google_jobs",
        "q": search_query,
        "location": location,
        "api_key": api_key,
        "hl": "en",
        "gl": "us",
    }

    # Add remote chip filter if user wants remote
    chips = _build_chips(location)
    if chips:
        params["chips"] = chips

    try:
        response = requests.get(SERPAPI_BASE, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.Timeout:
        return "⚠️ The job search timed out. Please try again."
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            return "⚠️ Invalid SerpApi key. Check your SERPAPI_KEY in .env."
        if response.status_code == 429:
            return "⚠️ SerpApi rate limit reached (100/month on free tier). Consider upgrading."
        return f"⚠️ SerpApi error ({response.status_code}): {e}"
    except Exception as e:
        return f"⚠️ Unexpected error during job search: {e}"

    if "error" in data:
        return f"⚠️ SerpApi returned an error: {data['error']}"

    jobs = data.get("jobs_results", [])

    if not jobs:
        return (
            f"No jobs found for **'{search_query}'** in **{location}**.\n"
            "Try:\n"
            "- Broader keywords (e.g. 'analyst' instead of 'data analyst intern')\n"
            "- A different location (e.g. 'United States' or 'Remote')\n"
            "- Removing 'entry level' if the field is competitive"
        )

    shown = jobs[:min(results_count, len(jobs), 10)]
    lines = [f"Found **{len(shown)}** jobs for **'{search_query}'** in **{location}**:\n"]

    for i, job in enumerate(shown, 1):
        title        = job.get("title", "Unknown Title")
        company      = job.get("company_name", "Unknown Company")
        location_str = job.get("location", "Location not listed")
        via          = job.get("via", "")
        description  = job.get("description", "")[:220].strip()
        job_id       = job.get("job_id", "")

        # Salary from highlights
        salary_str = "💰 Salary not listed"
        highlights = job.get("job_highlights", [])
        for highlight in highlights:
            if highlight.get("title") == "Compensation":
                items = highlight.get("items", [])
                if items:
                    salary_str = f"💰 {items[0]}"
                    break

        # Benefits snippet
        benefits_str = ""
        for highlight in highlights:
            if highlight.get("title") == "Benefits":
                items = highlight.get("items", [])
                if items:
                    benefits_str = f"   ✨ Benefits: {', '.join(items[:3])}\n"
                break

        # Work type (Remote / Hybrid / On-site) from extensions
        work_type = ""
        extensions = job.get("extensions", [])
        for ext in extensions:
            if any(w in ext.lower() for w in ["remote", "hybrid", "on-site", "on site"]):
                work_type = f" · 🏠 {ext}"
                break

        # Apply link
        apply_url = ""
        related_links = job.get("related_links", [])
        if related_links:
            apply_url = related_links[0].get("link", "")
        if not apply_url and job_id:
            apply_url = f"https://www.google.com/search?q={requests.utils.quote(title+' '+company)}&ibp=htl;jobs"

        link_text = f"🔗 [Apply / View listing]({apply_url})" if apply_url else "🔗 No direct link available"
        via_text  = f"  _(via {via})_" if via else ""

        lines.append(
            f"**{i}. {title}**{via_text}\n"
            f"   🏢 {company}  |  📍 {location_str}{work_type}\n"
            f"   {salary_str}\n"
            f"{benefits_str}"
            f"   _{description}..._\n"
            f"   {link_text}\n"
        )

    lines.append(
        "\n_Want me to **filter** these against your criteria, "
        "**check your resume fit** for one, or **save** any to your list?_"
    )
    return "\n".join(lines)


def _build_chips(location: str) -> str:
    """Add Google Jobs chips filter for remote if requested."""
    if "remote" in location.lower():
        return "employment_type:FULLTIME,date_posted:month"
    return ""
