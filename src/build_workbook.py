"""Build output/Admissions_Funnel_Dashboard.xlsx. Every number outside the data tabs is a live formula."""
import csv, sys
from datetime import datetime
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
A = "Arial"
NAVY, GREY = "1F3864", "595959"
line = Side(style="thin", color="D0D0D0"); BOX = Border(top=line, bottom=line, left=line, right=line)
PCT, INR, INT, DT = "0.0%", '"₹"#,##0', "#,##0", "dd-mmm-yy hh:mm"


def rows(name):
    r = list(csv.reader(open(ROOT / "data" / f"{name}.csv")))
    return r[0], r[1:]


def conv(v):
    try:
        return datetime.strptime(v, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return v or None


def head(ws, r, labels, c0=1):
    for i, t in enumerate(labels):
        c = ws.cell(r, c0 + i, t); c.font = Font(name=A, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY); c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if i == 0 else "center")


def put(ws, r, c, v, fmt=None, bold=False, inp=False):
    x = ws.cell(r, c, v); x.border = BOX
    x.font = Font(name=A, size=10, bold=bold, color="0000FF" if inp else "000000")
    if inp: x.fill = PatternFill("solid", fgColor="FFF2CC")
    if fmt: x.number_format = fmt
    if isinstance(v, str) and v.startswith("=IF(") and (fmt in (None, "@")): x.alignment = Alignment(horizontal="center")
    return x


def title(ws, t, note=None):
    ws["A1"] = t; ws["A1"].font = Font(name=A, size=14, bold=True, color=NAVY)
    if note: ws["A2"] = note; ws["A2"].font = Font(name=A, size=9, italic=True, color=GREY)


def widths(ws, ws_):
    for i, w in enumerate(ws_, 1): ws.column_dimensions[L(i)].width = w


def chart_fix(ch, t, w, h):
    ch.title = t; ch.title.overlay = False; ch.legend = None; ch.roundedCorners = False
    ch.x_axis.delete = ch.y_axis.delete = False; ch.width, ch.height = w, h
    ch.series[0].graphicalProperties.solidFill = "2F5597"; ch.series[0].graphicalProperties.line.solidFill = "2F5597"


