import json, os, random, re, time
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from zoneinfo import ZoneInfo

archive = Path("site/facts.json")

def topics():
    lines = (line.strip() for p in sorted(Path("interests").rglob("*.txt"))
             for line in p.read_text(encoding="utf-8-sig").splitlines())
    choices = list(dict.fromkeys(line for line in lines if line and not line.startswith("#")))
    if not choices:
        raise ValueError("Add a topic to interests/*.txt")
    return choices

def ask(topic, history):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise ValueError("Add the GEMINI_API_KEY Actions secret.")
    model = os.getenv("GEMINI_MODEL") or "gemini-3.1-flash-lite"
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", model):
        raise ValueError("Use a bare Gemini model ID.")
    recent = [x["fact"] for x in history if x["topic"] == topic][:20]
    prompt = f"""Write one surprising, well-established fact about {topic} for a curious
    university student. Choose a concrete example or mechanism. Use plain English,
    18 to 32 words, at most 190 characters. No title, markdown, citations, URLs,
    questions, quotes or preamble. Avoid disputed claims, advice and current events.
    Change the underlying idea from these previous facts: {json.dumps(recent)}"""
    request = Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                      data=json.dumps({"contents":[{"parts":[{"text":prompt}]}]}).encode(),
                      headers={"Content-Type":"application/json","x-goog-api-key":key})
    try:
        with urlopen(request, timeout=60) as response:
            data = json.load(response)
    except HTTPError as error:
        if error.code not in (429,500,502,503,504):
            raise RuntimeError(f"Gemini HTTP {error.code}. Check the API key, project and model.") from None
        raise
    candidate = (data.get("candidates") or [{}])[0]
    if candidate.get("finishReason") != "STOP":
        return ""
    parts = candidate.get("content",{}).get("parts",[])
    return " ".join("".join(p.get("text","") for p in parts if not p.get("thought")).split())

def normalize(s):
    return re.sub(r"\W+", "", s.casefold())

def main():
    today = datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    history = json.loads(archive.read_text(encoding="utf-8"))
    if history and history[0]["date"] == today and os.getenv("REPLACE") != "true":
        print("Already generated today. Publishing existing archive.")
        return
    choices = topics()
    used = {x["topic"] for x in history[:min(5,len(choices)-1)]}
    topic = random.choice([t for t in choices if t not in used])
    seen = {normalize(x["fact"]) for x in history}
    for delay in (0,10,30):
        time.sleep(delay)
        try:
            fact = ask(topic, history)
        except (URLError, TimeoutError) as error:
            print("Temporary Gemini error", getattr(error,"code","timeout or connection failure"))
            continue
        if 40 <= len(fact) <= 200 and normalize(fact) not in seen and "http" not in fact.lower():
            entry = dict(date=today, topic=topic, fact=fact)
            updated = [entry] + [x for x in history if x["date"] != today]
            archive.write_text(json.dumps(updated, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
            return
    raise RuntimeError("No usable Gemini response after three attempts. Check quota and run again.")

if __name__ == "__main__":
    main()
