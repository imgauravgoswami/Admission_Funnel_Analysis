# Admissions Funnel Analysis

Tracks people from first visit to payment for a made-up business programme, checks ad platform leads against the CRM, and analyses a test of faster first calls.

**All data is simulated.** No real people, campaigns or results. Built by Gaurav Goswami with help from Claude (AI).

**Start here:** [findings memo](docs/Findings_Memo.md) · [dashboard](output/Admissions_Funnel_Dashboard.xlsx) · [SQL](sql/)

| Question | SQL | Workbook tab |
|---|---|---|
| Where do people drop off? | `01_funnel_by_channel.sql` | Dashboard |
| Which campaigns bring leads that convert? | `02_campaign_economics.sql` | Campaigns |
| Do ad platforms and the CRM agree? | `03_ad_vs_crm_reconciliation.sql` | Reconciliation |
| Do faster calls go with more applications? | `04_time_to_first_call.sql` | First Call |
| Did the randomised test work? | `05_fast_call_experiment.sql` | First Call |
| Does the programme make money? | | P&L |

## Run it
```bash
python3 src/generate_data.py     # simulated data -> data/
python3 src/run_sql.py           # SQLite database and query results -> output/
python3 src/build_workbook.py    # dashboard -> output/
python3 tests/test_analysis.py   # 51 checks: plain Python vs SQL vs workbook
```
Needs Python 3 with `openpyxl`. The tests also need LibreOffice.

`build_workbook.py` saves formulas without calculated values. Open the file in Excel or Google Sheets to calculate them.
