"""Recalculate the results in plain Python and compare with (a) the SQL and (b) the workbook formulas.
Needs LibreOffice (soffice) to calculate the workbook. Usage: python3 tests/test_analysis.py"""
import csv, json, math, subprocess, sys, tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from statistics import NormalDist
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import build_workbook, run_sql  # noqa: E402

read = lambda n: list(csv.DictReader(open(ROOT / "data" / f"{n}.csv")))
crm, ads, traffic = read("crm_leads"), read("ad_platform_leads"), read("traffic_spend")
ts = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
for r in crm: r["h"] = (ts(r["first_call_at"]) - ts(r["created_at"])).total_seconds() / 3600
digits = lambda p: "".join(c for c in p if c.isdigit())[-10:]
STAGES = ["contacted_at", "qualified_at", "applied_at", "paid_at"]
passed = failed = 0


def check(name, want, got):
    global passed, failed
    ok = len(want) == len(got) and all(math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-6) if isinstance(a, (int, float)) else a == b
                                       for a, b in zip(want, got))
    passed += ok; failed += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else f"\n  want {want}\n  got  {got}")


def workbook(channel):
    with tempfile.TemporaryDirectory() as t:
        build_workbook.build(channel).save(f"{t}/in.xlsx")
        subprocess.run(["soffice", f"-env:UserInstallation=file://{t}/profile", "--headless", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", f"{t}/out", f"{t}/in.xlsx"],
                       check=True, capture_output=True)
        return load_workbook(f"{t}/out/in.xlsx", data_only=True)


def funnel(channel):
    c = [r for r in crm if channel in ("All", r["channel"])]
    v = sum(int(r["visits"]) for r in traffic if channel in ("All", r["channel"]))
    return [v, len(c)] + [sum(bool(r[s]) for r in c) for s in STAGES]


con = run_sql.load()
sql = lambda n: run_sql.query(con, n)[1]
with ThreadPoolExecutor(3) as pool:          # calculate the three versions at the same time
    books = dict(zip(("All", "Meta Ads", "Referral"), pool.map(workbook, ("All", "Meta Ads", "Referral"))))
wb = books["All"]
errors = [f"{ws.title}!{c.coordinate}" for ws in wb for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("#")]
check("Workbook has no formula errors", [], errors)

# 1 funnel
for r in sql("01_funnel_by_channel.sql"): check(f"SQL funnel: {r[0]}", funnel(r[0]), list(r[1:7]))
check("Dashboard funnel: All", funnel("All"), [wb["Dashboard"].cell(i, 2).value for i in range(6, 12)])
for ch in ("Meta Ads", "Referral"):
    d = books[ch]["Dashboard"]
    check(f"Dashboard funnel after switching to {ch}", funnel(ch), [d.cell(i, 2).value for i in range(6, 12)])
weeks = defaultdict(lambda: [0, 0])
for r in crm:
    w = (ts(r["created_at"]) - datetime(2026, 9, 7)).days // 7 + 1; weeks[w][0] += 1; weeks[w][1] += bool(r["applied_at"])
check("Dashboard weekly table", [x for w in range(1, 13) for x in weeks[w]], [wb["Dashboard"].cell(24 + w, c).value for w in range(1, 13) for c in (2, 3)])

# 2 campaigns
econ = {r[0]: r for r in sql("02_campaign_economics.sql")}
for i in range(5, 10):
    ws = wb["Campaigns"]; n = ws.cell(i, 1).value; c = [r for r in crm if r["campaign"] == n]
    sp = sum(int(r["spend"]) for r in traffic if r["campaign"] == n)
    base = [sp, len(c)] + [sum(bool(r[s]) for r in c) for s in STAGES[1:]]
    check(f"Campaign counts, SQL: {n}", base, list(econ[n][2:7]))
    check(f"Campaign counts and costs, workbook: {n}", base + [sp / x for x in base[1:]],
          [ws.cell(i, k).value for k in (3, 4, 5, 6, 7, 9, 10, 11, 12)])
    check(f"Campaign ranks, SQL = workbook: {n}", list(econ[n][11:13]), [ws.cell(i, 13).value, ws.cell(i, 14).value])

# 3 reconciliation
by_phone = {digits(r["phone"]): r["channel"] for r in crm}
seen, res = set(), defaultdict(lambda: dict.fromkeys(("Matched", "Duplicate", "Missing in CRM", "Wrong source"), 0))
for a in ads:
    p = digits(a["phone"])
    k = "Duplicate" if p in seen else "Missing in CRM" if p not in by_phone else "Matched" if by_phone[p] == a["channel"] else "Wrong source"
    seen.add(p); res[a["campaign"]][k] += 1
rsql = {r[0]: list(r[2:6]) for r in sql("03_ad_vs_crm_reconciliation.sql")}
for i in range(5, 10):
    ws = wb["Reconciliation"]; n = ws.cell(i, 1).value; want = list(res[n].values())
    check(f"Reconciliation, SQL: {n}", want, rsql[n]); check(f"Reconciliation, workbook: {n}", want, [ws.cell(i, c).value for c in range(3, 7)])
t = json.loads((ROOT / "data" / "planted_errors.json").read_text())
check("Reconciliation finds every planted error", [t["duplicate"], t["missing"], t["wrong_source"]], [wb["Reconciliation"].cell(10, c).value for c in (4, 5, 6)])

# 4 speed of first call
ws = wb["First Call"]
for i, (lo, hi, r) in enumerate(zip((-1, 1, 4, 24), (1, 4, 24, 1e9), sql("04_time_to_first_call.sql")), 5):
    c = [x for x in crm if not x["test_group"] and lo < x["h"] <= hi]
    want = [len(c), sum(bool(x["contacted_at"]) for x in c), sum(bool(x["applied_at"]) for x in c)]
    check(f"First-call bucket {r[0]}, SQL", want, list(r[1:4])); check(f"First-call bucket {r[0]}, workbook", want, [ws.cell(i, k).value for k in (2, 3, 4)])

# 5 experiment
g = {k: [r for r in crm if r["test_group"] == k] for k in ("Fast call", "Usual queue")}
for i, r in enumerate(sql("05_fast_call_experiment.sql"), 13):
    c = g[r[0]]; want = [len(c), sum(bool(x["contacted_at"]) for x in c), sum(bool(x["applied_at"]) for x in c)]
    check(f"Test group {r[0]}, SQL", want, [r[1], r[3], r[4]]); check(f"Test group {r[0]}, workbook", want, [ws.cell(i, k).value for k in (2, 3, 4)])
for col, s in ((2, "contacted_at"), (3, "applied_at")):
    (n1, x1), (n2, x2) = [(len(c), sum(bool(r[s]) for r in c)) for c in g.values()]
    p1, p2, p = x1 / n1, x2 / n2, (x1 + x2) / (n1 + n2)
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2); z = (p1 - p2) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    check(f"Test statistics: {s}", [p1 - p2, p1 - p2 - 1.96 * se, p1 - p2 + 1.96 * se, z, 2 * (1 - NormalDist().cdf(abs(z)))],
          [ws.cell(k, col).value for k in range(17, 22)])

# 6 P&L
paid = funnel("All")[-1]; spend = sum(int(r["spend"]) for r in traffic)
check("P&L profit and break-even", [paid * 140000 - spend - 9800000, math.ceil((spend + 9800000) / 140000)], [wb["P&L"].cell(17, 2).value, wb["P&L"].cell(18, 2).value])
print(f"\n{passed} passed, {failed} failed")
sys.exit(failed > 0)
