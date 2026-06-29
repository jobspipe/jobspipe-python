"""Detect the tech stack of a website.

    JOBSPIPE_API_KEY=jp_live_... python examples/tech_stack.py stripe.com
"""

import sys

from jobspipe import Jobspipe

domain = sys.argv[1] if len(sys.argv) > 1 else "stripe.com"

client = Jobspipe()
scan = client.stack.scan(domain)

print(f"{scan.domain}  (HTTP {scan.http_status}, scanned {scan.scanned_at})\n")
for tech in sorted(scan.detected, key=lambda t: -t.confidence):
    print(f"  {tech.confidence:>3.0f}%  {tech.name:<24} {', '.join(tech.categories)}")
