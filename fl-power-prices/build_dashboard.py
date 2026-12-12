"""Build docs/index.html (a static, self-contained dashboard) from the dbt marts in fl_power.duckdb."""
from pathlib import Path
import duckdb
import plotly.express as px

HERE = Path(__file__).parent
con = duckdb.connect(str(HERE / "fl_power.duckdb"), read_only=True)
own = con.sql("select * from mart_ownership_trend where ownership in ('Investor Owned','Municipal','Cooperative') order by year").df()
peer = con.sql("select * from mart_peer_bills order by year").df()
fct = con.sql("select * from fct_utility_year").df()

# Finding numbers, computed, not typed
def own_c(y, o): return float(own[(own.year == y) & (own.ownership == o)].cents_per_kwh.iloc[0])
iou13, mun13, coop13 = own_c(2013, "Investor Owned"), own_c(2013, "Municipal"), own_c(2013, "Cooperative")
iou24, mun24, coop24 = own_c(2024, "Investor Owned"), own_c(2024, "Municipal"), own_c(2024, "Cooperative")
p24 = peer[peer.year == 2024].sort_values("cents_per_kwh")
p13 = peer[peer.year == 2013].set_index("utility_name").cents_per_kwh
growth = {r.utility_name: (r.cents_per_kwh / p13.get(r.utility_name.replace("LLC", "Inc"), float("nan")) - 1) * 100 for r in p24.itertuples()}
gru = p24[p24.utility_name.str.startswith("Gainesville")].iloc[0]
cheap = p24.iloc[0]

f1 = px.line(own, x="year", y="cents_per_kwh", color="ownership", markers=True,
             labels={"cents_per_kwh": "Residential cents/kWh", "year": "", "ownership": ""},
             title="Florida residential price by utility ownership")
f2 = px.line(peer, x="year", y="bill_at_1000_kwh", color="utility_name", markers=True,
             labels={"bill_at_1000_kwh": "$ for 1,000 kWh at average rate", "year": "", "utility_name": ""},
             title="What 1,000 kWh costs at Florida's six largest utilities")
rel = fct[(fct.year == 2024) & fct.saidi_no_med.notna() & (fct.res_customers > 5000)]
f3 = px.scatter(rel, x="saidi_no_med", y="cents_per_kwh", size="res_customers", color="ownership", hover_name="utility_name",
                labels={"saidi_no_med": "Outage minutes per customer, 2024 (excluding major storms)", "cents_per_kwh": "Residential cents/kWh", "ownership": ""},
                title="Does paying more buy fewer outages? (2024)")
for f in (f1, f2, f3):
    f.update_layout(template="plotly_white", height=430, margin=dict(l=40, r=20, t=60, b=40), legend=dict(orientation="h", y=-0.2))

corr = rel[["saidi_no_med", "cents_per_kwh"]].corr().iloc[0, 1]
html = f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Florida power prices 2013-2024</title>
<style>body{{font:16px system-ui;max-width:980px;margin:32px auto;padding:0 16px;color:#1d2330}}h1{{margin-bottom:4px}}
.k{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:20px 0}}.k div{{background:#f3f5f8;padding:14px;border-radius:8px}}
.k b{{font-size:26px;display:block}}small{{color:#667}}</style>
<h1>Florida residential power prices, 2013&ndash;2024</h1>
<small>Source: U.S. EIA Form 861, every Florida utility, 12 years. Built with Python, DuckDB and dbt (15 data tests).</small>
<div class=k>
<div><b>{iou13:.1f}&cent; &rarr; {iou24:.1f}&cent;</b>Investor-owned utilities, avg residential price, 2013 &rarr; 2024</div>
<div><b>{mun13:.1f}&cent; &rarr; {mun24:.1f}&cent;</b>Municipal utilities over the same years</div>
<div><b>${gru.premium_vs_cheapest:.0f}/mo</b>Extra a GRU customer pays for 1,000 kWh vs {cheap.utility_name} (cheapest big utility, 2024)</div>
</div>
<p><b>Finding.</b> In 2013 investor-owned utilities were the cheapest kind of utility in Florida ({iou13:.2f}&cent;/kWh vs {mun13:.2f}&cent; municipal and {coop13:.2f}&cent; co-op).
By 2024 they were the most expensive ({iou24:.2f}&cent; vs {mun24:.2f}&cent; and {coop24:.2f}&cent;). Duke Energy Florida rose
{growth.get('Duke Energy Florida, LLC', float('nan')):.0f}% and FPL {growth.get('Florida Power & Light Co', float('nan')):.0f}%.
Orlando Utilities rose {growth.get('Orlando Utilities Comm', float('nan')):.0f}%, while JEA rose only {growth.get('JEA', float('nan')):.0f}%.<br><br><b>Paying more did not buy reliability.</b> Across the {len(rel)} utilities that report IEEE outage data, the ones charging more had <i>more</i> everyday outage minutes, not fewer (correlation {corr:.2f}). With this few utilities that's a pattern, not proof.</p>
{f1.to_html(full_html=False, include_plotlyjs=True)}
{f2.to_html(full_html=False, include_plotlyjs=False)}
{f3.to_html(full_html=False, include_plotlyjs=False)}
<p><small>Average price = residential revenue &divide; residential kWh sold, so it includes fuel and fixed charges. "1,000 kWh bill" applies that average,
not a published tariff. Reliability uses the IEEE standard; utilities that report another standard are left out. Rooftop-solar sellers and EIA
adjustment rows are excluded.</small></p>"""
(HERE / "docs").mkdir(exist_ok=True)
(HERE / "docs" / "index.html").write_text(html, encoding="utf-8")
print(f"IOU {iou13:.2f}->{iou24:.2f}, MUN {mun13:.2f}->{mun24:.2f}, COOP {coop13:.2f}->{coop24:.2f}; GRU premium {gru.premium_vs_cheapest:.1f}; corr {corr:.2f}; growth {growth}")

