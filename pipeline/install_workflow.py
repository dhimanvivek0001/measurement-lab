"""Creates .github/workflows/monthly_refresh.yml (the GitHub Actions schedule for the monthly refresh).

    python pipeline/install_workflow.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = """name: Monthly MMM refresh

on:
  schedule:
    - cron: "17 6 2 * *"      # 06:17 UTC on the 2nd of every month
  workflow_dispatch:           # "Run workflow" button in the Actions tab

permissions:
  contents: write              # lets the job commit the new report back to the repo

jobs:
  refresh:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install
        run: pip install -r pipeline/requirements.txt
      - name: Run checks + refresh
        run: python pipeline/refresh.py
      - name: Commit reports
        run: |
          git config user.name "mmm-refresh-bot"
          git config user.email "actions@users.noreply.github.com"
          git add reports data/clean/client_c_live.csv || true
          git diff --cached --quiet || git commit -m "Monthly refresh: $(date +%Y-%m-%d)"
          git push
"""

path = ROOT / ".github" / "workflows" / "monthly_refresh.yml"
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(WORKFLOW, encoding="utf-8")
print(f"Created {path.relative_to(ROOT)}")
