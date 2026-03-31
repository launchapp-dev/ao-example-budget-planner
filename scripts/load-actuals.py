#!/usr/bin/env python3
"""
Load and normalize monthly actuals data.
Reads data/raw-actuals/*.json and writes data/actuals-current.json
"""
import json
import os
import glob
from datetime import datetime
from collections import defaultdict

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base, "data/raw-actuals")

    if not os.path.exists(raw_dir):
        os.makedirs(raw_dir)
        print(json.dumps({"status": "ok", "message": "no raw actuals found", "records_loaded": 0}))
        return

    actuals_files = glob.glob(os.path.join(raw_dir, "*.json"))
    if not actuals_files:
        print(json.dumps({"status": "ok", "message": "no raw actuals files found", "records_loaded": 0}))
        return

    ytd_by_account = defaultdict(lambda: {"ytd": 0, "months": []})
    current_month_by_account = defaultdict(float)
    report_month = None
    records_loaded = 0

    for filepath in sorted(actuals_files):
        with open(filepath) as f:
            data = json.load(f)

        month = data.get("month")
        if not report_month:
            report_month = month

        for entry in data.get("transactions", []):
            account_code = entry.get("account_code", "")
            amount = float(entry.get("amount", 0))
            cost_center = entry.get("cost_center", "")

            key = f"{account_code}:{cost_center}"
            ytd_by_account[key]["ytd"] += amount
            ytd_by_account[key]["account_code"] = account_code
            ytd_by_account[key]["cost_center"] = cost_center
            if month not in ytd_by_account[key]["months"]:
                ytd_by_account[key]["months"].append(month)
            records_loaded += 1

        if month == report_month:
            for entry in data.get("transactions", []):
                account_code = entry.get("account_code", "")
                cost_center = entry.get("cost_center", "")
                amount = float(entry.get("amount", 0))
                key = f"{account_code}:{cost_center}"
                current_month_by_account[key] += amount

    months_elapsed = len({
        m
        for v in ytd_by_account.values()
        for m in v.get("months", [])
    })

    output = {
        "report_month": report_month,
        "months_elapsed": months_elapsed,
        "ytd_totals": [
            {
                "account_code": v["account_code"],
                "cost_center": v["cost_center"],
                "ytd_amount": v["ytd"],
            }
            for v in ytd_by_account.values()
        ],
        "current_month_totals": [
            {
                "key": k,
                "amount": v,
            }
            for k, v in current_month_by_account.items()
        ],
        "loaded_at": datetime.utcnow().isoformat() + "Z",
    }

    output_path = os.path.join(base, "data/actuals-current.json")
    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)

    print(json.dumps({
        "status": "ok",
        "records_loaded": records_loaded,
        "months_elapsed": months_elapsed,
        "output": output_path,
    }))

if __name__ == "__main__":
    main()
