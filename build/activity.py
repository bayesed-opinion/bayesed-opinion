"""The activity panel: contribution calendar, totals and languages.

Reads the GitHub API with GITHUB_TOKEN, so .github/workflows/profile.yml can
redraw it every day. Usage: python activity.py [saved-response.json]
"""

import json
import os
import sys
import urllib.request
from collections import Counter
from datetime import date

from svgkit import THEMES, save, svg, text, width

W, H = 1200, 520
NOT_CODE = {"Jupyter Notebook", "HTML", "CSS"}  # notebooks are mostly saved output
QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
  nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""


def fetch():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as handle:
            return json.load(handle)["data"]["user"]
    login = os.environ["GITHUB_REPOSITORY_OWNER"]
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-activity"})
    with urllib.request.urlopen(request, timeout=30) as response:
        reply = json.load(response)
    if reply.get("errors"):
        raise SystemExit(f"GitHub API error: {reply['errors']}")
    return reply["data"]["user"]


def longest_streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


def level(count):
    return sum(count >= step for step in (1, 3, 6, 10))


def main():
    user = fetch()
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = calendar["weeks"]
    days = [d for week in weeks for d in week["contributionDays"]]
    streak = longest_streak(days)
    tiles = [
        (f"{calendar['totalContributions']:,}", "contributions in the last year"),
        (str(sum(d["contributionCount"] > 0 for d in days)), "active days"),
        (f"{streak} day{'' if streak == 1 else 's'}", "longest streak"),
        (str(user["repositories"]["totalCount"]), "public repositories"),
    ]
    sizes = Counter()
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            if edge["node"]["name"] not in NOT_CODE:
                sizes[edge["node"]["name"]] += edge["size"]
    total = sum(sizes.values()) or 1
    top = sizes.most_common(3)
    shares = [(name, size / total) for name, size in top] + [("Other", 1 - sum(s for _, s in top) / total)]

    css = """
.d{transform-box:fill-box;transform-origin:center;animation:in .5s ease both,glow 9s ease-in-out infinite}
.w{transform-origin:48px 0;animation:wide 1.2s cubic-bezier(.2,.8,.2,1) .4s both}
@keyframes in{from{opacity:0;transform:scale(.2)}}
@keyframes glow{0%,12%,100%{filter:none}5%{filter:brightness(1.35)}}
@keyframes wide{from{transform:scaleX(0)}}
"""
    for theme, c in THEMES.items():
        body = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{c["bg"]}" stroke="{c["edge"]}"/>']
        for i, (value, label) in enumerate(tiles):
            x = (48, 400, 640, 890)[i]
            body += [text(x, 82, value, 44, c["ink"], "serif"), text(x, 112, label, 18, c["mute"])]

        step, size, left, top_y = 20.8, 17, 48, 176
        month, last_label = None, -99
        for i, week in enumerate(weeks):
            x = left + i * step
            first = date.fromisoformat(week["contributionDays"][0]["date"])
            stub = i == 0 and date.fromisoformat(weeks[2]["contributionDays"][0]["date"]).month != first.month
            if first.month != month and x - last_label > 44 and i < len(weeks) - 1 and not stub:
                body.append(text(x, top_y - 12, first.strftime("%b"), 15, c["mute"]))
                last_label = x
            month = first.month
            for day in week["contributionDays"]:
                shade = level(day["contributionCount"])
                y = top_y + day["weekday"] * step
                delay = i * 0.022 + day["weekday"] * 0.03
                move = f'class="d" style="animation-delay:{delay:.2f}s,{2.5 + delay * 2:.2f}s"' if shade else ""
                body.append(f'<rect {move} x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="3.5" fill="{c["cells"][shade]}"/>')

        body.append(text(48, 378, "Code by language, public repositories (notebooks and markup left out)", 17, c["mute"]))
        colours = [c["red"], c["teal"], c["gold"], c["mute"]]
        x, segments = 48.0, []
        for (name, share), colour in zip(shares, colours):
            w = share * (W - 96)
            segments.append(f'<rect x="{x:.1f}" y="396" width="{max(w - 2, 1):.1f}" height="20" rx="3" fill="{colour}"/>')
            x += w
        body.append(f'<g class="w">{"".join(segments)}</g>')
        x = 48
        for (name, share), colour in zip(shares, colours):
            label = f"{name} {share:.0%}"
            body.append(f'<circle cx="{x + 7}" cy="450" r="7" fill="{colour}"/>{text(x + 24, 456, label, 18, c["ink"])}')
            x += width(label, 18) + 62
        body.append(text(W - 48, 490, "Redrawn daily from the GitHub API", 14, c["mute"], anchor="end"))
        desc = "; ".join(f"{v} {l}" for v, l in tiles)
        save("activity", theme, svg(W, H, "".join(body), "GitHub activity", desc, css))
    print("activity:", tiles, [(n, round(s, 2)) for n, s in shares])


if __name__ == "__main__":
    main()
