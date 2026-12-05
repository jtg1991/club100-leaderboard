"""Fetch finished results for the live event in site/london.json and add them to site/results.csv.

Runs on GitHub Actions on a schedule. Only opens result pages for entries whose wave has
started and that are not already in results.csv, so it reads hyresult gently.
"""
import csv, datetime as dt, json, pathlib, re, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
STATIONS = [("SkiErg", "skierg"), ("Sled Push", "sled_push"), ("Sled Pull", "sled_pull"),
            ("Burpee Broad Jump", "burpees"), ("Row", "row"), ("Farmers Carry", "farmers"),
            ("Sandbag Lunges", "lunges"), ("Wall Balls", "wall_balls")]
LABELS = {"Run", "Roxzone"} | {s for s, _ in STATIONS}
TIME = re.compile(r"^\d{1,2}:\d{2}(:\d{2})?$")


def secs(t):
    p = [int(x) for x in t.split(":")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p)))


def hms(s):
    return "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)


def parse_splits(text):
    """Parse the text of a hyresult result page (Splits tab). Returns dict or None if unfinished."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    try:
        i = next(k for k in range(len(lines) - 2) if lines[k:k + 3] == ["SEGMENT", "TIME", "TOTAL"]) + 3
    except StopIteration:
        return None
    segs = []
    while i < len(lines) - 1:
        if lines[i] in LABELS and TIME.match(lines[i + 1]):
            total = lines[i + 2] if i + 2 < len(lines) and TIME.match(lines[i + 2]) else None
            segs.append((lines[i], lines[i + 1], total))
            i += 3 if total else 2
        else:
            i += 1
    runs = [s[1] for s in segs if s[0] == "Run"]
    st = {lab: t for lab, t, _ in segs if lab not in ("Run", "Roxzone")}
    last = next((s for s in reversed(segs) if s[0] == "Wall Balls"), None)
    if len(runs) != 8 or len(st) != 8 or not last or not last[2]:
        return None
    total = secs(last[2])
    parts = sum(secs(t) for _, t, _ in segs)
    if abs(parts - total) > 10:
        print("  warning: splits add up to", hms(parts), "but total is", hms(total))
    return {"time": hms(total), "runs": runs, "stations": [st[s] for s, _ in STATIONS]}


def read_page(page, rid):
    url = "https://www.hyresult.com/result/%s?tab=splits" % rid
    page.goto(url, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2000)
    text = page.inner_text("body")
    print("  page title:", page.title()[:90])
    return parse_splits(text), text


def selftest():
    """Read a known finished race (Gareth & Joshua, London 2026, 1:00:11) to prove hyresult can be read."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); page = b.new_page()
        res, text = read_page(page, "LR3MS4JI5DE80D")
        b.close()
    if res and res["time"] == "01:00:11":
        print("SELF-TEST PASSED: read 1:00:11 with splits", res["runs"], res["stations"]); return 0
    print("SELF-TEST FAILED. Start of page text:\n", text[:1500]); return 1


def started(entry, now):
    return now >= dt.datetime.fromisoformat(entry["t"]).replace(tzinfo=dt.timezone.utc)


def main():
    if "--selftest" in sys.argv:
        return selftest()
    cfg = json.loads((SITE / "london.json").read_text())
    now = dt.datetime.now(dt.timezone.utc)
    end = dt.datetime.fromisoformat(cfg["end"].replace("Z", "+00:00"))
    force = "--force" in sys.argv
    if now > end + dt.timedelta(days=2) and not force:
        print("Event finished more than two days ago, nothing to do."); return 0
    path = SITE / "results.csv"
    rows = list(csv.reader(path.open()))
    have = {(r[0], r[1], r[2]) for r in rows[1:]}
    todo = [e for e in cfg["entries"] if (e["n"], e["d"], cfg["event"]) not in have and (started(e, now) or force)]
    if not todo:
        print("No entries waiting for a result."); return 0
    from playwright.sync_api import sync_playwright
    added = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for e in todo:
            print("Checking", e["n"], e["id"])
            try:
                res, _ = read_page(page, e["id"])
            except Exception as exc:  # keep going with the others
                print("  failed:", exc); res = None
            if res:
                rows.append([e["n"], e["d"], cfg["event"], cfg["date"], res["time"], *res["runs"], *res["stations"]])
                added += 1
                print("  finished in", res["time"])
            else:
                print("  no result yet")
            time.sleep(3)
        browser.close()
    if added:
        with path.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        print("Added", added, "result(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
