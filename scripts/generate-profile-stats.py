#!/usr/bin/env python3
"""Generate a small, dependency-free SVG card from public GitHub profile data."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from html import escape
from pathlib import Path

USER = "jouzia"
API = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "sjah-profile-stats-generator",
    "X-GitHub-Api-Version": "2022-11-28",
}


def get_json(url: str):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def fetch_repositories():
    items = []
    page = 1
    while page <= 10:
        batch = get_json(f"{API}/users/{USER}/repos?per_page=100&sort=updated&page={page}")
        if not batch:
            break
        items.extend(batch)
        if len(batch) < 100:
            break
        page += 1
        time.sleep(0.2)
    return items


def build_svg(profile, repositories):
    stars = sum(repo.get("stargazers_count", 0) for repo in repositories)
    forks = sum(repo.get("forks_count", 0) for repo in repositories)
    cards = [
        ("PUBLIC REPOSITORIES", str(profile.get("public_repos", len(repositories)))),
        ("STARS EARNED", str(stars)),
        ("FORKS", str(forks)),
        ("FOLLOWERS", str(profile.get("followers", 0))),
    ]
    positions = [28, 194, 360, 526]
    blocks = []
    for (label, value), x in zip(cards, positions):
        blocks.append(
            f'<g transform="translate({x} 0)">'
            f'<text x="0" y="68" class="label">{escape(label)}</text>'
            f'<text x="0" y="111" class="value">{escape(value)}</text>'
            f'</g>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="680" height="150" viewBox="0 0 680 150" role="img" aria-labelledby="title desc">
<title id="title">SJAH public GitHub statistics</title>
<desc id="desc">Public repositories, stars, forks and followers fetched from the GitHub public API.</desc>
<style>
  .label{{font:600 10px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:1.1px;fill:#8B929B}}
  .value{{font:700 32px Inter,Segoe UI,sans-serif;fill:#F5F7FA}}
  .sub{{font:9px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:1px;fill:#60A5FA}}
</style>
<rect x="1" y="1" width="678" height="148" rx="12" fill="#111315" stroke="#303844"/>
<text x="28" y="27" class="sub">SJAH / PUBLIC GITHUB OVERVIEW</text>
<circle cx="650" cy="24" r="4" fill="#60A5FA"/>
{''.join(blocks)}
<path d="M177 45V125M343 45V125M509 45V125" stroke="#303844"/>
<text x="28" y="137" class="sub">REFRESHED DAILY · PUBLIC PROFILE DATA</text>
</svg>'''


def main():
    profile = get_json(f"{API}/users/{USER}")
    repositories = fetch_repositories()
    output = Path("profile/github-stats.svg")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_svg(profile, repositories), encoding="utf-8")
    print(f"Wrote {output} using {len(repositories)} public repositories.")


if __name__ == "__main__":
    main()
