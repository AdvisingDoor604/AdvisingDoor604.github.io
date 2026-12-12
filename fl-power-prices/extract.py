"""Pull Florida rows out of EIA Form 861 (2013-2024) into DuckDB tables raw_sales and raw_reliability.
Source zips live in raw/ exactly as downloaded from eia.gov."""
import io, re, zipfile
from pathlib import Path
import duckdb, pandas as pd

RAW = Path(__file__).parent / "raw"

def data_rows(df):
    """Keep rows whose first cell is a 4-digit year (drops the multi-row headers, which vary by year)."""
    return df[pd.to_numeric(df[0], errors="coerce").between(2000, 2100)]

def sheet(z, pattern, sheet_name=0):
    name = next(n for n in z.namelist() if re.search(pattern, n))
    return name, pd.read_excel(io.BytesIO(z.read(name)), sheet_name=sheet_name, header=None)

sales, rel = [], []
for zp in sorted(RAW.glob("f861*.zip")):
    year = int(zp.stem[-4:])
    z = zipfile.ZipFile(zp)
    name, df = sheet(z, r"Sales_Ult_Cust_\d{4}\.xls")
    # The residential block's position moves between years (2019 adds a "Short Form" column),
    # so find the column headed RESIDENTIAL and check the three sub-headers under it.
    off = next(i for i, v in enumerate(df.iloc[0]) if str(v).strip().upper() == "RESIDENTIAL")
    subs = [str(df.iat[1, off + k]).strip() for k in range(3)]
    assert subs == ["Revenues", "Sales", "Customers"], f"{zp.name}: unexpected sub-headers {subs}"
    has_ba = off
    d = data_rows(df)
    s = pd.DataFrame({
        "year": d[0].astype(int), "utility_id": pd.to_numeric(d[1], errors="coerce"), "utility_name": d[2],
        "part": d[3], "service_type": d[4], "state": d[6], "ownership": d[7],
        "res_revenue_k": pd.to_numeric(d[off], errors="coerce"),
        "res_sales_mwh": pd.to_numeric(d[off + 1], errors="coerce"),
        "res_customers": pd.to_numeric(d[off + 2], errors="coerce"),
        "source_file": f"{zp.name}/{name}"})
    sales.append(s[s.state == "FL"])

    name, df = sheet(z, r"Reliability_\d{4}\.xls")
    # Use the IEEE-standard block. Find its "All Events" and "Without Major Event Days" groups by header text,
    # then confirm SAIDI/SAIFI sit under each, because positions shift between years.
    # Two header styles: through 2023 one row reads "SAIDI With MED ... SAIDI Without MED"; 2024 uses grouped headers
    # ("All Events (With Major Event Days)" / "Without Major Event Days"). Either way the IEEE block starts at the
    # "IEEE Standard" column s: SAIDI/SAIFI with MED at s, s+1 and without MED at s+3, s+4. Check the text to be sure.
    w = next(i for i, v in enumerate(df.iloc[0]) if str(v).strip() == "IEEE Standard")
    n = w + 3
    top = " ".join(str(df.iat[1, w]).split()) + " | " + " ".join(str(df.iat[1, n]).split())
    assert ("SAIDI With MED" in top and "SAIDI Without MED" in top) or ("All Events" in top and "Without Major" in top), \
        f"{zp.name}: unexpected reliability layout: {top}"
    st, ow = 3, 4
    assert str(df.iat[1, st]) in ("State", "nan") and str(df.iat[1, ow]) in ("Ownership", "nan")
    d = data_rows(df)
    r = pd.DataFrame({
        "year": d[0].astype(int), "utility_id": pd.to_numeric(d[1], errors="coerce"), "utility_name": d[2], "state": d[st],
        "ownership": d[ow],
        "saidi_with_med": pd.to_numeric(d[w], errors="coerce"), "saifi_with_med": pd.to_numeric(d[w + 1], errors="coerce"),
        "saidi_no_med": pd.to_numeric(d[n], errors="coerce"), "saifi_no_med": pd.to_numeric(d[n + 1], errors="coerce"),
        "source_file": f"{zp.name}/{name}"})
    rel.append(r[r.state == "FL"])
    print(year, "sales rows", len(sales[-1]), "reliability rows", len(rel[-1]), f"residential at col {has_ba}")

con = duckdb.connect(str(Path(__file__).parent / "fl_power.duckdb"))
for t, frames in (("raw_sales", sales), ("raw_reliability", rel)):
    df = pd.concat(frames, ignore_index=True)
    con.execute(f"create or replace table {t} as select * from df")
    print(t, con.execute(f"select count(*) from {t}").fetchone()[0])

