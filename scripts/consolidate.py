#!/usr/bin/env python3
"""
Consolidate validated department budget submissions into a company-wide budget.
Reads data/validation-results.json and data/submissions/*.json
Writes data/consolidated-budget.json
"""
import json
import os
import glob
from datetime import datetime
from collections import defaultdict

def load_json(path, default=None):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default if default is not None else {}

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    validation_results = load_json(os.path.join(base, "data/validation-results.json"), {})
    valid_departments = {
        dept for dept, result in validation_results.get("by_department", {}).items()
        if result.get("status") == "valid"
    }

    by_division = defaultdict(lambda: {"total": 0, "capex": 0, "opex": 0, "departments": []})
    by_cost_center = defaultdict(lambda: {"total": 0, "capex": 0, "opex": 0, "line_items": []})
    by_account = defaultdict(lambda: {"total": 0, "departments": []})
    company_total = {"total": 0, "capex": 0, "opex": 0}
    submission_count = 0
    fiscal_year = None

    submission_files = glob.glob(os.path.join(base, "data/submissions/*.json"))
    for filepath in submission_files:
        with open(filepath) as f:
            submission = json.load(f)

        dept_id = submission.get("department_id")
        if valid_departments and dept_id not in valid_departments:
            continue

        submission_count += 1
        if not fiscal_year:
            fiscal_year = submission.get("fiscal_year")

        division = submission.get("division", "unassigned")
        cost_center = submission.get("cost_center", "unknown")

        dept_total = {"total": 0, "capex": 0, "opex": 0}

        for item in submission.get("line_items", []):
            amount = float(item.get("amount", 0))
            category = item.get("category", "opex").lower()
            account_code = item.get("account_code", "")

            dept_total["total"] += amount
            dept_total[category] = dept_total.get(category, 0) + amount

            company_total["total"] += amount
            if category == "capex":
                company_total["capex"] += amount
            else:
                company_total["opex"] += amount

            by_division[division]["total"] += amount
            by_division[division][category] = by_division[division].get(category, 0) + amount

            by_cost_center[cost_center]["total"] += amount
            by_cost_center[cost_center][category] = by_cost_center[cost_center].get(category, 0) + amount
            by_cost_center[cost_center]["line_items"].append({
                "department_id": dept_id,
                "account_code": account_code,
                "description": item.get("description", ""),
                "amount": amount,
                "category": category,
            })

            by_account[account_code]["total"] += amount
            by_account[account_code]["departments"].append(dept_id)

        dept_entry = {"department_id": dept_id, **dept_total}
        if dept_entry not in by_division[division]["departments"]:
            by_division[division]["departments"].append(dept_entry)

    consolidated = {
        "company_total": company_total,
        "by_division": {k: dict(v) for k, v in by_division.items()},
        "by_cost_center": {k: dict(v) for k, v in by_cost_center.items()},
        "by_account": {k: dict(v) for k, v in by_account.items()},
        "metadata": {
            "fiscal_year": fiscal_year or "unknown",
            "submission_count": submission_count,
            "consolidation_timestamp": datetime.utcnow().isoformat() + "Z",
        },
    }

    output_path = os.path.join(base, "data/consolidated-budget.json")
    with open(output_path, "w") as f:
        json.dump(consolidated, f, indent=2)

    print(json.dumps({
        "status": "ok",
        "submission_count": submission_count,
        "company_total_usd": company_total["total"],
        "output": output_path,
    }))

if __name__ == "__main__":
    main()
