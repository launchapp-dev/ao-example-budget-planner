# Budget Planning & Variance Pipeline

An AI-powered corporate budget planning system that validates department budget requests, consolidates them into a company-wide budget, analyzes variances against prior year actuals and run rate, generates executive summaries, routes approval workflows, and produces monthly actuals-vs-budget reports — all running on AO.

---

## How It Works

Two workflows cover the complete budget lifecycle:

```
ANNUAL PLANNING (triggered at budget season)
  validate-submissions ──► consolidate-budgets ──► analyze-variances ──► check-variance-status
                                                                                    │
                           ┌────────────────────────────────────────────────────────┤
                           │                                                        │
                  [within-budget / needs-justification / over-threshold]   [rejected]
                           │                                                        │
                    generate-executive-summary ──► route-approvals          revise-budget

MONTHLY ACTUALS (1st of each month, 8am)
  load-monthly-actuals ──► generate-actuals-report ──► check-forecast-action
                                                                  │
                             ┌────────────────────────────────────┤
                             │                                    │
                  [maintain / defer]                 [revise-up / revise-down]
                             │                                    │
                    archive-monthly-data          issue-forecast-revision ──► archive-monthly-data
```

---

## Agents

| Agent | Model | Role |
|---|---|---|
| **budget-validator** | claude-haiku-4-5 | Validates submissions against chart of accounts, cost center codes, and policy rules |
| **budget-consolidator** | claude-sonnet-4-6 | Consolidates department budgets into company-wide rollups by division and cost center |
| **variance-analyst** | claude-sonnet-4-6 | Calculates YoY and run-rate variances; flags items exceeding configurable thresholds |
| **executive-writer** | claude-opus-4-6 | Generates board-ready executive budget summaries and forecast revision memos |
| **approval-router** | claude-haiku-4-5 | Routes items through approval workflow; creates GitHub issues for over-threshold items |
| **actuals-reporter** | claude-sonnet-4-6 | Produces monthly actuals-vs-budget reports with year-end projections |

---

## AO Features Demonstrated

| Feature | Where |
|---|---|
| **Scheduled workflows** | Monthly actuals report runs on the 1st of each month at 8am |
| **Command phases** | Python scripts for budget consolidation, actuals loading, and data archiving |
| **Multi-agent pipeline** | 6 agents across 3 model tiers (Opus for exec writing, Sonnet for analysis, Haiku for validation/routing) |
| **Decision contracts** | 2 decision points: variance-status (within-budget/over-threshold/needs-justification/rejected), forecast-action (maintain/revise-up/revise-down/defer) |
| **Output contracts** | Structured outputs on validation, variance analysis, and monthly reports |
| **Phase routing** | Variance verdict routes to revision or approval; forecast verdict routes to archive or revision memo |
| **GitHub integration** | Approval router creates GitHub issues for budget items requiring executive sign-off |
| **Model variety** | Opus for executive communications, Sonnet for financial analysis, Haiku for fast validation |

---

## Quick Start

### Prerequisites

- [AO CLI](https://docs.launchapp.dev/ao) installed
- Python 3.8+ (for consolidation and archiving scripts)
- GitHub token with `repo` scope (for approval issue creation)

### Setup

```bash
# Clone and enter the example
cd examples/budget-planner

# Copy and configure environment variables
cp .env.example .env
# Edit .env and add your GITHUB_TOKEN

# Start the AO daemon
ao daemon start --autonomous

# Add department budget submissions to data/submissions/
# (see data/submissions/engineering.json for example format)

# Run the annual planning workflow
ao workflow run annual-planning

# Or let the monthly actuals run automatically (scheduled 1st of month)
# Trigger manually for testing:
ao workflow run monthly-actuals
```

### Watch It Run

```bash
ao daemon stream --pretty    # Live logs
ao status                    # Project dashboard
ao workflow list             # See available workflows
```

---

## Data Setup

### Chart of Accounts

Edit `data/chart-of-accounts.json` to match your company's account codes.

### Cost Centers

Edit `data/cost-centers.json` with your cost center codes and division mapping.

### Variance Thresholds

Edit `data/variance-thresholds.json` to adjust flagging sensitivity:
```json
{
  "requires_justification_pct": 15,
  "over_threshold_pct": 30,
  "below_run_rate_pct": 10,
  "company_rejection_pct": 25
}
```

### Budget Submissions

Add department budget requests as JSON files to `data/submissions/`. Each file needs:
- `department_id`, `cost_center`, `division`, `fiscal_year`
- `line_items` array with `account_code`, `description`, `amount`, `category`, `justification`
- Line items over $50,000 require a `justification` field (20+ characters)
- Capex items over $100,000 require a `project_code`

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GITHUB_TOKEN` | Yes | GitHub token with `repo` scope for creating approval issues |

Get a GitHub token at: **Settings → Developer settings → Personal access tokens**

---

## Generated Outputs

| Output | Description |
|---|---|
| `data/consolidated-budget.json` | Full company-wide budget rollup |
| `data/variance-analysis.json` | Line-item variance flags and analysis |
| `data/approval-routing.json` | Approval decisions and GitHub issue numbers |
| `data/monthly-report-data.json` | Structured monthly actuals data |
| `reports/executive-summary.md` | Board-ready executive budget summary |
| `reports/monthly-actuals.md` | Monthly actuals-vs-budget report |
| `reports/forecast-revision.md` | Forecast revision memo (when triggered) |
| `reports/revision-guidance.md` | Department revision guidance (when budget rejected) |
| `data/history/` | Archived monthly reports for trend analysis |
