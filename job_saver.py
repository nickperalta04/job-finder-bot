"""
Tool 4: Job Saver
Saves bookmarked job listings to a CSV for later review.
"""

import csv
import os
from datetime import datetime


SAVED_JOBS_PATH = "logs/saved_jobs.csv"
FIELDNAMES = ["date_saved", "title", "company", "location", "url", "notes"]


def save_job_tool(title: str, company: str, location: str, url: str, notes: str = "") -> str:
    """
    Save a job posting to the saved_jobs CSV.
    Returns a confirmation message.
    """
    os.makedirs("logs", exist_ok=True)

    file_exists = os.path.exists(SAVED_JOBS_PATH)

    try:
        with open(SAVED_JOBS_PATH, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            if not file_exists:
                writer.writeheader()
            writer.writerow({
                "date_saved": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "title": title,
                "company": company,
                "location": location,
                "url": url,
                "notes": notes,
            })

        return (
            f"✅ **Saved!** *{title}* at **{company}** has been added to your job list.\n"
            f"📁 You can find all saved jobs in `logs/saved_jobs.csv`.\n"
            f"_You currently have {_count_saved_jobs()} saved job(s)._"
        )
    except Exception as e:
        return f"⚠️ Couldn't save the job: {e}"


def _count_saved_jobs() -> int:
    """Count rows in the saved jobs CSV."""
    if not os.path.exists(SAVED_JOBS_PATH):
        return 0
    try:
        with open(SAVED_JOBS_PATH, "r", encoding="utf-8") as f:
            return sum(1 for row in csv.DictReader(f))
    except Exception:
        return 0


def get_saved_jobs() -> str:
    """Return all saved jobs as a formatted string."""
    if not os.path.exists(SAVED_JOBS_PATH):
        return "You haven't saved any jobs yet. Ask me to search for jobs and then say 'save this one'!"

    jobs = []
    try:
        with open(SAVED_JOBS_PATH, "r", encoding="utf-8") as f:
            jobs = list(csv.DictReader(f))
    except Exception as e:
        return f"⚠️ Error reading saved jobs: {e}"

    if not jobs:
        return "No saved jobs yet."

    lines = [f"**📋 Your Saved Jobs ({len(jobs)} total):**\n"]
    for i, job in enumerate(jobs, 1):
        lines.append(
            f"**{i}. {job['title']}** — {job['company']}\n"
            f"   📍 {job['location']}  |  🗓 Saved {job['date_saved']}\n"
            f"   🔗 {job['url']}\n"
            + (f"   📝 Notes: {job['notes']}\n" if job.get("notes") else "")
        )
    return "\n".join(lines)
