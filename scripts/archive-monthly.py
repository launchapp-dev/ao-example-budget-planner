#!/usr/bin/env python3
"""
Archive monthly report data to data/history/ for trend analysis.
Copies data/monthly-report-data.json to data/history/monthly-<YYYY-MM>.json
"""
import json
import os
import shutil
from datetime import datetime

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    source = os.path.join(base, "data/monthly-report-data.json")
    history_dir = os.path.join(base, "data/history")

    if not os.path.exists(source):
        print(json.dumps({"status": "skipped", "reason": "no monthly-report-data.json found"}))
        return

    os.makedirs(history_dir, exist_ok=True)

    with open(source) as f:
        data = json.load(f)

    report_month = data.get("report_month") or datetime.utcnow().strftime("%Y-%m")
    dest = os.path.join(history_dir, f"monthly-{report_month}.json")
    shutil.copy2(source, dest)

    print(json.dumps({
        "status": "ok",
        "archived_to": dest,
        "report_month": report_month,
    }))

if __name__ == "__main__":
    main()
