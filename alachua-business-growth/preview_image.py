"""PNG preview of the 'Alachua vs Florida' sheet, rendered by LibreOffice from a temp copy where that sheet is first."""
import shutil, subprocess, tempfile
from pathlib import Path
from openpyxl import load_workbook

HERE = Path(__file__).parent
tmp = Path(tempfile.mkdtemp())
wb = load_workbook(HERE / "alachua-business-growth.xlsx")
for name in ("Dashboard", "Peer counties", "Data"):
    del wb[name]          # Data removed only in the temp copy; formulas are recalculated first below
src = tmp / "src.xlsx"
# Recalculate the full workbook, then keep cached values for the preview
subprocess.run([r"C:\Program Files\LibreOffice\program\soffice.exe", "--headless", "--calc", "--convert-to", "xlsx",
                "--outdir", str(tmp / "calc"), str(HERE / "alachua-business-growth.xlsx")], check=True, capture_output=True)
vals = load_workbook(tmp / "calc" / "alachua-business-growth.xlsx", data_only=True)["Alachua vs Florida"]
ws = wb["Alachua vs Florida"]
for row in ws.iter_rows():
    for c in row:
        if isinstance(c.value, str) and c.value.startswith("="):
            c.value = vals[c.coordinate].value
ws.conditional_formatting = type(ws.conditional_formatting)()
for r in range(5, 25):
    lq, gap = ws[f"I{r}"].value, ws[f"H{r}"].value
    from openpyxl.styles import PatternFill
    if isinstance(lq, (int, float)) and lq > 1.2: ws[f"I{r}"].fill = PatternFill("solid", fgColor="D9F2E3")
    if isinstance(gap, (int, float)) and gap < 0: ws[f"H{r}"].fill = PatternFill("solid", fgColor="FBE3E1")
ws.print_area = "A1:L26"
ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(src)
subprocess.run([r"C:\Program Files\LibreOffice\program\soffice.exe", "--headless", "--convert-to", "png", "--outdir", str(tmp), str(src)], check=True, capture_output=True)
shutil.copy(tmp / "src.png", HERE / "workbook_preview.png")
print("saved")
