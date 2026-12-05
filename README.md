# Club 100 Hyrox Leaderboard

The site Club 100 members use to follow each other's HYROX results.

- `site/` is what Netlify publishes: `index.html`, `results.csv` (every result) and `london.json` (the live race weekend: who is racing, wave times and hyresult links).
- `scripts/update.py` reads finished results for the live weekend from hyresult and adds them to `results.csv`.
- `.github/workflows/update-results.yml` runs that script every 15 minutes during a live weekend. When it finds a new result it saves it here, and Netlify republishes the site automatically.

## Running an update by hand
Actions tab, "Update race results", "Run workflow".

## A new race weekend
Edit `site/london.json`: the event name, its first day, when it ends, and each Club 100 entry with division, wave time (UK time) and the hyresult result ID from the start list.
