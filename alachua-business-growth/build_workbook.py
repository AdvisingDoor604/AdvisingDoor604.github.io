"""Build alachua-business-growth.xlsx from Census County Business Patterns (2019, 2023).
Every number on the analysis and dashboard sheets is a live Excel formula over the Data sheet.
pandas computes the same figures independently in expected.json so the workbook can be checked."""
import io, json, zipfile
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

HERE = Path(__file__).parent
SECTORS = {
    "11": "Agriculture, forestry, fishing", "21": "Mining, oil and gas", "22": "Utilities", "23": "Construction",
    "31": "Manufacturing", "42": "Wholesale trade", "44": "Retail trade", "48": "Transportation and warehousing",
    "51": "Information", "52": "Finance and insurance", "53": "Real estate", "54": "Professional, scientific, technical",
    "55": "Management of companies", "56": "Admin, support, waste mgmt", "61": "Educational services",
    "62": "Health care and social assistance", "71": "Arts, entertainment, recreation", "72": "Accommodation and food services",
    "81": "Other services"}  # "99" Unclassified dropped: a filler code, not a sector
COUNTIES = {"001": "Alachua (Gainesville)", "073": "Leon (Tallahassee)", "031": "Duval (Jacksonville)",
            "057": "Hillsborough (Tampa)", "095": "Orange (Orlando)"}

def load(year):
    z = zipfile.ZipFile(HERE / "raw" / f"cbp{str(year)[2:]}co.zip")
    df = pd.read_csv(z.open(z.namelist()[0]), dtype={"fipstate": str, "fipscty": str, "naics": str})
    df.columns = [c.lower() for c in df.columns]
    df = df[(df.fipstate == "12") & df.naics.str.match(r"^\d\d----$")].copy()
    df["sector_code"] = df.naics.str[:2].replace({"32": "31", "33": "31", "45": "44", "49": "48"})
    df = df.groupby(["fipscty", "sector_code"], as_index=False)[["est", "emp", "ap"]].sum()
    df["year"] = year
    return df

d = pd.concat([load(2019), load(2023)])
d = d[d.sector_code.isin(SECTORS)]
d["sector"] = d.sector_code.map(SECTORS)
d["area"] = d.fipscty.map(COUNTIES).fillna("Other Florida county")
d = d.sort_values(["year", "fipscty", "sector_code"])

# ---------- independent pandas answers ----------
def pv(area_mask, year):
    return d[area_mask & (d.year == year)].groupby("sector")[["emp", "ap"]].sum()
ala = d.fipscty == "001"
fl = d.fipscty.notna()
a19, a23, f19, f23 = pv(ala, 2019), pv(ala, 2023), pv(fl, 2019), pv(fl, 2023)
exp = pd.DataFrame({"ala_growth": a23.emp / a19.emp - 1, "fl_growth": f23.emp / f19.emp - 1,
                    "lq": (a23.emp / a23.emp.sum()) / (f23.emp / f23.emp.sum()),
                    "ala_avg_pay": a23.ap * 1000 / a23.emp, "fl_avg_pay": f23.ap * 1000 / f23.emp})
expected = {"total_emp_ala_2019": int(a19.emp.sum()), "total_emp_ala_2023": int(a23.emp.sum()),
            "total_emp_fl_2019": int(f19.emp.sum()), "total_emp_fl_2023": int(f23.emp.sum()),
            "sectors": exp.round(4).replace([float("inf")], None).to_dict(orient="index")}
(HERE / "expected.json").write_text(json.dumps(expected, indent=1, default=float), encoding="utf-8")

# ---------- workbook ----------
wb = Workbook()
H = Font(bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="1F3A5F"); thin = Side(style="thin", color="D0D5DD")
def header(ws, row, cols):
    for i, c in enumerate(cols, 1):
        x = ws.cell(row, i, c); x.font = H; x.fill = HF; x.alignment = Alignment(wrap_text=True, vertical="center")

# Data sheet
ws = wb.active; ws.title = "Data"
cols = ["Year", "County FIPS", "Area", "Sector code", "Sector", "Establishments", "Employees", "Annual payroll ($000)"]
header(ws, 1, cols)
for r in d.itertuples():
    ws.append([r.year, r.fipscty, r.area, r.sector_code, r.sector, int(r.est), int(r.emp), int(r.ap)])
