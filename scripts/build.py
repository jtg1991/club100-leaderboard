"""Embed results.csv and london.json into site/index.html so the page also works offline."""
import datetime, json, pathlib, re
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
h = (SITE / "index.html").read_text()
csv_text = (SITE / "results.csv").read_text().strip().replace("\\", "\\\\").replace("`", "\\`")
a = h.index("const EMBEDDED = `") + len("const EMBEDDED = `"); b = h.index("`;", a)
h = h[:a] + csv_text + h[b:]
ldn = json.dumps(json.loads((SITE / "london.json").read_text()), separators=(",", ":"))
h = re.sub(r"/\*LONDON\*/.*?/\*END\*/", lambda m: "/*LONDON*/" + ldn + "/*END*/", h, flags=re.S)
h = re.sub(r"const BUILT='[0-9-]+';", "const BUILT='%s';" % datetime.date.today().isoformat(), h)
(SITE / "index.html").write_text(h)
print("built", SITE / "index.html")
