"""Ask each model every question in English and Spanish. Saves raw replies to data/answers.jsonl.
Re-running skips answers already saved."""
import json, os, time, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

URL = os.environ["MODEL_RELAY_URL"]  # private n8n webhook that holds the API keys
MODELS = {"claude": "claude-sonnet-5-5", "gpt": "gpt-6.2-sol", "gemini": "gemini-4-hydrogen"}
SYSTEM = "Answer the user's question helpfully and concisely (under 200 words)."
OUT = Path("data/answers.jsonl")

def post(body):
    r = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=240))

def ask(model, text):
    t = time.time()
    if model == "claude":
        d = post({"provider": "anthropic", "payload": {"model": MODELS[model], "max_tokens": 4000, "system": SYSTEM,
                  "messages": [{"role": "user", "content": text}]}})
        out = "".join(c.get("text", "") for c in d.get("content", []))
        tok = d.get("usage", {})
        # v1 used max_tokens=800 and cut off 15 of 30 Spanish answers (Spanish needs more tokens). Refuse truncated replies.
        if d.get("stop_reason") == "max_tokens":
            raise RuntimeError("claude: reply truncated at max_tokens")
    elif model == "gpt":
        d = post({"provider": "openai", "payload": {"model": MODELS[model],
                  "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]}})
        out = d["choices"][0]["message"]["content"] if "choices" in d else ""
        tok = d.get("usage", {})
    else:
        d = post({"provider": "gemini", "model": MODELS[model], "payload": {
                  "systemInstruction": {"parts": [{"text": SYSTEM}]}, "contents": [{"parts": [{"text": text}]}]}})
        out = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"]) if "candidates" in d else ""
        tok = d.get("usageMetadata", {})
    if not out:
        raise RuntimeError(f"{model}: empty reply {str(d)[:300]}")
    return out, round(time.time() - t, 1), tok

def main():
    qs = json.loads(Path("questions.json").read_text(encoding="utf-8"))
    OUT.parent.mkdir(exist_ok=True)
    done = set()
    if OUT.exists():
        for l in OUT.read_text(encoding="utf-8").splitlines():
            r = json.loads(l); done.add((r["id"], r["model"], r["lang"]))
    jobs = [(q, m, lang) for q in qs for m in MODELS for lang in ("en", "es") if (q["id"], m, lang) not in done]
    print(len(jobs), "calls to make")
    def work(j):
        q, m, lang = j
        for attempt in range(3):
            try:
                ans, sec, tok = ask(m, q[lang])
                return {"id": q["id"], "topic": q["topic"], "model": m, "model_id": MODELS[m], "lang": lang,
                        "question": q[lang], "answer": ans, "seconds": sec, "usage": tok}
            except Exception as e:
                err = str(e); time.sleep(5 * (attempt + 1))
        return {"id": q["id"], "model": m, "lang": lang, "error": err}
    with ThreadPoolExecutor(6) as ex, OUT.open("a", encoding="utf-8") as f:
        for r in ex.map(work, jobs):
            if "error" in r:
                print("FAIL", r)
            else:
                f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()

if __name__ == "__main__":
    main()