n = ws.max_row
for i, w in enumerate([7, 11, 24, 11, 34, 14, 12, 18], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:H{n}"
R = lambda col: f"Data!${col}$2:${col}${n}"

# Analysis sheet
an = wb.create_sheet("Alachua vs Florida")
an["A1"] = "Alachua County vs Florida, private employment by sector, 2019 → 2023"; an["A1"].font = Font(bold=True, size=14)
an["A2"] = "Source: U.S. Census County Business Patterns. Every number below is a formula over the Data sheet."
heads = ["Sector", "Alachua jobs 2019", "Alachua jobs 2023", "Alachua growth", "Florida jobs 2019", "Florida jobs 2023",
         "Florida growth", "Growth gap (pts)", "Location quotient 2023", "Alachua avg pay 2023", "Florida avg pay 2023", "Pay gap"]
header(an, 4, heads)
# Order by Alachua growth (ascending, so the bar chart shows the fastest-growing sector at the top); no-data sectors first.
secs = sorted(SECTORS.values(), key=lambda s: (exp.ala_growth.get(s) == exp.ala_growth.get(s), exp.ala_growth.get(s) if exp.ala_growth.get(s) == exp.ala_growth.get(s) else 0))
for i, s in enumerate(secs, 5):
    an.cell(i, 1, s)
    an.cell(i, 2, f'=SUMIFS({R("G")},{R("E")},$A{i},{R("B")},"001",{R("A")},2019)')
    an.cell(i, 3, f'=SUMIFS({R("G")},{R("E")},$A{i},{R("B")},"001",{R("A")},2023)')
    an.cell(i, 4, f'=IFERROR(C{i}/B{i}-1,"")')
    an.cell(i, 5, f'=SUMIFS({R("G")},{R("E")},$A{i},{R("A")},2019)')
    an.cell(i, 6, f'=SUMIFS({R("G")},{R("E")},$A{i},{R("A")},2023)')
    an.cell(i, 7, f'=IFERROR(F{i}/E{i}-1,"")')
    an.cell(i, 8, f'=IFERROR((D{i}-G{i})*100,"")')
    an.cell(i, 9, f'=IFERROR((C{i}/$C${4+len(secs)+1})/(F{i}/$F${4+len(secs)+1}),"")')
    an.cell(i, 10, f'=IFERROR(SUMIFS({R("H")},{R("E")},$A{i},{R("B")},"001",{R("A")},2023)*1000/C{i},"")')
    an.cell(i, 11, f'=IFERROR(SUMIFS({R("H")},{R("E")},$A{i},{R("A")},2023)*1000/F{i},"")')
    an.cell(i, 12, f'=IFERROR(J{i}/K{i}-1,"")')
t = 5 + len(secs)
an.cell(t, 1, "All sectors").font = Font(bold=True)
for c in "BCEF":
    an[f"{c}{t}"] = f"=SUM({c}5:{c}{t-1})"; an[f"{c}{t}"].font = Font(bold=True)
an[f"D{t}"] = f"=C{t}/B{t}-1"; an[f"G{t}"] = f"=F{t}/E{t}-1"; an[f"H{t}"] = f"=(D{t}-G{t})*100"
for r in range(5, t + 1):
    for c in "BCEF": an[f"{c}{r}"].number_format = "#,##0"
    for c in "DGL": an[f"{c}{r}"].number_format = "0.0%"
    an[f"H{r}"].number_format = "+0.0;-0.0"; an[f"I{r}"].number_format = "0.00"
    for c in "JK": an[f"{c}{r}"].number_format = "$#,##0"
    for c in "ABCDEFGHIJKL": an[f"{c}{r}"].border = Border(bottom=thin)
an.conditional_formatting.add(f"I5:I{t-1}", CellIsRule(operator="greaterThan", formula=["1.2"], fill=PatternFill("solid", fgColor="D9F2E3")))
an.conditional_formatting.add(f"H5:H{t-1}", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="FBE3E1")))
an.column_dimensions["A"].width = 36
for c in "BCDEFGHIJKL": an.column_dimensions[c].width = 13
an.row_dimensions[4].height = 45; an.freeze_panes = "B5"
an[f"A{t+2}"] = ("Location quotient = Alachua's share of jobs in a sector ÷ Florida's share. Above 1.2 (green) means the county "
                 "specializes in it. Counts are private-sector establishments; Census suppresses some small cells, so totals are lower bounds.")

