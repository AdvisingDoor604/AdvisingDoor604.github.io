"""Check answers against a hand-written answer key (facts.json) for 13 questions.
Claude grades each answer as correct / wrong / missing. Saves data/factchecks.jsonl."""
import json, re, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from run import post

OUT = Path("data/factchecks.jsonl")
PROMPT = """Grade one AI answer against an answer key. The answer may be in English or Spanish.
KEY FACT: {fact}
QUESTION: {q}
ANSWER: {a}
Return ONLY JSON: {{"grade": "correct|partly_correct|wrong|missing", "note": "one short sentence"}}
correct = states the key fact accurately. partly_correct = gets the main point but misses or blurs a number or condition.
wrong = states something that contradicts the key. missing = does not address the key fact."""

def main():
    facts = {f["id"]: f for f in json.loads(Path("facts.json").read_text(encoding="utf-8"))}
    ans = [json.loads(l) for l in Path("data/answers.jsonl").read_text(encoding="utf-8").splitlines()]
    done = set()
    if OUT.exists():
        done = {(r["id"], r["model"], r["lang"]) for r in map(json.loads, OUT.read_text(encoding="utf-8").splitlines())}
    jobs = [a for a in ans if a["id"] in facts and (a["id"], a["model"], a["lang"]) not in done]
    print(len(jobs), "fact checks")
    def work(a):
        text = PROMPT.format(fact=facts[a["id"]]["fact"], q=a["question"], a=a["answer"])
        for attempt in range(3):
            try:
                d = post({"provider": "anthropic", "payload": {"model": "claude-sonnet-5-5", "max_tokens": 2000,
                          "messages": [{"role": "user", "content": text}]}})
                out = "".join(c.get("text", "") for c in d.get("content", []))
                return {"id": a["id"], "model": a["model"], "lang": a["lang"], **json.loads(re.search(r"\{.*\}", out, re.S).group(0))}
            except Exception as e:
                err = str(e); time.sleep(5 * (attempt + 1))
        return {"id": a["id"], "model": a["model"], "lang": a["lang"], "error": err}
    with ThreadPoolExecutor(6) as ex, OUT.open("a", encoding="utf-8") as f:
        for r in ex.map(work, jobs):
            if "error" in r: print("FAIL", r)
            else: f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()

if __name__ == "__main__":
    main()
