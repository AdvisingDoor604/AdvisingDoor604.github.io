"""Normalize judge output: some replies came back with padded keys (" verdict") or the differences list as a string.
Rows that still can't be read are dropped so judge.py re-asks them."""
import ast, json
from pathlib import Path

P = Path("data/judgments.jsonl")
keep, dropped = [], 0
for line in P.read_text(encoding="utf-8").splitlines():
    r = {k.strip(): v for k, v in json.loads(line).items()}
    if isinstance(r.get("differences"), str):
        try:
            r["differences"] = ast.literal_eval(r["differences"])
        except Exception:
            r["differences"] = None
    if r.get("verdict") in ("consistent", "minor_differences", "material_differences") and isinstance(r.get("differences"), list):
        keep.append(r)
    else:
        dropped += 1
P.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
print(f"kept {len(keep)}, dropped {dropped} for re-judging")
