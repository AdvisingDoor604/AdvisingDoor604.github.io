"""Recalculate the workbook in LibreOffice, then compare every formula result with the independent pandas values."""
import json, subprocess, tempfile
from pathlib import Path
from openpyxl import load_workbook

HERE = Path(__file__).parent
out = Path(tempfile.mkdtemp())
subprocess.run([r"C:\Program Files\LibreOffice\program\soffice.exe", "--headless", "--calc", "--convert-to", "xlsx",
                "--outdir", str(out), str(HERE / "alachua-business-growth.xlsx")], check=True, capture_output=True)
ws = load_workbook(out / "alachua-business-growth.xlsx", data_only=True)["Alachua vs Florida"]
exp = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
checks = fails = 0
for r in range(5, ws.max_row + 1):
    s = ws.cell(r, 1).value
    if s == "All sectors":
        for col, key in ((2, "total_emp_ala_2019"), (3, "total_emp_ala_2023"), (5, "total_emp_fl_2019"), (6, "total_emp_fl_2023")):
            checks += 1
            if ws.cell(r, col).value != exp[key]:
                fails += 1; print("FAIL", s, key, ws.cell(r, col).value, exp[key])
        break
    e = exp["sectors"].get(s)
    if not e:
        continue
    for col, key in ((4, "ala_growth"), (7, "fl_growth"), (9, "lq"), (10, "ala_avg_pay"), (11, "fl_avg_pay")):
        v, x = ws.cell(r, col).value, e.get(key)
        if x is None or x != x:          # pandas NaN / inf: Excel should show the IFERROR blank
            checks += 1
            if v not in ("", None):
                fails += 1; print("FAIL", s, key, v, "expected blank")
            continue
        checks += 1
        if not isinstance(v, (int, float)) or abs(v - x) > max(1e-3, abs(x) * 1e-4):
            fails += 1; print("FAIL", s, key, v, x)
print(f"{checks} checks, {fails} failures")
