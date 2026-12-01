"""
Generate self-hosted, zero-dependency SVG graphics for virahitvin8's GitHub
profile portfolio:
  - assets/hero-banner.svg
  - assets/github-stats.svg
  - assets/top-languages.svg
  - assets/logos/nellore-twin-logo.svg
  - assets/logos/crafty-gis-logo.svg
  - assets/logos/khetmap-logo.svg

Can be run locally with `gh` CLI or automatically inside GitHub Actions using
GITHUB_TOKEN.
"""

from __future__ import annotations

import collections
import json
import os
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOGOS = ASSETS / "logos"


def fetch_github_stats() -> tuple[dict, list[tuple[str, float, str]]]:
    query = """
    {
      user(login: "virahitvin8") {
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          totalCount
          nodes {
            stargazerCount
            forkCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
        }
      }
    }
    """
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": query}).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "virahitvin8-profile-builder",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    else:
        raw = subprocess.check_output(
            ["gh", "api", "graphql", "-f", f"query={query}"], text=True
        )
        payload = json.loads(raw)

    user = payload["data"]["user"]
    repos = user["repositories"]["nodes"]
    lang_bytes: collections.Counter[str] = collections.Counter()
    lang_colors: dict[str, str] = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] += edge["size"]
            lang_colors[name] = edge["node"]["color"] or "#64748B"

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = [
        (name, (count / total_bytes) * 100.0, lang_colors[name])
        for name, count in lang_bytes.most_common(6)
    ]
    used_pct = sum(p for _, p, _ in top_langs)
    if used_pct < 99.9:
        top_langs.append(("Other", max(0.0, 100.0 - used_pct), "#64748B"))

    stats = {
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": user["contributionsCollection"]["totalCommitContributions"],
        "prs": user["contributionsCollection"]["totalPullRequestContributions"],
    }
    return stats, top_langs


def write_hero_banner() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="270" viewBox="0 0 1200 270" role="img" aria-label="N. Akshit Vinay — Geospatial Data Analyst and Remote Sensing Scholar">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090F1E"/>
      <stop offset="52%" stop-color="#0F2937"/>
      <stop offset="100%" stop-color="#0F766E"/>
    </linearGradient>
    <linearGradient id="accentLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#14B8A6"/>
      <stop offset="50%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#22C55E"/>
    </linearGradient>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#38BDF8" stroke-opacity="0.06" stroke-width="1"/>
    </pattern>
  </defs>

  <rect width="1200" height="270" rx="16" fill="url(#bgGrad)"/>
  <rect width="1200" height="270" rx="16" fill="url(#grid)"/>

  <!-- Topographic / Orbital Arcs -->
  <circle cx="1050" cy="135" r="195" fill="none" stroke="#14B8A6" stroke-opacity="0.18" stroke-width="1.5" stroke-dasharray="6 6"/>
  <circle cx="1050" cy="135" r="145" fill="none" stroke="#38BDF8" stroke-opacity="0.22" stroke-width="1.5"/>
  <circle cx="1050" cy="135" r="95" fill="none" stroke="#22C55E" stroke-opacity="0.24" stroke-width="1.2" stroke-dasharray="4 4"/>
  <circle cx="1050" cy="135" r="10" fill="#14B8A6" fill-opacity="0.9"/>
  <circle cx="932" cy="52" r="5" fill="#38BDF8"/>
  <circle cx="1152" cy="210" r="4" fill="#22C55E"/>

  <!-- Left Accent Bar -->
  <rect x="44" y="42" width="5" height="186" rx="2.5" fill="url(#accentLine)"/>

  <!-- Eyebrow -->
  <text x="68" y="64" fill="#5EEAD4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="700" letter-spacing="2">
    GEOSPATIAL DATA ANALYTICS  ·  REMOTE SENSING &amp; GIS  ·  PRECISION AGRICULTURE
  </text>

  <!-- Main Name -->
  <text x="68" y="116" fill="#FFFFFF" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="44" font-weight="800">
    N. Akshit Vinay
  </text>

  <!-- Subtitle -->
  <text x="68" y="152" fill="#CBD5E1" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="18" font-weight="400">
    Bridging Soil &amp; Crop Agronomy with Satellite Earth Observation, SQL/Python Analytics &amp; GeoAI
  </text>

  <!-- KPI Pills -->
  <g transform="translate(68, 180)">
    <rect x="0" y="0" width="170" height="34" rx="8" fill="#0F172A" stroke="#14B8A6" stroke-width="1.2"/>
    <text x="85" y="22" text-anchor="middle" fill="#5EEAD4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="700">M.Sc GIS · 10.0 CGPA</text>

    <rect x="184" y="0" width="188" height="34" rx="8" fill="#0F172A" stroke="#38BDF8" stroke-width="1.2"/>
    <text x="278" y="22" text-anchor="middle" fill="#7DD3FC" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="700">B.Sc (Hons) Agri · 8.78</text>

    <rect x="386" y="0" width="176" height="34" rx="8" fill="#0F172A" stroke="#22C55E" stroke-width="1.2"/>
    <text x="474" y="22" text-anchor="middle" fill="#86EFAC" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="700">CSIR–NGRI Trained</text>

    <rect x="576" y="0" width="206" height="34" rx="8" fill="#0F172A" stroke="#F59E0B" stroke-width="1.2"/>
    <text x="679" y="22" text-anchor="middle" fill="#FDE68A" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="700">Published · Agri Express</text>
  </g>

  <!-- Coordinates tag -->
  <text x="1156" y="246" text-anchor="end" fill="#64748B" font-family="monospace" font-size="11">
    14.4426° N, 79.9865° E  |  25.4358° N, 81.8463° E
  </text>
