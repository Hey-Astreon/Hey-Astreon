import urllib.request
import json
import datetime
import re
import os

USERNAME = "Hey-Astreon"
API_URL = f"https://api.github.com/users/{USERNAME}/events/public"
USER_URL = f"https://api.github.com/users/{USERNAME}"
REPOS_URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner"
GRAPHQL_URL = "https://api.github.com/graphql"


def sovereign_translate(message):
    """Translates common dev messages into elite architect terminology."""
    msg = (message or "").lower()
    translations = {
        r"fix.*bug": "Patching critical logic vulnerability",
        r"update.*readme": "Refining intelligence documentation",
        r"initial.*commit": "Initializing system core architecture",
        r"clean.*up": "Optimizing system entropy",
        r"refactor": "Restructuring neural logic layers",
        r"style": "Enhancing visual interface protocols",
        r"merge": "Integrating distributed intelligence branches",
        r"add": "Deploying new cognitive modules",
        r"fix": "Correcting system anomalies",
        r"feat": "Integrating advanced sovereign capability",
    }
    for pattern, elite_version in translations.items():
        if re.search(pattern, msg):
            return elite_version
    return message[0].upper() + message[1:] if message else "System maintenance and protocol updates."


def gh_get(url, headers):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def gh_graphql(query, token):
    body = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=body,
        headers={
            "User-Agent": "Sovereign-Agent/3.0",
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def xml_escape(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def render_stats_svg(stats, timestamp_short):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="415" height="185" viewBox="0 0 415 185" fill="none">
  <defs>
    <linearGradient id="neonGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00F2FF" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0.75"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="413.5" height="183.5" rx="10" fill="#0D1117" stroke="url(#neonGrad)" stroke-width="1.2"/>
  <text x="20" y="28" fill="#00F2FF" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="700" letter-spacing="0.6">SOVEREIGN TELEMETRY // {USERNAME.upper()}</text>
  <text x="395" y="28" text-anchor="end" fill="#6E7681" font-family="Consolas, monospace" font-size="10">{xml_escape(timestamp_short)}</text>
  <line x1="20" y1="38" x2="395" y2="38" stroke="#21262D" stroke-width="1"/>

  <g font-family="Segoe UI, Ubuntu, sans-serif">
    <rect x="20" y="50" width="118" height="52" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="32" y="70" fill="#8B949E" font-size="10.5">TOTAL COMMITS</text>
    <text x="32" y="92" fill="#00F2FF" font-size="18" font-weight="700">{stats["commits"]}</text>

    <rect x="148" y="50" width="118" height="52" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="160" y="70" fill="#8B949E" font-size="10.5">PUBLIC REPOS</text>
    <text x="160" y="92" fill="#E6EDF3" font-size="18" font-weight="700">{stats["repos"]}</text>

    <rect x="276" y="50" width="119" height="52" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="288" y="70" fill="#8B949E" font-size="10.5">STARS EARNED</text>
    <text x="288" y="92" fill="#F59E0B" font-size="18" font-weight="700">{stats["stars"]}</text>

    <rect x="20" y="112" width="118" height="52" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="32" y="132" fill="#8B949E" font-size="10.5">PULL REQUESTS</text>
    <text x="32" y="154" fill="#8B5CF6" font-size="18" font-weight="700">{stats["prs"]}</text>

    <rect x="148" y="112" width="118" height="52" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="160" y="132" fill="#8B949E" font-size="10.5">ISSUES LOGGED</text>
    <text x="160" y="154" fill="#4ADE80" font-size="18" font-weight="700">{stats["issues"]}</text>

    <rect x="276" y="112" width="119" height="52" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="288" y="132" fill="#8B949E" font-size="10.5">FOLLOWERS</text>
    <text x="288" y="154" fill="#E6EDF3" font-size="18" font-weight="700">{stats["followers"]}</text>
  </g>
</svg>
'''


def render_langs_svg(langs):
    palette = ["#00F2FF", "#8B5CF6", "#4ADE80", "#F59E0B", "#F43F5E"]
    total = sum(v for _, v in langs) or 1
    bar_x = 20
    bar_w = 375
    rects = []
    cx = bar_x
    for idx, (name, val) in enumerate(langs[:5]):
        w = max(4, round(bar_w * (val / total)))
        if idx == len(langs[:5]) - 1:
            w = max(4, (bar_x + bar_w) - cx)
        rects.append(f'<rect x="{cx}" y="52" width="{w}" height="10" rx="2" fill="{palette[idx % len(palette)]}"/>')
        cx += w

    legend_items = []
    for idx, (name, val) in enumerate(langs[:5]):
        pct = (val / total) * 100
        col = idx % 2
        row = idx // 2
        lx = 20 + col * 192
        ly = 84 + row * 22
        color = palette[idx % len(palette)]
        legend_items.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 15}" y="{ly}" fill="#E6EDF3" font-size="11">{xml_escape(name)} '
            f'<tspan fill="#8B949E">({pct:.1f}%)</tspan></text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="415" height="185" viewBox="0 0 415 185" fill="none">
  <defs>
    <linearGradient id="langGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#00F2FF" stop-opacity="0.75"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="413.5" height="183.5" rx="10" fill="#0D1117" stroke="url(#langGrad)" stroke-width="1.2"/>
  <text x="20" y="28" fill="#8B5CF6" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="700" letter-spacing="0.6">CORE LANGUAGES &amp; MILESTONES</text>
  <line x1="20" y1="38" x2="395" y2="38" stroke="#21262D" stroke-width="1"/>
  {"".join(rects)}
  <g font-family="Segoe UI, Ubuntu, sans-serif">
    {"".join(legend_items)}
  </g>
  <line x1="20" y1="142" x2="395" y2="142" stroke="#21262D" stroke-width="1"/>
  <g font-family="Consolas, monospace" font-size="9.5" font-weight="700">
    <rect x="20" y="151" width="115" height="22" rx="5" fill="#161B22" stroke="#00F2FF" stroke-opacity="0.5"/>
    <text x="77" y="165" text-anchor="middle" fill="#00F2FF">ARCHITECT_V3</text>
    <rect x="145" y="151" width="120" height="22" rx="5" fill="#161B22" stroke="#8B5CF6" stroke-opacity="0.5"/>
    <text x="205" y="165" text-anchor="middle" fill="#8B5CF6">AI_ORCHESTRATOR</text>
    <rect x="275" y="151" width="120" height="22" rx="5" fill="#161B22" stroke="#4ADE80" stroke-opacity="0.5"/>
    <text x="335" y="165" text-anchor="middle" fill="#4ADE80">SYSTEMS_ACTIVE</text>
  </g>
</svg>
'''


def main():
    print(f"Initiating Intelligence Extraction for {USERNAME}...")
    token = os.getenv("GITHUB_TOKEN")
    headers = {"User-Agent": "Sovereign-Agent/3.0"}
    if token:
        headers["Authorization"] = f"token {token}"

    # 1. Fetch public events for audit feed
    push_events = []
    seen_repos = set()
    try:
        events = gh_get(API_URL, headers)
        for event in events:
            if event.get("type") == "PushEvent":
                repo_name = event["repo"]["name"].split("/")[-1]
                if repo_name != USERNAME and repo_name not in seen_repos:
                    commits = event["payload"].get("commits", [])
                    if commits:
                        msg = commits[0].get("message", "")
                        push_events.append({
                            "repo": repo_name,
                            "url": f"https://github.com/{event['repo']['name']}",
                            "summary": sovereign_translate(msg),
                        })
                        seen_repos.add(repo_name)
            if len(push_events) == 3:
                break
    except Exception as e:
        print(f"Events fetch warning: {e}")

    # 2. Fetch user & repo metrics for SVG cards
    stats = {"commits": "890+", "repos": 15, "stars": 5, "prs": 2, "issues": 2, "followers": 5}
    lang_totals = {}
    try:
        user_data = gh_get(USER_URL, headers)
        stats["repos"] = user_data.get("public_repos", stats["repos"])
        stats["followers"] = user_data.get("followers", stats["followers"])

        repos = gh_get(REPOS_URL, headers)
        stats["stars"] = sum(r.get("stargazers_count", 0) for r in repos)
        for r in repos:
            lang = r.get("language")
            if lang:
                lang_totals[lang] = lang_totals.get(lang, 0) + max(1, r.get("size", 1))
    except Exception as e:
        print(f"REST metrics warning: {e}")

    if token:
        try:
            gql = f'''
            query {{
              user(login: "{USERNAME}") {{
                contributionsCollection {{
                  totalCommitContributions
                  restrictedContributionsCount
                }}
                pullRequests {{ totalCount }}
                issues {{ totalCount }}
              }}
            }}
            '''
            res = gh_graphql(gql, token)
            u = res.get("data", {}).get("user", {})
            cc = u.get("contributionsCollection", {})
            total_commits = cc.get("totalCommitContributions", 0) + cc.get("restrictedContributionsCount", 0)
            if total_commits:
                stats["commits"] = total_commits
            if "pullRequests" in u:
                stats["prs"] = u["pullRequests"]["totalCount"]
            if "issues" in u:
                stats["issues"] = u["issues"]["totalCount"]
        except Exception as e:
            print(f"GraphQL metrics warning: {e}")

    sorted_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True) or [
        ("TypeScript", 45), ("Python", 25), ("C#", 15), ("JavaScript", 10), ("HTML", 5)
    ]

    now = datetime.datetime.now(datetime.timezone.utc)
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S UTC")
    timestamp_short = now.strftime("%Y-%m-%d UTC")

    os.makedirs("assets", exist_ok=True)
    with open("assets/sovereign-stats.svg", "w", encoding="utf-8") as f:
        f.write(render_stats_svg(stats, timestamp_short))
    with open("assets/sovereign-langs.svg", "w", encoding="utf-8") as f:
        f.write(render_langs_svg(sorted_langs))
    print("Generated assets/sovereign-stats.svg and assets/sovereign-langs.svg")

    # 3. Update README audit log
    readme_path = "README.md"
    if not os.path.exists(readme_path):
        print("README.md not found!")
        return

    log_content = f"**`>_ SYSTEM_LAST_AUDITED: {timestamp}`**\n\n"
    log_content += "### 📡 Intelligence Feed — Recent Extractions:\n\n"
    if not push_events:
        log_content += "*- System idle. Monitoring background network traffic...*\n"
    else:
        for ev in push_events:
            log_content += f"- ⚡ `[OP_EXTRACT]` **[{ev['repo']}]({ev['url']})**: *{ev['summary']}*\n"

    with open(readme_path, "r", encoding="utf-8") as f:
        readme = f.read()

    pattern = r"(<!-- START_AUDIT_LOG -->\n).*?(\n<!-- END_AUDIT_LOG -->)"
    new_readme = re.sub(pattern, rf"\1{log_content}\2", readme, count=1, flags=re.DOTALL)

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(new_readme)

    print("Autonomous Agent v3.0: Telemetry SVGs & audit log updated.")


if __name__ == "__main__":
    main()
