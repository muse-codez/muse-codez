#!/usr/bin/env python3
"""Generate the living parts of the muse-codez profile README.

Reads real GitHub data with the gh CLI, draws custom animated SVGs
(header, neural waveform, pet, footer) and rewrites the LIVE section
of README.md between the LIVE-START / LIVE-END markers.

No third-party badge services. Everything visual is generated here.
"""

import json
import subprocess
import xml.sax.saxutils as sax
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOGIN = "muse-codez"

GRAPHQL = """
query {
  user(login: "muse-codez") {
    createdAt
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 20, orderBy: {field: UPDATED_AT, direction: DESC}, privacy: PUBLIC) {
      nodes {
        name
        languages(first: 6) { edges { size node { name color } } }
      }
    }
  }
}
"""


def gh_json(args):
    out = subprocess.run(["gh", "api", *args], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def fetch():
    data = gh_json(["graphql", "-f", f"query={GRAPHQL}"])["data"]["user"]
    commits = gh_json(["search/commits?q=author:muse-codez&sort=author-date&order=desc&per_page=5"])["items"]
    return data, commits


def esc(text):
    return sax.escape(str(text))


def streak(days):
    by_date = {d["date"]: d["contributionCount"] for d in days}
    today = date.today()
    cursor = today if by_date.get(today.isoformat(), 0) > 0 else today.fromordinal(today.toordinal() - 1)
    count = 0
    while by_date.get(cursor.isoformat(), 0) > 0:
        count += 1
        cursor = cursor.fromordinal(cursor.toordinal() - 1)
    return count


def mood(today_count):
    if today_count == 0:
        return ("DORMANT", "unit is asleep. feed it a commit.", "#6b7280")
    if today_count <= 2:
        return ("WARMING UP", "circuits humming, coffee loading.", "#a855f7")
    if today_count <= 7:
        return ("IN FLOW", "shipping. do not disturb.", "#c084fc")
    return ("OVERDRIVE", "unstoppable. commits everywhere.", "#e879f9")


def bar(pct, width=18):
    filled = round(pct / 100 * width)
    return "█" * filled + "░" * (width - filled)


def header_svg():
    return """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="380" viewBox="0 0 1200 380">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#0d0217"/><stop offset=".55" stop-color="#2a0a4a"/><stop offset="1" stop-color="#0d0217"/>
</linearGradient>
<linearGradient id="vio" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#7c3aed"/><stop offset=".5" stop-color="#a855f7"/><stop offset="1" stop-color="#e879f9"/>
</linearGradient>
<radialGradient id="core" cx=".5" cy=".5" r=".5">
<stop offset="0" stop-color="#e879f9" stop-opacity=".9"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="1200" height="380" fill="url(#bg)"/>
<g stroke="#7c3aed" stroke-opacity=".14"><path d="M0 95H1200M0 190H1200M0 285H1200M150 0V380M450 0V380M750 0V380M1050 0V380"/></g>
<circle cx="600" cy="170" r="150" fill="url(#core)"><animate attributeName="r" values="130;165;130" dur="6s" repeatCount="indefinite"/></circle>
<circle cx="600" cy="170" r="120" fill="none" stroke="#a855f7" stroke-opacity=".5" stroke-dasharray="4 10">
<animateTransform attributeName="transform" type="rotate" from="0 600 170" to="360 600 170" dur="24s" repeatCount="indefinite"/></circle>
<circle cx="600" cy="170" r="88" fill="none" stroke="#e879f9" stroke-opacity=".35" stroke-dasharray="2 8">
<animateTransform attributeName="transform" type="rotate" from="360 600 170" to="0 600 170" dur="14s" repeatCount="indefinite"/></circle>
<g font-family="monospace" font-weight="bold" text-anchor="middle">
<text x="604" y="188" font-size="92" fill="#e879f9" opacity=".55">MUSE-CODEZ<animate attributeName="opacity" values=".55;.05;.55" dur="3.7s" repeatCount="indefinite"/></text>
<text x="596" y="188" font-size="92" fill="#7c3aed" opacity=".55">MUSE-CODEZ<animate attributeName="opacity" values=".05;.55;.05" dur="3.7s" repeatCount="indefinite"/></text>
<text x="600" y="188" font-size="92" fill="#ffffff">MUSE-CODEZ</text>
</g>
<text x="600" y="238" font-family="monospace" font-size="22" fill="#c084fc" text-anchor="middle" letter-spacing="6">LIVING PROFILE // v2</text>
<text x="600" y="272" font-family="monospace" font-size="15" fill="#8b7bb8" text-anchor="middle">this readme is alive. it rewrites itself every day.</text>
<rect x="0" y="0" width="1200" height="26" fill="#a855f7" opacity=".12"><animate attributeName="y" values="-30;380" dur="7s" repeatCount="indefinite"/></rect>
<rect x="468" y="300" width="14" height="24" fill="#e879f9"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>
<text x="490" y="320" font-family="monospace" font-size="18" fill="#e9d5ff">_booting muse-os…</text>
</svg>
"""


def wave_svg(days):
    recent = days[-182:]
    peak = max((d["contributionCount"] for d in recent), default=1) or 1
    width, height, base = 1200, 220, 190
    bw = width / len(recent)
    bars = []
    for i, d in enumerate(recent):
        h = max(4, d["contributionCount"] / peak * 150)
        x = i * bw
        color = "#7c3aed" if d["contributionCount"] == 0 else ("#a855f7" if d["contributionCount"] < 4 else "#e879f9")
        bars.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{max(1.5, bw - 1.5):.1f}" height="{h:.1f}" rx="2" fill="{color}" opacity="{.35 if d["contributionCount"] == 0 else .95}"/>')
    total = sum(d["contributionCount"] for d in recent)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="220" viewBox="0 0 1200 220">
<rect width="1200" height="220" fill="#12041f"/>
<text x="24" y="34" font-family="monospace" font-size="16" fill="#c084fc" letter-spacing="3">NEURAL ACTIVITY // LAST 182 DAYS // {total} COMMITS</text>
<line x1="24" y1="190" x2="1176" y2="190" stroke="#7c3aed" stroke-opacity=".4"/>
<rect x="0" y="40" width="60" height="150" fill="#e879f9" opacity=".08"><animate attributeName="x" values="-60;1200" dur="9s" repeatCount="indefinite"/></rect>
{''.join(bars)}
</svg>
"""


def pet_svg(state, label, color, today_count):
    eyes = {
        "DORMANT": '<rect x="262" y="118" width="36" height="6" fill="#0d0217"/><rect x="342" y="118" width="36" height="6" fill="#0d0217"/>',
        "WARMING UP": '<rect x="268" y="112" width="24" height="24" rx="6" fill="#0d0217"/><rect x="348" y="112" width="24" height="24" rx="6" fill="#0d0217"/>',
        "IN FLOW": '<rect x="268" y="112" width="24" height="24" rx="6" fill="#0d0217"/><rect x="348" y="112" width="24" height="24" rx="6" fill="#0d0217"/><rect x="276" y="120" width="8" height="8" fill="#fff"/><rect x="356" y="120" width="8" height="8" fill="#fff"/>',
        "OVERDRIVE": '<rect x="268" y="112" width="24" height="24" rx="6" fill="#0d0217"/><rect x="348" y="112" width="24" height="24" rx="6" fill="#0d0217"/><rect x="276" y="120" width="8" height="8" fill="#e879f9"/><rect x="356" y="120" width="8" height="8" fill="#e879f9"/>',
    }[state]
    mouth = '<rect x="296" y="152" width="48" height="6" fill="#0d0217"/>' if state != "DORMANT" else '<rect x="304" y="152" width="32" height="6" fill="#0d0217"/>'
    extra = ""
    if state == "DORMANT":
        extra = '<text x="430" y="80" font-family="monospace" font-size="22" fill="#8b7bb8">Z<animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></text><text x="458" y="58" font-family="monospace" font-size="26" fill="#8b7bb8">z<animate attributeName="opacity" values=".2;1;.2" dur="2s" repeatCount="indefinite"/></text><text x="488" y="34" font-family="monospace" font-size="30" fill="#8b7bb8">Z<animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></text>'
    if state == "OVERDRIVE":
        extra = '<text x="180" y="60" font-family="monospace" font-size="26" fill="#e879f9">⚡<animate attributeName="opacity" values="1;.2;1" dur=".6s" repeatCount="indefinite"/></text><text x="440" y="60" font-family="monospace" font-size="26" fill="#e879f9">⚡<animate attributeName="opacity" values=".2;1;.2" dur=".6s" repeatCount="indefinite"/></text>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="280" viewBox="0 0 1200 280">
<rect width="1200" height="280" fill="#12041f"/>
<text x="24" y="34" font-family="monospace" font-size="16" fill="#c084fc" letter-spacing="3">UNIT-01 // LIVES ON YOUR COMMITS</text>
<g><rect x="252" y="86" width="136" height="110" rx="14" fill="{color}"/><rect x="282" y="58" width="76" height="34" rx="8" fill="{color}"/><circle cx="320" cy="52" r="10" fill="#e879f9"><animate attributeName="r" values="8;12;8" dur="1.6s" repeatCount="indefinite"/></circle><line x1="320" y1="42" x2="320" y2="58" stroke="#e879f9" stroke-width="4"/>{eyes}{mouth}<rect x="252" y="196" width="136" height="18" rx="6" fill="{color}" opacity=".6"/><rect x="272" y="214" width="24" height="26" rx="4" fill="{color}"/><rect x="344" y="214" width="24" height="26" rx="4" fill="{color}"/>{extra}</g>
<text x="600" y="130" font-family="monospace" font-size="34" fill="#ffffff" text-anchor="middle">{state}</text>
<text x="600" y="168" font-family="monospace" font-size="17" fill="#c084fc" text-anchor="middle">{esc(label)}</text>
<text x="600" y="202" font-family="monospace" font-size="15" fill="#8b7bb8" text-anchor="middle">commits today: {today_count} // it eats commits to stay awake</text>
</svg>
"""


def footer_svg():
    bars = "".join(
        f'<rect x="{40 + i * 46}" y="{120 - h}" width="26" height="{h}" rx="4" fill="#a855f7"><animate attributeName="height" values="{h};{max(10, h - 40)};{h}" dur="{1 + (i % 5) * .3}s" repeatCount="indefinite"/><animate attributeName="y" values="{120 - h};{120 - max(10, h - 40)};{120 - h}" dur="{1 + (i % 5) * .3}s" repeatCount="indefinite"/></rect>'
        for i, h in enumerate([40, 70, 55, 90, 65, 80, 45, 95, 60, 75, 50, 85, 40, 70, 58, 88, 62, 78, 48, 92, 66, 74, 44, 86, 56])
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="200" viewBox="0 0 1200 200">
<rect width="1200" height="200" fill="#0d0217"/>
{bars}
<text x="600" y="168" font-family="monospace" font-size="24" fill="#e9d5ff" text-anchor="middle" letter-spacing="8">END OF TRANSMISSION</text>
<text x="600" y="192" font-family="monospace" font-size="13" fill="#8b7bb8" text-anchor="middle">muse-codez // signal returns tomorrow</text>
</svg>
"""


def main():
    data, events = fetch()
    cal = data["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    today = date.today().isoformat()
    today_count = next((d["contributionCount"] for d in days if d["date"] == today), 0)
    total = cal["totalContributions"]
    commits = data["contributionsCollection"]["totalCommitContributions"]
    created = datetime.fromisoformat(data["createdAt"].replace("Z", "+00:00")).date()
    age_days = (date.today() - created).days
    state, label, color = mood(today_count)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    langs = {}
    lang_colors = {}
    for repo in data["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            langs[name] = langs.get(name, 0) + edge["size"]
            lang_colors[name] = edge["node"]["color"] or "#7c3aed"
    top_langs = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    lang_total = sum(langs.values()) or 1

    pushes = []
    for item in events:
        msg = item["commit"]["message"].split("\n")[0][:90]
        pushes.append((item["repository"]["full_name"], msg))
        if len(pushes) == 5:
            break

    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "header.svg").write_text(header_svg())
    (ASSETS / "wave.svg").write_text(wave_svg(days))
    (ASSETS / "pet.svg").write_text(pet_svg(state, label, color, today_count))
    (ASSETS / "footer.svg").write_text(footer_svg())

    lang_lines = "\n".join(
        f"- **{esc(name)}** `{bar(size / lang_total * 100)}` {size / lang_total * 100:.0f}%"
        for name, size in top_langs
    ) or "- nothing yet"
    push_lines = "\n".join(
        f"- `{esc(repo)}` — {esc(msg)}" for repo, msg in pushes
    ) or "- no public commits found. the unit is quiet."

    live = f"""<!-- LIVE-START -->
> **STATUS:** `{state}` — {label} · **last sync:** {now}

| signal | reading |
| --- | --- |
| commits today | **{today_count}** |
| current streak | **{streak(days)} day{"s" if streak(days) != 1 else ""}** |
| commits (trailing year) | **{commits}** |
| contributions (trailing year) | **{total}** |
| unit age | **{age_days} days** since 2026-10-23 |

### Memory banks

{lang_lines}

### Recent transmissions

{push_lines}
<!-- LIVE-END -->"""

    readme = (ROOT / "README.md").read_text()
    start = readme.index("<!-- LIVE-START -->")
    end = readme.index("<!-- LIVE-END -->") + len("<!-- LIVE-END -->")
    (ROOT / "README.md").write_text(readme[:start] + live + readme[end:])
    print(f"state={state} today={today_count} streak={streak(days)} total={total}")


if __name__ == "__main__":
    main()
