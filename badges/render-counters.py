"""Render bold, red counters; refresh public owned-repository stars."""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path("badges")
OWNER = "MohammadAsadolahi"
STARS_ICON = '<path d="M12 2.5l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5-5.8-3.1-5.8 3.1 1.1-6.5-4.7-4.6 6.5-.9z" fill="#ffffff"/>'
SCHOLAR_ICON = '<path d="M1 8.5 12 3l11 5.5L12 14zM5 12v5c3.9 4.2 10.1 4.2 14 0v-5l-7 3.5z" fill="#ffffff"/><path d="M22 9v8" stroke="#ffffff" stroke-width="1.5"/>'

def render(label, value, icon, path):
    value = str(value)
    if not re.fullmatch(r"[0-9]+|pending", value):
        raise ValueError("Invalid badge value")
    left = 44 + 8 * len(label)
    right = max(48, 16 + 12 * len(value))
    width = left + right
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="32" viewBox="0 0 {width} 32" role="img" aria-label="{escape(label)}: {escape(value)}">
  <title>{escape(label)}: {escape(value)}</title>
  <rect width="{left}" height="32" fill="#0d1117"/>
  <rect x="{left}" width="{right}" height="32" fill="#161b22"/>
  <g transform="translate(8 4)">{icon}</g>
  <g font-family="Verdana, DejaVu Sans, sans-serif" text-anchor="middle" font-weight="700">
    <text x="{(left + 32) / 2:g}" y="20" font-size="10.5" letter-spacing="0.7" fill="#ffffff">{escape(label)}</text>
    <text x="{left + right / 2:g}" y="21" font-size="16" fill="#ff5555">{escape(value)}</text>
  </g>
</svg>
'''
    path.write_text(svg, encoding="utf-8")

def fetch_stars():
    total = 0
    page = 1
    while True:
        url = f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}"
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-badges"}
        if os.environ.get("GH_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=30) as response:
            repos = json.load(response)
        if not isinstance(repos, list):
            raise ValueError("Unexpected GitHub API response")
        for repo in repos:
            if repo["owner"]["login"].lower() != OWNER.lower() or repo["private"]:
                continue
            count = repo["stargazers_count"]
            if type(count) is not int or count < 0:
                raise ValueError("Invalid repository star count")
            total += count
        if len(repos) < 100:
            return total
        page += 1
        if page > 100:
            raise ValueError("Repository pagination limit exceeded")

if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    if sys.argv[1:] == ["stars"]:
        render("STARS", fetch_stars(), STARS_ICON, ROOT / "github-stars.svg")
    elif sys.argv[1:] == ["scholar"]:
        data = json.loads((ROOT / "google-scholar-citations.json").read_text())
        render("GOOGLE SCHOLAR CITATIONS", data["message"], SCHOLAR_ICON, ROOT / "google-scholar-citations.svg")
    else:
        raise SystemExit("Usage: render-counters.py stars|scholar")
