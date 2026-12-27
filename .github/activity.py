"""Build a rolling-year activity card using public GitHub data only."""
from datetime import date, timedelta
from itertools import groupby
import json
from pathlib import Path
import re
from urllib.request import urlopen


def fetch(url):
    with urlopen(url, timeout=30) as response:
        return response.read().decode()


def render(calendar, followers):
    days = {date.fromisoformat(day): level != "0" for day, level in
            re.findall(r'data-date="([0-9-]+)"[^>]*data-level="([0-4])"', calendar)}
    end = max(days)
    # Require a complete year so partial responses cannot reset the card.
    active = [days[end - timedelta(days=i)] for i in reversed(range(365))]
    runs = [len(list(group)) for on, group in groupby(active) if on]
    # Allow the current day to finish before ending yesterday's streak.
    current = runs[-1] if any(active[-2:]) else 0
    metrics = [(current, "Current streak"), (max(runs, default=0), "Best streak"),
               (sum(active), "Active days"), (int(followers), "Followers")]
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 114" '
             'font-family="Arial, sans-serif" text-anchor="middle">',
             '<rect width="700" height="114" rx="8" fill="#1a1b27"/>']
    for i, (value, label) in enumerate(metrics):
        x = 87.5 + 175 * i
        lines.append(f'<text x="{x}" y="41" fill="#bb9af7" font-size="30" font-weight="bold">{value}</text>')
        lines.append(f'<text x="{x}" y="65" fill="#c0caf5" font-size="16">{label}</text>')
    lines.append(f'<text x="350" y="97" fill="#73daca" font-size="14">365 days ending {end} · Streaks in days</text>')
    return "\n".join(lines) + "\n</svg>\n"


if __name__ == "__main__":
    calendar = fetch("https://github.com/users/Jayan1463/contributions")
    user = json.loads(fetch("https://api.github.com/users/Jayan1463"))
    Path("assets/activity/streak.svg").write_text(render(calendar, user["followers"]))