# Peer counties
pc = wb.create_sheet("Peer counties")
pc["A1"] = "Job growth 2019 → 2023, Gainesville vs other Florida metros"; pc["A1"].font = Font(bold=True, size=14)
header(pc, 3, ["County", "Jobs 2019", "Jobs 2023", "Growth", "Avg pay 2023"])
for i, (f, name) in enumerate(COUNTIES.items(), 4):
    pc.cell(i, 1, name)
    pc.cell(i, 2, f'=SUMIFS({R("G")},{R("B")},"{f}",{R("A")},2019)').number_format = "#,##0"
    pc.cell(i, 3, f'=SUMIFS({R("G")},{R("B")},"{f}",{R("A")},2023)').number_format = "#,##0"
    pc.cell(i, 4, f"=C{i}/B{i}-1").number_format = "0.0%"
    pc.cell(i, 5, f'=SUMIFS({R("H")},{R("B")},"{f}",{R("A")},2023)*1000/C{i}').number_format = "$#,##0"
pc.cell(9, 1, "All Florida")
pc.cell(9, 2, f"=SUMIFS({R('G')},{R('A')},2019)").number_format = "#,##0"
pc.cell(9, 3, f"=SUMIFS({R('G')},{R('A')},2023)").number_format = "#,##0"
pc.cell(9, 4, "=C9/B9-1").number_format = "0.0%"
pc.cell(9, 5, f"=SUMIFS({R('H')},{R('A')},2023)*1000/C9").number_format = "$#,##0"
pc.column_dimensions["A"].width = 26
for c in "BCDE": pc.column_dimensions[c].width = 14

# Dashboard
db = wb.create_sheet("Dashboard", 0)
db["A1"] = "Gainesville (Alachua County) business growth, 2019 → 2023"; db["A1"].font = Font(bold=True, size=16)
db["A2"] = "Private employment from Census County Business Patterns. All tiles are formulas."
tiles = [("Alachua job growth", f"='Alachua vs Florida'!D{t}", "0.0%"),
         ("Florida job growth", f"='Alachua vs Florida'!G{t}", "0.0%"),
         ("Gap (points)", f"='Alachua vs Florida'!H{t}", "+0.0;-0.0"),
         ("Alachua jobs 2023", f"='Alachua vs Florida'!C{t}", "#,##0")]
for i, (label, f, fmt) in enumerate(tiles):
    col = get_column_letter(1 + i * 3)
    db[f"{col}4"] = label; db[f"{col}4"].font = Font(color="667085")
    db[f"{col}5"] = f; db[f"{col}5"].number_format = fmt; db[f"{col}5"].font = Font(bold=True, size=20)
ch = BarChart(); ch.type = "bar"; ch.title = "Job growth by sector, 2019 → 2023"; ch.y_axis.number_format = "0%"
ch.add_data(Reference(an, min_col=4, min_row=4, max_row=t - 1), titles_from_data=True)
ch.add_data(Reference(an, min_col=7, min_row=4, max_row=t - 1), titles_from_data=True)
ch.set_categories(Reference(an, min_col=1, min_row=5, max_row=t - 1)); ch.height, ch.width = 12, 22
db.add_chart(ch, "A8")
ch2 = BarChart(); ch2.type = "bar"; ch2.title = "Where Gainesville specializes (location quotient, 2023)"
ch2.add_data(Reference(an, min_col=9, min_row=4, max_row=t - 1), titles_from_data=True)
ch2.set_categories(Reference(an, min_col=1, min_row=5, max_row=t - 1)); ch2.height, ch2.width = 12, 22; ch2.legend = None
db.add_chart(ch2, "A33")
ch3 = BarChart(); ch3.title = "Job growth, peer metros"; ch3.y_axis.number_format = "0%"
ch3.add_data(Reference(pc, min_col=4, min_row=3, max_row=9), titles_from_data=True)
ch3.set_categories(Reference(pc, min_col=1, min_row=4, max_row=9)); ch3.height, ch3.width = 10, 18; ch3.legend = None
db.add_chart(ch3, "M8")
for c in "ABCDEFGHIJKL": db.column_dimensions[c].width = 12
# Axis settings: without explicit scaling and crossing, LibreOffice drew negative growth as positive bars.
for c_ in (ch, ch2, ch3):
    c_.x_axis.delete = False; c_.y_axis.delete = False
ch.y_axis.scaling.min, ch.y_axis.scaling.max = -0.6, 0.6
ch.x_axis.crosses = "autoZero"; ch.y_axis.crosses = "autoZero"
ch.x_axis.tickLblPos = "low"
ch.legend.position = "b"

wb.save(HERE / "alachua-business-growth.xlsx")
print("rows", n - 1, "| Alachua", expected["total_emp_ala_2019"], "->", expected["total_emp_ala_2023"],
      "| FL", expected["total_emp_fl_2019"], "->", expected["total_emp_fl_2023"])
print(exp.sort_values("lq", ascending=False).round(3).to_string())
