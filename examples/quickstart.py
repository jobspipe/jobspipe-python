"""Search for remote Python jobs posted in the last week.

    JOBSPIPE_API_KEY=jp_live_... python examples/quickstart.py
"""

from jobspipe import Jobspipe

client = Jobspipe()  # reads JOBSPIPE_API_KEY

results = client.jobs.search(
    description_or=["python", "django"],
    job_country_code_or=["US"],
    remote=True,
    posted_at_max_age_days=7,
    limit=10,
    include_total_results=True,
)

print(f"{results.metadata.total_results} total matches\n")
for job in results.data:
    salary = ""
    if job.min_annual_salary_usd:
        salary = f" — ${job.min_annual_salary_usd:,.0f}+"
    print(f"{job.job_title} @ {job.company} ({job.country_code}){salary}")
    print(f"  {job.url}")
