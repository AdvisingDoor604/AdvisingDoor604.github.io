"""Static thumbnail of the ownership price trend for the portfolio card (same mart the dashboard uses)."""
from pathlib import Path
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
con = duckdb.connect(str(HERE / "fl_power.duckdb"), read_only=True)
df = con.execute("select * from mart_ownership_trend order by 1").df()
print(df.columns.tolist())
year, own, price = df.columns[0], [c for c in df.columns if "owner" in c][0], [c for c in df.columns if "cents" in c or "price" in c][0]
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
colors = {"Investor Owned": "#2a6fdb", "Municipal": "#9aa5b1", "Cooperative": "#e0a43a"}
for k, g in df.groupby(own):
    ax.plot(g[year], g[price], lw=2.4, color=colors.get(k, "#555"), label=k)
    last = g.iloc[-1]
    ax.annotate(f"{last[price]:.1f}¢", (last[year], last[price]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=10)
ax.set_title("Florida residential price by utility ownership (¢/kWh)", loc="left", fontsize=12)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(HERE / "docs" / "thumbnail.png")
print("saved")
