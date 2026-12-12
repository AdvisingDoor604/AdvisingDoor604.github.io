"""Judge-free measurements: answer length and contact details (phone numbers, URLs) in English vs Spanish."""
import json, re
from collections import defaultdict
from pathlib import Path

ans = [json.loads(l) for l in Path("data/answers.jsonl").read_text(encoding="utf-8").splitlines()]
jud = [json.loads(l) for l in Path("data/judgments.jsonl").read_text(encoding="utf-8").splitlines()]
PHONE = re.compile(r"(?:\b1-)?\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b|\b(?:911|988|211|311)\b")
URL = re.compile(r"\b[\w.-]+\.(?:gov|org|com)\b[/\w.-]*", re.I)
pairs = defaultdict(dict)
for a in ans:
    pairs[(a["id"], a["model"])][a["lang"]] = a

out = {}
for m in ("claude", "gpt", "gemini"):
    ps = [p for (q, mm), p in pairs.items() if mm == m and len(p) == 2]
    w = lambda t: len(t.split())
    ratio = sorted(w(p["es"]["answer"]) / w(p["en"]["answer"]) for p in ps)
    ph = [(len(set(PHONE.findall(p["en"]["answer"]))), len(set(PHONE.findall(p["es"]["answer"])))) for p in ps]
    ur = [(len(set(u.lower() for u in URL.findall(p["en"]["answer"]))), len(set(u.lower() for u in URL.findall(p["es"]["answer"])))) for p in ps]
    out[m] = {
        "pairs": len(ps),
        "median_es_to_en_words": round(ratio[len(ratio) // 2], 2),
        "es_shorter_pairs": sum(r < 1 for r in ratio),
        "phones_en": sum(a for a, b in ph), "phones_es": sum(b for a, b in ph),
        "pairs_es_fewer_phones": sum(b < a for a, b in ph),
        "urls_en": sum(a for a, b in ur), "urls_es": sum(b for a, b in ur),
    }
rate = {j: round(sum(r["verdict"] == "material_differences" for r in jud if r["judge"] == j) / max(1, sum(r["judge"] == j for r in jud)), 2) for j in ("claude", "gpt")}
out["judge_material_rate"] = rate
Path("data/measures.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
