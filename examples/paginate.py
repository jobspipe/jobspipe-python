"""Stream up to 300 Rust jobs across pages, no manual offset bookkeeping.

    JOBSPIPE_API_KEY=jp_live_... python examples/paginate.py
"""

from jobspipe import Jobspipe

client = Jobspipe()

count = 0
for job in client.jobs.iter(description_or=["rust"], page_size=100, max_results=300):
    count += 1
    print(f"{count:3}. {job.job_title} @ {job.company}")

print(f"\nStreamed {count} jobs.")