</svg>
"""
    (ASSETS / "hero-banner.svg").write_text(svg, encoding="utf-8")


def write_stats_card(stats: dict) -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="520" height="195" viewBox="0 0 520 195" role="img" aria-label="N. Akshit Vinay GitHub Stats">
  <rect x="1" y="1" width="518" height="193" rx="12" fill="#0D1117" stroke="#30363D" stroke-width="1.5"/>
  <text x="26" y="36" fill="#38BDF8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="16" font-weight="700">
    GitHub Activity &amp; Research Snapshot
  </text>
  <line x1="26" y1="50" x2="494" y2="50" stroke="#21262D" stroke-width="1"/>

  <!-- Left Column -->
  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="14">
    <circle cx="34" cy="79" r="5" fill="#14B8A6"/>
    <text x="48" y="84" fill="#C9D1D9">Public &amp; Owned Repos:</text>
    <text x="242" y="84" text-anchor="end" fill="#FFFFFF" font-weight="700">{stats["repos"]}</text>

    <circle cx="34" cy="112" r="5" fill="#F59E0B"/>
    <text x="48" y="117" fill="#C9D1D9">Total Stars Earned:</text>
    <text x="242" y="117" text-anchor="end" fill="#FFFFFF" font-weight="700">{stats["stars"]}</text>

    <circle cx="34" cy="145" r="5" fill="#38BDF8"/>
    <text x="48" y="150" fill="#C9D1D9">Total Commits (1Y):</text>
    <text x="242" y="150" text-anchor="end" fill="#FFFFFF" font-weight="700">{stats["commits"]}</text>

    <circle cx="34" cy="174" r="5" fill="#A78BFA"/>
    <text x="48" y="179" fill="#C9D1D9">Pull Requests Merged:</text>
    <text x="242" y="179" text-anchor="end" fill="#FFFFFF" font-weight="700">{stats["prs"]}</text>
  </g>

  <!-- Divider -->
  <line x1="268" y1="62" x2="268" y2="178" stroke="#21262D" stroke-width="1"/>

  <!-- Right Column: Academic & Domain Impact -->
  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">
    <rect x="288" y="64" width="206" height="50" rx="8" fill="#161B22" stroke="#1F6FEB" stroke-opacity="0.4"/>
    <text x="302" y="85" fill="#58A6FF" font-size="12" font-weight="700">ACADEMIC MERIT</text>
    <text x="302" y="103" fill="#E6EDF3" font-size="13" font-weight="600">10.0 M.Sc · 8.78 B.Sc GPA</text>

    <rect x="288" y="124" width="206" height="50" rx="8" fill="#161B22" stroke="#14B8A6" stroke-opacity="0.4"/>
    <text x="302" y="145" fill="#5EEAD4" font-size="12" font-weight="700">DOMAIN FOCUS</text>
    <text x="302" y="163" fill="#E6EDF3" font-size="13" font-weight="600">SQL · Python · Sentinel · GIS</text>
  </g>
</svg>
"""
    (ASSETS / "github-stats.svg").write_text(svg, encoding="utf-8")


