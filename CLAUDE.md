# Budget Planner — AO Example

This is an AO workflow example demonstrating automated budget planning and variance analysis for corporate finance operations.

## What This Does

Two workflows automate the full budget lifecycle:

1. **annual-planning** — validates department submissions, consolidates into a company-wide budget, analyzes variances, generates an executive summary, and routes items for approval
2. **monthly-actuals** — loads current month actuals, generates actuals-vs-budget variance reports, determines if a forecast revision is needed, and archives data for trend history

## Data Layout

```
data/
├── submissions/          # Department budget requests (JSON)
├── chart-of-accounts.json
├── cost-centers.json
├── allocation-ceilings.json
├── variance-thresholds.json
├── approvers.json
├── actuals-prior-year.json
├── run-rate.json
├── raw-actuals/          # Raw monthly transaction data
├── history/              # Archived monthly reports
└── *.json                # Generated outputs

reports/                  # Generated markdown reports
scripts/                  # Python consolidation and archiving scripts
```

## Adding a Budget Submission

Create a JSON file in `data/submissions/<department>.json`:

```json
{
  "department_id": "engineering",
  "cost_center": "CC-ENG-001",
  "division": "product",
  "fiscal_year": "2025",
  "submitted_by": "vp-engineering",
  "submission_date": "2024-10-15",
  "line_items": [
    {
      "account_code": "6000",
      "description": "Engineering Headcount",
      "amount": 2400000,
      "category": "opex",
      "justification": "Team expansion to support new product lines"
    }
  ]
}
```

## Environment Variables

See `.env.example`. The only required variable is:
- `GITHUB_TOKEN` — for creating approval issues on over-threshold budget items