def build(channel="All"):
    wb = Workbook()
    readme = wb.active; readme.title = "Read Me"
    dash, camp, recon, speed, pnl, traffic, crm, ads = (wb.create_sheet(n) for n in (
        "Dashboard", "Campaigns", "Reconciliation", "First Call", "P&L", "Traffic", "CRM", "Ad Leads"))

    # ---------------------------------------------------------------- data tabs (helper formulas on the right)
    def data_tab(ws, name, labels, helpers, w):
        _, rs = rows(name); head(ws, 1, labels + [h for h, _, _ in helpers]); n = len(labels)
        for i, r in enumerate(rs, 2):
            for j, v in enumerate(r, 1):
                v = int(v) if name == "traffic_spend" and j in (1, 5, 6) else conv(v)
                c = ws.cell(i, j, v); c.font = Font(name=A, size=9)
                if isinstance(v, datetime): c.number_format = DT
            for j, (_, f, fmt) in enumerate(helpers, n + 1):
                c = ws.cell(i, j, f(i)); c.font = Font(name=A, size=9); c.number_format = fmt
        ws.freeze_panes = "B2"; ws.auto_filter.ref = f"A1:{L(n + len(helpers))}{len(rs) + 1}"; widths(ws, w)
        return len(rs) + 1
    clean = lambda col: lambda i: f'=RIGHT(SUBSTITUTE(SUBSTITUTE({col}{i}," ",""),"-",""),10)'
    nt = data_tab(traffic, "traffic_spend", ["Week", "Week start", "Channel", "Campaign", "Visits", "Spend"], [], [7, 12, 13, 22, 9, 10])
    nc = data_tab(crm, "crm_leads", ["Lead ID", "Created", "Phone", "Channel", "Campaign", "Test group", "First call",
        "Contacted", "Qualified", "Applied", "Paid"],
        [("Clean phone", clean("C"), "@"), ("Hours to first call", lambda i: f"=ROUND((G{i}-B{i})*24,3)", "0.0"),
         ("Week", lambda i: f"=INT((B{i}-Traffic!$H$1)/7)+1", "0")],
        [11, 15, 17, 12, 21, 12, 15, 15, 15, 15, 15, 13, 10, 7])
    traffic["G1"], traffic["H1"] = "Week 1 starts", datetime(2026, 9, 7)
    traffic["H1"].number_format = "dd-mmm-yy"; traffic.column_dimensions["G"].width = 14; traffic.column_dimensions["H"].width = 12
    na = data_tab(ads, "ad_platform_leads", ["Ad lead ID", "Submitted", "Channel", "Campaign", "Phone"],
        [("Clean phone", clean("E"), "@"),
         ("CRM row", lambda i: f"=IFERROR(MATCH(F{i},CRM!$L$2:$L${nc},0),0)", "0"),
         ("Result", lambda i: f'=IF(MATCH(F{i},$F$2:$F${len(rows("ad_platform_leads")[1]) + 1},0)<ROW()-1,"Duplicate",IF(G{i}=0,"Missing in CRM",'
                              f'IF(INDEX(CRM!$D$2:$D${nc},G{i})<>C{i},"Wrong source","Matched")))', "@")],
        [11, 15, 12, 21, 17, 13, 9, 15])
    C = lambda col: f"CRM!${col}$2:${col}${nc}"
    T = lambda col: f"Traffic!${col}$2:${col}${nt}"
    D = lambda col: f"'Ad Leads'!${col}$2:${col}${na}"

    # ---------------------------------------------------------------- Dashboard
    title(dash, "Admissions Funnel Dashboard", "Simulated data: 12 weeks of leads, 7 Sep to 29 Nov 2026. Pick a channel in the yellow cell.")
    dash["A3"] = "Channel"; dash["A3"].font = Font(name=A, size=10, bold=True)
    put(dash, 3, 2, channel, inp=True, bold=True)
    dv = DataValidation(type="list", formula1='"All,Google Ads,Meta Ads,LinkedIn,Organic,Referral"'); dash.add_data_validation(dv); dv.add("B3")
    dash["H3"] = '=IF(B3="All","*",B3)'; dash["H3"].font = Font(name=A, size=8, color="FFFFFF")
    K = "$H$3"
    head(dash, 5, ["Stage", "People", "% of previous stage", "% of leads"])
    stages = [("Visits", f"=SUMIFS({T('E')},{T('C')},{K})"), ("Leads", f"=COUNTIFS({C('D')},{K})")]
    stages += [(n, f'=COUNTIFS({C("D")},{K},{C(col)},">0")') for n, col in
               (("Contacted", "H"), ("Qualified", "I"), ("Applied", "J"), ("Paid", "K"))]
    for i, (n, f) in enumerate(stages, 6):
        put(dash, i, 1, n, bold=True); put(dash, i, 2, f, INT)
        put(dash, i, 3, f"=IFERROR(B{i}/B{i - 1},0)" if i > 6 else None, PCT)
        put(dash, i, 4, f"=IFERROR(B{i}/$B$7,0)" if i > 6 else None, PCT)
    dash.conditional_formatting.add("A8:D11", FormulaRule(formula=["$C8=MIN($C$8:$C$11)"], fill=PatternFill("solid", bgColor="F8CBAD")))
    dash["A12"] = "Red = the weakest step after a person becomes a lead"; dash["A12"].font = Font(name=A, size=9, italic=True, color=GREY)
    head(dash, 14, ["Key numbers", "Value"])
    kp = [("Ad spend", f"=SUMIFS({T('F')},{T('C')},{K})", INR), ("Cost per lead", "=IFERROR(B15/B7,0)", INR),
          ("Cost per qualified lead", "=IFERROR(B15/B9,0)", INR), ("Cost per application", "=IFERROR(B15/B10,0)", INR),
          ("Cost per payment", "=IFERROR(B15/B11,0)", INR),
          ("Called within 1 hour", f'=IFERROR(COUNTIFS({C("D")},{K},{C("M")},"<=1")/B7,0)', PCT),
          ("Average hours to first call", f'=IFERROR(AVERAGEIFS({C("M")},{C("D")},{K}),0)', "0.0")]
    for i, (n, f, fmt) in enumerate(kp, 15): put(dash, i, 1, n, bold=True); put(dash, i, 2, f, fmt)
    head(dash, 24, ["Week", "Leads", "Applied", "Lead to application"])
    for w in range(1, 13):
        r = 24 + w; put(dash, r, 1, w, "0").alignment = Alignment(horizontal="left")
        put(dash, r, 2, f"=COUNTIFS({C('D')},{K},{C('N')},A{r})", INT)
        put(dash, r, 3, f'=COUNTIFS({C("D")},{K},{C("N")},A{r},{C("J")},">0")', INT); put(dash, r, 4, f"=IFERROR(C{r}/B{r},0)", PCT)
    widths(dash, [30, 14, 14, 14, 3, 12, 12, 12])
    b = BarChart(); b.type = "bar"; b.add_data(Reference(dash, min_col=2, min_row=5, max_row=11), titles_from_data=True)
    b.set_categories(Reference(dash, min_col=1, min_row=7, max_row=11))
    b.series[0].val.numRef.f = "Dashboard!$B$7:$B$11"; chart_fix(b, "People at each stage (leads onward)", 17, 8.5)
    b.x_axis.scaling.orientation = "maxMin"; b.gapWidth = 40; b.y_axis.majorGridlines = None; b.y_axis.delete = True
    b.dataLabels = DataLabelList(); b.dataLabels.showVal = True
    for k in ("showSerName", "showCatName", "showLegendKey", "showPercent"): setattr(b.dataLabels, k, False)
    dash.add_chart(b, "F5")
    l = LineChart(); l.add_data(Reference(dash, min_col=4, min_row=24, max_row=36), titles_from_data=True)
    l.set_categories(Reference(dash, min_col=1, min_row=25, max_row=36)); chart_fix(l, "Lead to application rate by week of enquiry", 17, 8.5)
    l.series[0].smooth = False; l.y_axis.number_format = "0%"; l.y_axis.scaling.min = 0; l.x_axis.title = "Week"; l.x_axis.title.overlay = False
    dash.add_chart(l, "F24")

    # ---------------------------------------------------------------- Campaigns
    title(camp, "Campaigns: cheap leads or good leads?", "Leads use the CRM's campaign tag. Wrongly tagged leads sit under Organic, so paid campaigns are slightly understated (see Reconciliation).")
    head(camp, 4, ["Campaign", "Channel", "Spend", "Leads", "Qualified", "Applied", "Paid", "Lead to qualified", "Cost per lead",
                   "Cost per qualified", "Cost per application", "Cost per payment", "Rank: cost per lead", "Rank: cost per qualified"])
    paid = [("Google - Brand", "Google Ads"), ("Google - Generic", "Google Ads"), ("LinkedIn - Graduates", "LinkedIn"),
            ("Meta - Broad", "Meta Ads"), ("Meta - Lookalike", "Meta Ads")]
    for r, (n, ch) in enumerate(paid, 5):
        put(camp, r, 1, n, bold=True); put(camp, r, 2, ch); put(camp, r, 3, f"=SUMIFS({T('F')},{T('D')},A{r})", INR)
        put(camp, r, 4, f"=COUNTIFS({C('E')},A{r})", INT)
        for c, col in ((5, "I"), (6, "J"), (7, "K")): put(camp, r, c, f'=COUNTIFS({C("E")},A{r},{C(col)},">0")', INT)
        put(camp, r, 8, f"=IFERROR(E{r}/D{r},0)", PCT)
        for c, col in ((9, "D"), (10, "E"), (11, "F"), (12, "G")): put(camp, r, c, f'=IFERROR(C{r}/{col}{r},"")', INR)
        put(camp, r, 13, f"=RANK(I{r},I$5:I$9,1)", "0"); put(camp, r, 14, f"=RANK(J{r},J$5:J$9,1)", "0")
    put(camp, 10, 1, "Total paid media", bold=True); put(camp, 10, 2, None)
    for c in range(3, 8): put(camp, 10, c, f"=SUM({L(c)}5:{L(c)}9)", INR if c == 3 else INT, bold=True)
    put(camp, 10, 8, "=IFERROR(E10/D10,0)", PCT, bold=True)
    for c, col in ((9, "D"), (10, "E"), (11, "F"), (12, "G")): put(camp, 10, c, f'=IFERROR(C10/{col}10,"")', INR, bold=True)
    widths(camp, [23, 12, 13, 9, 10, 9, 8, 11, 11, 11, 12, 12, 11, 12]); camp.row_dimensions[4].height = 30

    # ---------------------------------------------------------------- Reconciliation
    title(recon, "Ad platform leads vs the CRM", "People are matched on the last 10 digits of the phone number. Row-level results are on the Ad Leads tab.")
    head(recon, 4, ["Campaign", "Ad platform leads", "Matched", "Duplicate", "Missing in CRM", "Wrong source", "Matched %", "Check"])
    for r, (n, _) in enumerate(paid, 5):
        put(recon, r, 1, n, bold=True); put(recon, r, 2, f"=COUNTIFS({D('D')},A{r})", INT)
        for c in range(3, 7): put(recon, r, c, f"=COUNTIFS({D('D')},$A{r},{D('H')},{L(c)}$4)", INT)
        put(recon, r, 7, f"=IFERROR(C{r}/B{r},0)", PCT); put(recon, r, 8, f'=IF(SUM(C{r}:F{r})=B{r},"OK","Check")')
    put(recon, 10, 1, "Total", bold=True)
    for c in range(2, 7): put(recon, 10, c, f"=SUM({L(c)}5:{L(c)}9)", INT, bold=True)
    put(recon, 10, 7, "=IFERROR(C10/B10,0)", PCT, bold=True); put(recon, 10, 8, '=IF(SUM(C10:F10)=B10,"OK","Check")')
    put(recon, 12, 1, "Spend on leads that never reached the CRM", bold=True).alignment = Alignment(wrap_text=True)
    put(recon, 12, 2, "=SUMPRODUCT(E5:E9,Campaigns!C5:C9/(B5:B9-D5:D9))", INR)
    recon["C12"] = "Missing leads x each campaign's cost per unique ad lead"; recon["C12"].font = Font(name=A, size=9, italic=True, color=GREY)
    widths(recon, [27, 13, 11, 11, 12, 12, 11, 9]); recon.row_dimensions[4].height = 30; recon.row_dimensions[12].height = 28

    # ---------------------------------------------------------------- First Call
    title(speed, "Does calling faster help?")
    speed["A3"] = "What the usual process shows (weeks 1-6): a correlation only"; speed["A3"].font = Font(name=A, size=11, bold=True)
    head(speed, 4, ["First call", "Leads", "Contacted", "Applied", "Contact rate", "Application rate", "From (h)", "To (h)"])
    for r, (n, lo, hi) in enumerate((("Within 1h", -1, 1), ("1-4h", 1, 4), ("4-24h", 4, 24), ("Over 24h", 24, 9999)), 5):
        k = f'{C("N")},"<7",{C("M")},">"&$G{r},{C("M")},"<="&$H{r}'
        put(speed, r, 1, n, bold=True); put(speed, r, 2, f"=COUNTIFS({k})", INT); put(speed, r, 3, f'=COUNTIFS({k},{C("H")},">0")', INT)
        put(speed, r, 4, f'=COUNTIFS({k},{C("J")},">0")', INT); put(speed, r, 5, f"=IFERROR(C{r}/B{r},0)", PCT)
        put(speed, r, 6, f"=IFERROR(D{r}/B{r},0)", PCT); put(speed, r, 7, lo, "0"); put(speed, r, 8, hi, "0")
    speed["A11"] = "The test (weeks 7-12): leads randomly assigned to one of two groups"; speed["A11"].font = Font(name=A, size=11, bold=True)
    head(speed, 12, ["Group", "Leads", "Contacted", "Applied", "Contact rate", "Application rate", "Called within 1h"])
    for r, g in ((13, "Fast call"), (14, "Usual queue")):
        k = f"{C('F')},A{r}"
        put(speed, r, 1, g, bold=True); put(speed, r, 2, f"=COUNTIFS({k})", INT); put(speed, r, 3, f'=COUNTIFS({k},{C("H")},">0")', INT)
        put(speed, r, 4, f'=COUNTIFS({k},{C("J")},">0")', INT); put(speed, r, 5, f"=C{r}/B{r}", PCT); put(speed, r, 6, f"=D{r}/B{r}", PCT)
        put(speed, r, 7, f'=COUNTIFS({k},{C("M")},"<=1")/B{r}', PCT)
    head(speed, 16, ["Result", "Contact rate", "Application rate"])
    for i, (n, f, fmt) in enumerate((
        ("Difference (fast minus usual)", "={c}13-{c}14", "+0.0%;-0.0%"),
        ("Lowest likely difference (95%)", "={o}17-1.96*SQRT({c}13*(1-{c}13)/B13+{c}14*(1-{c}14)/B14)", "+0.0%;-0.0%"),
        ("Highest likely difference (95%)", "={o}17+1.96*SQRT({c}13*(1-{c}13)/B13+{c}14*(1-{c}14)/B14)", "+0.0%;-0.0%"),
        ("z score", "=({c}13-{c}14)/SQRT(({n}13+{n}14)/(B13+B14)*(1-({n}13+{n}14)/(B13+B14))*(1/B13+1/B14))", "0.00"),
        ("p value (two-sided)", "=2*(1-NORMSDIST(ABS({o}20)))", "0.0000"),
        ("Clear difference at 5%?", '=IF({o}21<0.05,"Yes","No")', "@")), 17):
        put(speed, i, 1, n, bold=True)
        for col, c, nn in ((2, "E", "C"), (3, "F", "D")): put(speed, i, col, f.format(c=c, n=nn, o=L(col)), fmt)
    speed["A24"] = "The effect was built into the simulated data, so this shows how the test is analysed. It is not evidence about real leads."
    speed["A24"].font = Font(name=A, size=9, italic=True, color=GREY)
    widths(speed, [32, 14, 16, 10, 12, 15, 15, 9])

    # ---------------------------------------------------------------- P&L
    title(pnl, "Programme P&L and break-even", "Yellow cells are made-up assumptions. Change them to plan a cohort.")
    head(pnl, 4, ["Assumption", "Value"])
    for r, (n, v, f) in enumerate((("Fee per student", 250000, INR), ("Teaching and support cost per student", 110000, INR),
                                   ("Counsellor team cost (12 weeks)", 1800000, INR), ("Fixed programme cost", 8000000, INR)), 5):
        put(pnl, r, 1, n, bold=True); put(pnl, r, 2, v, f, inp=True)
    head(pnl, 10, ["Result", "Value"])
    for r, (n, v, f) in enumerate((("Paid students", f"=COUNT({C('K')})", INT), ("Revenue", "=B11*B5", INR),
        ("Teaching and support", "=-B11*B6", INR), ("Ad spend", f"=-SUM({T('F')})", INR), ("Counsellor team", "=-B7", INR),
        ("Fixed programme cost", "=-B8", INR), ("Profit or loss", "=SUM(B12:B16)", INR + ";[Red]-" + INR),
        ("Students needed to break even at this spend", "=ROUNDUP(-(B14+B15+B16)/(B5-B6),0)", INT)), 11):
        put(pnl, r, 1, n, bold=True); put(pnl, r, 2, v, f, bold=n == "Profit or loss")
    widths(pnl, [44, 18])

    # ---------------------------------------------------------------- Read Me
    title(readme, "Admissions Funnel Analysis")
    for r, (a, b_) in enumerate((("What it is", "Tracks people from first visit to payment for a made-up business programme, and checks ad platform leads against the CRM."),
        ("Data", "SIMULATED. No real people, campaigns or results. All phone numbers start with 00000."),
        ("Author", "Gaurav Goswami. Built with help from Claude (AI)."),
        ("Dashboard", "Choose a channel in the yellow cell. The funnel, costs, weekly table and charts update."),
        ("Campaigns", "Spend and cost at each stage. Compares ranking by cost per lead with ranking by cost per qualified lead."),
        ("Reconciliation", "Duplicates, leads missing from the CRM and leads with the wrong source."),
        ("First Call", "Conversion by speed of first call, and the result of a randomised test."),
        ("P&L", "Programme profit and break-even. Change the yellow assumptions."),
        ("Traffic, CRM, Ad Leads", "Data tabs. To use new data, paste it over the same columns and extend the formula ranges."),
        ("Colours", "Blue text on yellow = you can change it. Everything else outside the data tabs is a formula.")), 3):
        readme.cell(r, 1, a).font = Font(name=A, size=10, bold=True); c = readme.cell(r, 2, b_); c.font = Font(name=A, size=10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    widths(readme, [26, 95])
    for ws in wb.worksheets:
        ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        if ws not in (traffic, crm, ads): ws.sheet_view.showGridLines = False
    wb.active = 1
    readme.sheet_view.tabSelected = False
    return wb


if __name__ == "__main__":
    out = ROOT / "output" / "Admissions_Funnel_Dashboard.xlsx"
    build().save(out); print("Saved", out)