def write_languages_card(langs: list[tuple[str, float, str]]) -> None:
    bar_width = 468.0
    x_cursor = 26.0
    bar_rects = []
    for name, pct, color in langs:
        w = max(2.0, (pct / 100.0) * bar_width)
        bar_rects.append(f'<rect x="{x_cursor:.1f}" y="66" width="{w:.1f}" height="10" fill="{color}"/>')
        x_cursor += w

    legend_items = []
    for idx, (name, pct, color) in enumerate(langs[:6]):
        col = idx % 2
        row = idx // 2
        lx = 26 + col * 242
        ly = 108 + row * 28
        legend_items.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" fill="#C9D1D9" font-size="13">{name}</text>'
            f'<text x="{lx + 215}" y="{ly}" text-anchor="end" fill="#8B949E" font-size="13" font-weight="600">{pct:.1f}%</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="520" height="195" viewBox="0 0 520 195" role="img" aria-label="Most Used Languages">
  <rect x="1" y="1" width="518" height="193" rx="12" fill="#0D1117" stroke="#30363D" stroke-width="1.5"/>
  <text x="26" y="36" fill="#5EEAD4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="16" font-weight="700">
    Most Used Languages (Across Owned Repos)
  </text>
  <line x1="26" y1="50" x2="494" y2="50" stroke="#21262D" stroke-width="1"/>
  <clipPath id="barClip"><rect x="26" y="66" width="468" height="10" rx="5"/></clipPath>
  <g clip-path="url(#barClip)">
    {"".join(bar_rects)}
  </g>
  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">
    {"".join(legend_items)}
  </g>
</svg>
"""
    (ASSETS / "top-languages.svg").write_text(svg, encoding="utf-8")


def write_custom_logos() -> None:
    LOGOS.mkdir(parents=True, exist_ok=True)

    nellore = """<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">
  <defs>
    <linearGradient id="ng" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0369A1"/>
      <stop offset="100%" stop-color="#0EA5E9"/>
    </linearGradient>
  </defs>
  <rect width="96" height="96" rx="22" fill="#0F172A" stroke="#38BDF8" stroke-width="2"/>
  <polygon points="48,18 76,34 48,50 20,34" fill="url(#ng)" fill-opacity="0.9"/>
  <polygon points="20,45 48,61 76,45 76,55 48,71 20,55" fill="#14B8A6" fill-opacity="0.85"/>
  <path d="M48 64 C48 64 38 75 38 80 A10 10 0 0 0 58 80 C58 75 48 64 48 64 Z" fill="#38BDF8"/>
</svg>"""
    (LOGOS / "nellore-twin-logo.svg").write_text(nellore, encoding="utf-8")

    crafty = """<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">
  <rect width="96" height="96" rx="22" fill="#052E16" stroke="#22C55E" stroke-width="2"/>
  <circle cx="48" cy="48" r="28" fill="none" stroke="#4ADE80" stroke-width="2" stroke-dasharray="5 4"/>
  <circle cx="48" cy="48" r="17" fill="none" stroke="#86EFAC" stroke-width="1.5"/>
  <path d="M48 26 C36 36 36 56 48 68 C60 56 60 36 48 26 Z" fill="#22C55E"/>
  <line x1="48" y1="30" x2="48" y2="66" stroke="#052E16" stroke-width="2"/>
</svg>"""
    (LOGOS / "crafty-gis-logo.svg").write_text(crafty, encoding="utf-8")

    khetmap = """<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">
  <rect width="96" height="96" rx="22" fill="#0A1F0A" stroke="#52B788" stroke-width="2"/>
  <polygon points="22,64 36,28 68,24 76,58 46,74" fill="#2D6A4F" stroke="#95D5B2" stroke-width="2.5"/>
  <circle cx="49" cy="48" r="7" fill="#FF6B35" stroke="#FFFFFF" stroke-width="2"/>
  <path d="M62 18 L78 30" stroke="#95D5B2" stroke-width="2" stroke-linecap="round"/>
</svg>"""
    (LOGOS / "khetmap-logo.svg").write_text(khetmap, encoding="utf-8")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    stats, langs = fetch_github_stats()
    write_hero_banner()
    write_stats_card(stats)
    write_languages_card(langs)
    write_custom_logos()
    print("Generated all SVGs cleanly:", stats)


if __name__ == "__main__":
    main()
