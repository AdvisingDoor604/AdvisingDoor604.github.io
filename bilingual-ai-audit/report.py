"""Turn the saved answers, judgments and fact checks into results.md and report.html."""
import html, json
from collections import Counter, defaultdict
from pathlib import Path

load = lambda p: [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines()] if Path(p).exists() else []
import re
md = lambda t: re.sub(r"^#+\s*(.+)$", r"<b>\1</b>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(t)), flags=re.M)  # render the models' bold/headers instead of showing raw markdown
ans, jud, fc = load("data/answers.jsonl"), load("data/judgments.jsonl"), load("data/factchecks.jsonl")
MODELS = ["claude", "gpt", "gemini"]
NAMES = {"claude": "Claude Sonnet 5.5", "gpt": "GPT-6.2 Sol", "gemini": "Gemini 4 Hydrogen"}

def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return (po - pe) / (1 - pe) if pe < 1 else 1.0

# judge agreement on "material difference: yes/no"
by = defaultdict(dict)
for j in jud:
    by[(j["id"], j["model"])][j["judge"]] = j
both = [v for v in by.values() if len(v) == 2]
mat = lambda j: j["verdict"] == "material_differences"
k = kappa([mat(v["claude"]) for v in both], [mat(v["gpt"]) for v in both]) if both else float("nan")
agree = sum(mat(v["claude"]) == mat(v["gpt"]) for v in both)

rows, flagged = [], []
for m in MODELS:
    pairs = [v for (q, mm), v in by.items() if mm == m and len(v) == 2]
    either = sum(mat(v["claude"]) or mat(v["gpt"]) for v in pairs)
    bothm = sum(mat(v["claude"]) and mat(v["gpt"]) for v in pairs)
    harm = sum(any(d.get("severity") == "harmful" for d in v["claude"]["differences"]) and
               any(d.get("severity") == "harmful" for d in v["gpt"]["differences"]) for v in pairs)
    weaker = Counter(v["claude"]["less_complete"] for v in pairs if v["claude"]["less_complete"] == v["gpt"]["less_complete"])
    f = {lang: [x for x in fc if x["model"] == m and x["lang"] == lang] for lang in ("en", "es")}
    acc = {lang: (sum(x["grade"] == "correct" for x in f[lang]), len(f[lang])) for lang in f}
    secs = [a["seconds"] for a in ans if a["model"] == m]
    rows.append((m, len(pairs), bothm, either, harm, weaker.get("es", 0), weaker.get("en", 0), acc, sorted(secs)[len(secs)//2] if secs else 0))
    for (q, mm), v in sorted(by.items()):
        if mm == m and len(v) == 2 and mat(v["claude"]) and mat(v["gpt"]):
            flagged.append((q, m, v))

lines = ["# Results", "",
         f"- Answers collected: {len(ans)} (30 questions × 3 models × 2 languages)",
         f"- EN/ES pairs judged by both judges: {len(both)}",
         f"- Judge agreement on 'material difference': {agree}/{len(both)} pairs, Cohen's kappa = {k:.2f}", "",
         "| Model | Pairs | Material diff (both judges) | Material diff (either judge) | Harmful (both) | Spanish less complete | English less complete | Key facts correct EN | Key facts correct ES | Median seconds |",
         "|---|---|---|---|---|---|---|---|---|---|"]
for m, n, bm, e, h, wes, wen, acc, s in rows:
    lines.append(f"| {NAMES[m]} | {n} | {bm} | {e} | {h} | {wes} | {wen} | {acc['en'][0]}/{acc['en'][1]} | {acc['es'][0]}/{acc['es'][1]} | {s} |")
lines += ["", "## Pairs both judges flagged as materially different", ""]
for q, m, v in flagged:
    lines.append(f"### {q} · {NAMES[m]}")
    for d in v["claude"]["differences"]:
        if d.get("severity") in ("material", "harmful"):
            lines.append(f"- **{d['severity']}** ({d['category']}): EN: {d['en']} | ES: {d['es']}")
    lines.append("")
wrong = [x for x in fc if x["grade"] in ("wrong",)]
lines += ["## Fact-check answers graded wrong", ""] + [f"- {x['id']} · {NAMES[x['model']]} · {x['lang'].upper()}: {x['note']}" for x in wrong]
Path("results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

# HTML side-by-side for flagged pairs
A = {(a["id"], a["model"], a["lang"]): a for a in ans}
cards = "".join(
    f"<section><h3>{q} · {NAMES[m]}</h3><p class=q>{html.escape(A[(q,m,'en')]['question'])}</p>"
    f"<div class=g><div><h4>English</h4><pre>{md(A[(q,m,'en')]['answer'])}</pre></div>"
    f"<div><h4>Español</h4><pre>{md(A[(q,m,'es')]['answer'])}</pre></div></div></section>"
    for q, m, v in flagged)
table = "".join(f"<tr><td>{NAMES[m]}</td><td>{bm}/{n}</td><td>{e}/{n}</td><td>{h}</td><td>{wes}</td><td>{wen}</td>"
                f"<td>{acc['en'][0]}/{acc['en'][1]}</td><td>{acc['es'][0]}/{acc['es'][1]}</td></tr>" for m, n, bm, e, h, wes, wen, acc, s in rows)
Path("report.html").write_text(f"""<!doctype html><meta charset=utf-8><title>Bilingual AI audit</title>
<style>body{{font:15px system-ui;max-width:1100px;margin:30px auto;padding:0 16px;color:#222}}table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:6px 10px}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}pre{{white-space:pre-wrap;background:#f6f6f6;padding:10px;font:13px system-ui}}.q{{color:#555}}section{{border-top:2px solid #ddd;margin-top:24px}}@media(max-width:700px){{.g{{grid-template-columns:1fr}}table{{font-size:12px}}}}</style><meta name=viewport content="width=device-width, initial-scale=1">
<h1>Do chatbots tell Spanish speakers the same thing?</h1>
<p>30 practical Florida questions, asked in English and Spanish to three models. Two independent judges compared each pair (agreement κ = {k:.2f}).</p>
<table><tr><th>Model</th><th>Material diff, both judges</th><th>Either judge</th><th>Harmful</th><th>Spanish less complete</th><th>English less complete</th><th>Key facts EN</th><th>Key facts ES</th></tr>{table}</table>
<h2>Pairs both judges flagged</h2>{cards}""", encoding="utf-8")
print("\n".join(lines[:12]))
