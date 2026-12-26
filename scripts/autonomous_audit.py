import urllib.request
import json
import datetime
import math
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


def render_pixel_studio_svg(recent_commits, langs, ist_now):
    """Generates Astreon Sovereign Pixel Studio animated SVG."""
    hr = ist_now.hour
    mn = ist_now.minute

    if 6 <= hr < 17:
        sky_top, sky_bot, sky_mode = "#1E3A8A", "#38BDF8", "DAY"
        celestial = (
            '<rect x="74" y="96" width="16" height="16" fill="#FACC15"/>'
            '<rect x="70" y="100" width="24" height="8" fill="#FACC15" opacity="0.55"/>'
            '<rect x="122" y="106" width="26" height="8" fill="#E0F2FE" opacity="0.85"/>'
            '<rect x="128" y="101" width="14" height="5" fill="#E0F2FE" opacity="0.85"/>'
        )
    elif 17 <= hr < 19 or (hr == 19 and mn < 30):
        sky_top, sky_bot, sky_mode = "#311042", "#F97316", "EVENING"
        celestial = (
            '<rect x="76" y="128" width="18" height="14" fill="#FB923C"/>'
            '<rect x="120" y="96" width="3" height="3" fill="#F8FAFC" class="twinkle1"/>'
            '<rect x="150" y="110" width="3" height="3" fill="#00F2FF" class="twinkle2"/>'
        )
    else:
        sky_top, sky_bot, sky_mode = "#050816", "#0F172A", "NIGHT"
        celestial = (
            '<rect x="132" y="94" width="14" height="14" fill="#FDE68A"/>'
            '<rect x="137" y="94" width="9" height="9" fill="#070B1E"/>'
            '<rect x="72" y="96" width="3" height="3" fill="#FFFFFF" class="twinkle1"/>'
            '<rect x="104" y="112" width="2" height="2" fill="#00F2FF" class="twinkle2"/>'
            '<rect x="82" y="138" width="3" height="3" fill="#8B5CF6" class="twinkle3"/>'
            '<rect x="148" y="130" width="2" height="2" fill="#FFFFFF" class="twinkle1"/>'
            '<rect x="116" y="92" width="2" height="2" fill="#FFFFFF" class="twinkle2"/>'
        )

    # Analog clock hands (center 655, 78)
    min_angle = math.radians(mn * 6 - 90)
    hr_angle = math.radians(((hr % 12) + mn / 60.0) * 30 - 90)
    hx = round(655 + 10 * math.cos(hr_angle), 1)
    hy = round(78 + 10 * math.sin(hr_angle), 1)
    mx = round(655 + 15 * math.cos(min_angle), 1)
    my = round(78 + 15 * math.sin(min_angle), 1)
    ist_label = ist_now.strftime("%H:%M IST")

    # Language-colored books on right shelf
    lang_colors = {
        "TypeScript": "#3178C6",
        "Python": "#3572A5",
        "C#": "#8B5CF6",
        "JavaScript": "#FACC15",
        "HTML": "#F97316",
        "CSS": "#38BDF8",
    }
    book_palette = [lang_colors.get(name, "#00F2FF") for name, _ in langs[:5]]
    while len(book_palette) < 5:
        book_palette.append("#4ADE80")

    # Commit lines for monitor screen
    commit_rows = []
    fallback_commits = [
        ("6fd5961", "Hey-Astreon", "Sovereign OS v3.0 SVG"),
        ("c864cd2", "Hey-Astreon", "Daily pulse automation"),
        ("4478bda", "COCO-AI", "Token broker & web fix"),
        ("a19c302", "Career_Engine", "Stride ATS & StudyPilot"),
    ]
    feed = recent_commits[:4] if recent_commits else fallback_commits
    for idx, (sha, repo, msg) in enumerate(feed):
        y = 148 + idx * 14
        line = f"{sha[:7]} {repo[:12]}: {msg[:18]}"
        commit_rows.append(
            f'<text x="316" y="{y}" fill="#4ADE80" font-size="8.3">{xml_escape(line)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="380" viewBox="0 0 840 380" fill="none">
  <defs>
    <linearGradient id="roomBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky_top}"/>
      <stop offset="100%" stop-color="{sky_bot}"/>
    </linearGradient>
    <linearGradient id="rgbStrip" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F2FF"/>
      <stop offset="50%" stop-color="#8B5CF6"/>
      <stop offset="100%" stop-color="#00F2FF"/>
    </linearGradient>
    <radialGradient id="lampGlow" cx="50%" cy="20%" r="70%">
      <stop offset="0%" stop-color="#00F2FF" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#00F2FF" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="arcGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#00F2FF" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#00F2FF" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes floatZ {{ 0% {{ transform: translateY(0px); opacity: 0.2; }} 50% {{ opacity: 1; }} 100% {{ transform: translateY(-10px); opacity: 0; }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    @keyframes rgbPulse {{ 0%, 100% {{ opacity: 0.65; }} 50% {{ opacity: 1; }} }}
    @keyframes steamUp {{ 0% {{ transform: translateY(0px); opacity: 0.7; }} 100% {{ transform: translateY(-8px); opacity: 0; }} }}
    .cursor {{ animation: blink 1s infinite; }}
    .z1 {{ animation: floatZ 2.6s infinite; }}
    .z2 {{ animation: floatZ 2.6s 1.2s infinite; }}
    .twinkle1 {{ animation: twinkle 2.2s infinite; }}
    .twinkle2 {{ animation: twinkle 3.1s 0.7s infinite; }}
    .twinkle3 {{ animation: twinkle 2.7s 1.4s infinite; }}
    .rgb {{ animation: rgbPulse 3.2s ease-in-out infinite; }}
    .steam {{ animation: steamUp 2.2s ease-out infinite; }}
  </style>

  <!-- Outer Frame -->
  <rect x="1" y="1" width="838" height="378" rx="14" fill="url(#roomBg)" stroke="#00F2FF" stroke-opacity="0.45" stroke-width="1.5"/>

  <!-- Subtle Pixel Wallpaper Stripes -->
  <g opacity="0.18">
    <rect x="40" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="100" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="160" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="220" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="280" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="340" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="400" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="460" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="520" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="580" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="640" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="700" y="20" width="12" height="260" fill="#1E293B"/>
    <rect x="760" y="20" width="12" height="260" fill="#1E293B"/>
  </g>

  <!-- Floor -->
  <rect x="2" y="280" width="836" height="98" rx="0" fill="#2A1F1A"/>
  <rect x="2" y="280" width="836" height="4" fill="#3F2E26"/>
  <rect x="2" y="328" width="836" height="2" fill="#1F1612" opacity="0.6"/>

  <!-- Window (Day / Evening / Night) -->
  <g shape-rendering="crispEdges">
    <rect x="54" y="76" width="122" height="114" fill="#334155"/>
    <rect x="60" y="82" width="110" height="102" fill="url(#skyGrad)"/>
    {celestial}
    <!-- Window Mullions -->
    <rect x="113" y="82" width="4" height="102" fill="#1E293B"/>
    <rect x="60" y="131" width="110" height="4" fill="#1E293B"/>
    <!-- Sill -->
    <rect x="46" y="190" width="138" height="8" fill="#64748B"/>
    <rect x="46" y="198" width="138" height="4" fill="#334155"/>
    <text x="115" y="213" text-anchor="middle" fill="#64748B" font-family="Consolas, monospace" font-size="9">{sky_mode} // {ist_label}</text>
  </g>

  <!-- Neon ASTREON Nameplate -->
  <g>
    <rect x="315" y="34" width="210" height="42" rx="6" fill="#0B0F19" stroke="#00F2FF" stroke-width="2"/>
    <rect x="319" y="38" width="202" height="34" rx="4" fill="#111827" stroke="#8B5CF6" stroke-opacity="0.7" stroke-width="1"/>
    <text x="420" y="61" text-anchor="middle" fill="#00F2FF" font-family="Consolas, monospace" font-size="22" font-weight="700" letter-spacing="6">ASTREON</text>
  </g>

  <!-- Live IST Analog Wall Clock -->
  <g>
    <circle cx="655" cy="78" r="24" fill="#1E293B" stroke="#8B5CF6" stroke-width="2.5"/>
    <circle cx="655" cy="78" r="19" fill="#0D1117"/>
    <rect x="654" y="61" width="2" height="3" fill="#00F2FF"/>
    <rect x="654" y="92" width="2" height="3" fill="#00F2FF"/>
    <rect x="638" y="77" width="3" height="2" fill="#00F2FF"/>
    <rect x="669" y="77" width="3" height="2" fill="#00F2FF"/>
    <line x1="655" y1="78" x2="{hx}" y2="{hy}" stroke="#E6EDF3" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="655" y1="78" x2="{mx}" y2="{my}" stroke="#00F2FF" stroke-width="1.8" stroke-linecap="round"/>
    <circle cx="655" cy="78" r="2.2" fill="#8B5CF6"/>
  </g>

  <!-- Right Top Shelf: Language-Colored Books -->
  <g shape-rendering="crispEdges">
    <rect x="606" y="160" width="154" height="7" fill="#6B4C35"/>
    <rect x="616" y="130" width="14" height="30" fill="{book_palette[0]}"/>
    <rect x="632" y="134" width="12" height="26" fill="{book_palette[1]}"/>
    <rect x="646" y="127" width="15" height="33" fill="{book_palette[2]}"/>
    <rect x="663" y="136" width="12" height="24" fill="{book_palette[3]}"/>
    <rect x="677" y="131" width="14" height="29" fill="{book_palette[4]}"/>
    <!-- Mini Plant on Book Shelf -->
    <rect x="720" y="144" width="16" height="16" fill="#9A3412"/>
    <rect x="724" y="134" width="8" height="10" fill="#22C55E"/>
    <rect x="718" y="137" width="6" height="6" fill="#4ADE80"/>
  </g>

  <!-- Right Lower Shelf: Arc-Reactor + Trophies (Stride & Coco AI) -->
  <g shape-rendering="crispEdges">
    <rect x="606" y="216" width="154" height="7" fill="#6B4C35"/>
    <!-- Arc Reactor Core -->
    <circle cx="635" cy="200" r="15" fill="url(#arcGlow)"/>
    <circle cx="635" cy="200" r="10" fill="#0F172A" stroke="#00F2FF" stroke-width="2"/>
    <circle cx="635" cy="200" r="4" fill="#00F2FF"/>
    <!-- Trophy 1 (Stride) -->
    <rect x="674" y="196" width="14" height="12" fill="#FACC15"/>
    <rect x="678" y="208" width="6" height="5" fill="#EAB308"/>
    <rect x="675" y="213" width="12" height="3" fill="#CA8A04"/>
    <!-- Trophy 2 (Coco AI) -->
    <rect x="706" y="196" width="14" height="12" fill="#8B5CF6"/>
    <rect x="710" y="208" width="6" height="5" fill="#7C3AED"/>
    <rect x="707" y="213" width="12" height="3" fill="#6D28D9"/>
  </g>

  <!-- Desk Lamp + Cyan Glow -->
  <polygon points="244,148 286,148 310,234 218,234" fill="url(#lampGlow)"/>
  <g shape-rendering="crispEdges">
    <rect x="242" y="226" width="24" height="6" fill="#334155"/>
    <rect x="251" y="162" width="5" height="64" fill="#475569"/>
    <rect x="251" y="156" width="20" height="6" fill="#475569"/>
    <polygon points="256,146 280,146 286,160 250,160" fill="#1E293B" stroke="#00F2FF" stroke-width="1"/>
  </g>

  <!-- Main Monitor and Live Git Log -->
  <g>
    <rect x="302" y="102" width="236" height="114" rx="6" fill="#0B0F19" stroke="#334155" stroke-width="3"/>
    <rect x="308" y="108" width="224" height="102" rx="3" fill="#060913"/>
    <!-- Monitor Stand -->
    <rect x="412" y="216" width="16" height="16" fill="#334155"/>
    <rect x="394" y="228" width="52" height="5" fill="#475569"/>
    <!-- Terminal Screen -->
    <text x="316" y="123" fill="#00F2FF" font-family="Consolas, monospace" font-size="9.5" font-weight="700">ASTREON_OS v3.0 // LIVE</text>
    <text x="316" y="135" fill="#8B5CF6" font-family="Consolas, monospace" font-size="9.5">$ git log --oneline -n 4</text>
    <g font-family="Consolas, monospace">
      {"".join(commit_rows)}
    </g>
    <rect x="316" y="200" width="7" height="3" fill="#00F2FF" class="cursor"/>
  </g>

  <!-- Coffee Mug + Animated Steam -->
  <g shape-rendering="crispEdges">
    <rect x="548" y="214" width="14" height="18" fill="#E2E8F0"/>
    <rect x="562" y="218" width="4" height="10" fill="#CBD5E1"/>
    <rect x="550" y="216" width="10" height="3" fill="#78350F"/>
    <rect x="551" y="205" width="2" height="6" fill="#94A3B8" class="steam"/>
    <rect x="557" y="203" width="2" height="7" fill="#00F2FF" class="steam"/>
  </g>

  <!-- Desk + RGB Underglow Strip -->
  <g shape-rendering="crispEdges">
    <rect x="224" y="232" width="366" height="14" fill="#5C4033"/>
    <rect x="224" y="246" width="366" height="3" fill="url(#rgbStrip)" class="rgb"/>
    <rect x="236" y="249" width="14" height="76" fill="#432E24"/>
    <rect x="564" y="249" width="14" height="76" fill="#432E24"/>
    <!-- Chair Back -->
    <rect x="404" y="212" width="42" height="44" rx="4" fill="#1E293B" stroke="#00F2FF" stroke-opacity="0.35"/>
    <rect x="421" y="256" width="8" height="46" fill="#334155"/>
    <rect x="402" y="302" width="46" height="5" fill="#475569"/>
  </g>

  <!-- PlayStation Console & Controller Easter Egg (Left Floor/Stand) -->
  <g shape-rendering="crispEdges">
    <!-- Stand -->
    <rect x="192" y="286" width="96" height="34" fill="#1E293B" stroke="#334155"/>
    <!-- PS Console -->
    <rect x="206" y="270" width="44" height="16" fill="#F8FAFC"/>
    <rect x="214" y="272" width="28" height="12" fill="#0F172A"/>
    <rect x="212" y="273" width="2" height="10" fill="#00F2FF"/>
    <!-- Controller -->
    <rect x="258" y="278" width="22" height="8" fill="#E2E8F0"/>
    <rect x="256" y="282" width="6" height="6" fill="#CBD5E1"/>
    <rect x="276" y="282" width="6" height="6" fill="#CBD5E1"/>
    <rect x="267" y="280" width="4" height="3" fill="#00F2FF"/>
  </g>

  <!-- Potted Plant (Far Left) -->
  <g shape-rendering="crispEdges">
    <rect x="48" y="256" width="26" height="34" fill="#9A3412"/>
    <rect x="44" y="252" width="34" height="6" fill="#C2410C"/>
    <rect x="58" y="224" width="6" height="28" fill="#16A34A"/>
    <rect x="44" y="230" width="14" height="7" fill="#22C55E"/>
    <rect x="64" y="235" width="14" height="7" fill="#4ADE80"/>
    <rect x="48" y="218" width="12" height="7" fill="#4ADE80"/>
  </g>

  <!-- Animated Sleeping Pixel Cat (Right Floor) -->
  <g shape-rendering="crispEdges">
    <rect x="646" y="302" width="84" height="12" rx="4" fill="#1E1B4B" stroke="#8B5CF6" stroke-opacity="0.5"/>
    <!-- Cat Body -->
    <rect x="668" y="284" width="34" height="18" fill="#F59E0B"/>
    <!-- Cat Head + Ears -->
    <rect x="698" y="278" width="18" height="18" fill="#FBBF24"/>
    <rect x="700" y="273" width="5" height="5" fill="#F59E0B"/>
    <rect x="710" y="273" width="5" height="5" fill="#F59E0B"/>
    <!-- Closed Eyes -->
    <rect x="703" y="286" width="4" height="2" fill="#451A03"/>
    <rect x="710" y="286" width="4" height="2" fill="#451A03"/>
    <!-- Tail -->
    <rect x="654" y="294" width="14" height="6" fill="#D97706"/>
    <!-- Floating Z z z -->
    <text x="720" y="270" fill="#00F2FF" font-family="Consolas, monospace" font-size="11" font-weight="700" class="z1">Z</text>
    <text x="730" y="260" fill="#8B5CF6" font-family="Consolas, monospace" font-size="9" font-weight="700" class="z2">z</text>
  </g>
</svg>
'''


def main():
    print(f"Initiating Intelligence Extraction for {USERNAME}...")
    token = os.getenv("GITHUB_TOKEN")
    headers = {"User-Agent": "Sovereign-Agent/3.0"}
    if token:
        headers["Authorization"] = f"token {token}"

    # 1. Fetch public events for audit feed & Pixel Studio monitor
    push_events = []
    recent_commits = []
    seen_repos = set()
    try:
        events = gh_get(API_URL, headers)
        for event in events:
            if event.get("type") == "PushEvent":
                repo_name = event["repo"]["name"].split("/")[-1]
                commits = event["payload"].get("commits", [])
                if commits:
                    sha = commits[0].get("sha", "0000000")
                    msg = commits[0].get("message", "").splitlines()[0]
                    if len(recent_commits) < 4:
                        recent_commits.append((sha, repo_name, msg))
                    if repo_name != USERNAME and repo_name not in seen_repos and len(push_events) < 3:
                        push_events.append({
                            "repo": repo_name,
                            "url": f"https://github.com/{event['repo']['name']}",
                            "summary": sovereign_translate(msg),
                        })
                        seen_repos.add(repo_name)
            if len(push_events) >= 3 and len(recent_commits) >= 4:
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

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    ist_now = now_utc + datetime.timedelta(hours=5, minutes=30)
    timestamp = now_utc.strftime("%Y-%m-%d %H:%M:%S UTC")
    timestamp_short = now_utc.strftime("%Y-%m-%d UTC")

    os.makedirs("assets", exist_ok=True)
    with open("assets/sovereign-stats.svg", "w", encoding="utf-8") as f:
        f.write(render_stats_svg(stats, timestamp_short))
    with open("assets/sovereign-langs.svg", "w", encoding="utf-8") as f:
        f.write(render_langs_svg(sorted_langs))
    with open("assets/pixel-studio.svg", "w", encoding="utf-8") as f:
        f.write(render_pixel_studio_svg(recent_commits, sorted_langs, ist_now))
    print("Generated assets/sovereign-stats.svg, sovereign-langs.svg, and pixel-studio.svg")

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

    print("Autonomous Agent v3.0: Pixel Studio, Telemetry SVGs & audit log updated.")


if __name__ == "__main__":
    main()
