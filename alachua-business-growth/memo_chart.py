"""Chart for the memo and site: Alachua vs Florida job growth by sector (from expected.json, which verify.py ties to the workbook)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
s = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))["sectors"]
rows = sorted(((k, v["ala_growth"], v["fl_growth"]) for k, v in s.items() if v.get("ala_growth") is not None), key=lambda r: r[1])
fig, ax = plt.subplots(figsize=(8, 7), dpi=150)
y = range(len(rows))
ax.barh([i + 0.2 for i in y], [r[1] * 100 for r in rows], height=0.4, color="#2a6fdb", label="Alachua County")
ax.barh([i - 0.2 for i in y], [r[2] * 100 for r in rows], height=0.4, color="#b8c2cc", label="Florida")
ax.set_yticks(list(y), [r[0] for r in rows], fontsize=9)
ax.axvline(0, color="#333", lw=0.8)
ax.set_xlabel("Private job growth, 2019 to 2023 (%)")
ax.set_title("Gainesville grew slower than Florida in most sectors", loc="left", fontsize=12)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(HERE / "growth_by_sector.png")
print("saved")
