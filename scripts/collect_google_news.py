"""Collects Bitcoin headlines per day from the Google News RSS search (no key needed).
One request per day D: q = bitcoin after:D before:D+1, which returns headlines stamped D and D+1 (US Pacific days).
Resumable: one JSON line per finished query day in OUT. Three passes (every 3rd day first)."""
import json, os, re, sys, time, html, datetime as dt
import requests

OUT = sys.argv[1]
START, END = dt.date(2019, 7, 1), dt.date(2026, 12, 12)
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        try:
            done.add(json.loads(line)["query_day"])
        except Exception:
            pass
days = [START + dt.timedelta(d) for d in range((END - START).days + 1)]
order = [d for k in range(3) for i, d in enumerate(days) if i % 3 == k]
todo = [d for d in order if d.isoformat() not in done]
print(f"{len(done)} days done, {len(todo)} to do", flush=True)

for n, day in enumerate(todo):
    url = (f"https://news.google.com/rss/search?q=bitcoin+after:{day.isoformat()}+before:"
           f"{(day + dt.timedelta(1)).isoformat()}&hl=en-US&gl=US&ceid=US:en")
    for attempt in range(6):
        try:
            r = requests.get(url, headers=HEADERS, timeout=60)
            if r.status_code == 200 and "<rss" in r.text[:300]:
                rows = []
                for item in re.findall(r"<item>(.*?)</item>", r.text, flags=re.S):
                    title = re.search(r"<title>(.*?)</title>", item, flags=re.S)
                    pub = re.search(r"<pubDate>(.*?)</pubDate>", item)
                    src = re.search(r"<source[^>]*>(.*?)</source>", item, flags=re.S)
                    if title and pub:
                        rows.append({"t": html.unescape(title.group(1)), "p": pub.group(1),
                                     "s": html.unescape(src.group(1)) if src else ""})
                with open(OUT, "a") as f:
                    f.write(json.dumps({"query_day": day.isoformat(), "items": rows}) + "\n")
                break
            reason = f"HTTP {r.status_code}"
        except Exception as e:
            reason = type(e).__name__
        pause = min(600, 30 * 2 ** attempt)
        print(f"{dt.datetime.now(dt.UTC):%H:%M:%S} {day} attempt {attempt + 1} failed ({reason}); sleeping {pause}s", flush=True)
        time.sleep(pause)
    else:
        print(f"{day} skipped after 6 attempts", flush=True)
    if n % 100 == 0:
        print(f"{dt.datetime.now(dt.UTC):%H:%M:%S} progress: {n} of {len(todo)} this run", flush=True)
    time.sleep(2.5)
print("finished", flush=True)
