import urllib.request
import json
import datetime
import math
import re
import os
import xml.etree.ElementTree as ET

USERNAME = "Hey-Astreon"
API_URL = f"https://api.github.com/users/{USERNAME}/events/public"
USER_URL = f"https://api.github.com/users/{USERNAME}"
REPOS_URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner"
GRAPHQL_URL = "https://api.github.com/graphql"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast?latitude=25.5941&longitude=85.1376&current_weather=true"
STRIDE_URL = "https://astrework.app"
COCO_RELEASE_URL = f"https://api.github.com/repos/{USERNAME}/COCO-AI/releases/latest"
BROKER_HEALTH_URL = "https://csntdpytzqcwceikdfyz.supabase.co/functions/v1/health"
NPM_PKG_URL = "https://registry.npmjs.org/hey-astreon"


def strip_conv_prefix(message):
    msg = (message or "").strip().splitlines()[0] if (message or "").strip() else ""
    return re.sub(r"^[a-z]+(\([^)]+\))?!?:\s*", "", msg)


def clean_commit_msg(message):
    msg = strip_conv_prefix(message)
    return msg[0].upper() + msg[1:] if msg else "Repository update."


def xml_escape(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def gh_get(url, headers, timeout=15):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_http_status(url, timeout=8):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Astreon-Profile-v4"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, True
    except urllib.error.HTTPError as e:
        return e.code, (200 <= e.code < 400)
    except Exception:
        return 0, False


def gh_graphql(query, token):
    body = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=body,
        headers={
            "User-Agent": "Astreon-Profile-v4",
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_patna_weather():
    try:
        data = gh_get(WEATHER_URL, {"User-Agent": "Astreon-Profile-v4"}, timeout=6)
        cw = data.get("current_weather", {})
        temp = cw.get("temperature")
        code = int(cw.get("weathercode", 0))
        if code >= 51:
            cond = "RAIN"
        elif code in (2, 3, 45, 48):
            cond = "CLOUDY"
        else:
            cond = "CLEAR"
        label = f"{round(temp)}C {cond}" if temp is not None else cond
        return cond, label
    except Exception as e:
        print(f"Weather fetch warning: {e}")
        return "CLEAR", ""


def compute_streaks(weeks):
    days = []
    for w in weeks:
        for d in w.get("contributionDays", []):
            days.append((d.get("date", ""), int(d.get("contributionCount", 0))))
    if not days:
        return 0, 0
    longest = 0
    run = 0
    for _, count in days:
        if count > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0
    current = 0
    for _, count in reversed(days):
        if count > 0:
            current += 1
        elif current == 0:
            continue
        else:
            break
    return current, longest


def render_pixel_studio_svg(recent_commits, langs, ist_now, weather_cond, weather_label):
    hr = ist_now.hour
    mn = ist_now.minute

    if 6 <= hr < 17:
        sky_top, sky_bot, sky_mode = "#1E3A8A", "#38BDF8", "DAY"
        celestial = (
            '<rect x="74" y="96" width="16" height="16" fill="#FACC15"/>'
            '<rect x="70" y="100" width="24" height="8" fill="#FACC15" opacity="0.5"/>'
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
        )

    # Weather overlays
    weather_fx = ""
    if weather_cond == "RAIN":
        weather_fx = (
            '<rect x="68" y="92" width="28" height="8" fill="#64748B" opacity="0.9"/>'
            '<rect x="118" y="96" width="32" height="8" fill="#475569" opacity="0.9"/>'
            '<rect x="76" y="110" width="2" height="10" fill="#38BDF8" class="rain1"/>'
            '<rect x="92" y="122" width="2" height="10" fill="#00F2FF" class="rain2"/>'
            '<rect x="128" y="112" width="2" height="10" fill="#38BDF8" class="rain1"/>'
            '<rect x="144" y="126" width="2" height="10" fill="#00F2FF" class="rain2"/>'
        )
    elif weather_cond == "CLOUDY":
        weather_fx = (
            '<rect x="116" y="102" width="30" height="8" fill="#CBD5E1" opacity="0.72" class="cloud"/>'
            '<rect x="122" y="97" width="16" height="5" fill="#E2E8F0" opacity="0.72" class="cloud"/>'
        )

    min_angle = math.radians(mn * 6 - 90)
    hr_angle = math.radians(((hr % 12) + mn / 60.0) * 30 - 90)
    hx = round(655 + 10 * math.cos(hr_angle), 1)
    hy = round(78 + 10 * math.sin(hr_angle), 1)
    mx = round(655 + 15 * math.cos(min_angle), 1)
    my = round(78 + 15 * math.sin(min_angle), 1)
    ist_label = ist_now.strftime("%H:%M IST")
    sub_window = f"{sky_mode} // {ist_label}" + (f" // {weather_label}" if weather_label else "")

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

    fallback_commits = [
        ("abadd70", "COCO-AI", "Vision thought fix"),
        ("a1da8c4", "Hey-Astreon", "Clean profile copy"),
        ("606a6fc", "Career_Engine", "Add amplify.yml"),
        ("d8a5b3a", "Hey-Astreon", "Pixel Studio hero"),
    ]
    feed = recent_commits[:4] if recent_commits else fallback_commits
    commit_rows = []
    for idx, (sha, repo, msg) in enumerate(feed):
        y = 148 + idx * 14
        short_repo = "ZK-Vault" if repo == "Zero-Knowledge-Password-Manager" else repo[:13]
        clean_msg = strip_conv_prefix(msg)
        max_msg = max(14, 34 - len(short_repo))
        line = f"{sha[:7]} {short_repo}: {clean_msg[:max_msg]}"
        commit_rows.append(
            f'<text x="316" y="{y}" fill="#4ADE80" font-size="8.0">{xml_escape(line)}</text>'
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
    <clipPath id="studioClip">
      <rect x="1.5" y="1.5" width="837" height="377" rx="13.5"/>
    </clipPath>
  </defs>

  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes floatZ {{ 0% {{ transform: translateY(0px); opacity: 0.2; }} 50% {{ opacity: 1; }} 100% {{ transform: translateY(-10px); opacity: 0; }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 0.3; }} 50% {{ opacity: 1; }} }}
    @keyframes rgbPulse {{ 0%, 100% {{ opacity: 0.6; }} 50% {{ opacity: 1; }} }}
    @keyframes steamUp {{ 0% {{ transform: translateY(0px); opacity: 0.7; }} 100% {{ transform: translateY(-8px); opacity: 0; }} }}
    @keyframes rainFall {{ 0% {{ transform: translateY(0px); opacity: 0.9; }} 100% {{ transform: translateY(42px); opacity: 0; }} }}
    @keyframes drift {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(-10px); }} }}
    @keyframes ledPulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    .cursor {{ animation: blink 1s infinite; }}
    .z1 {{ animation: floatZ 2.6s infinite; }}
    .z2 {{ animation: floatZ 2.6s 1.2s infinite; }}
    .twinkle1 {{ animation: twinkle 2.2s infinite; }}
    .twinkle2 {{ animation: twinkle 3.1s 0.7s infinite; }}
    .twinkle3 {{ animation: twinkle 2.7s 1.4s infinite; }}
    .rgb {{ animation: rgbPulse 3.2s ease-in-out infinite; }}
    .steam {{ animation: steamUp 2.2s ease-out infinite; }}
    .rain1 {{ animation: rainFall 1.0s linear infinite; }}
    .rain2 {{ animation: rainFall 1.0s 0.5s linear infinite; }}
    .cloud {{ animation: drift 6s ease-in-out infinite; }}
    .led {{ animation: ledPulse 2s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#studioClip)">
  <rect x="1" y="1" width="838" height="378" rx="14" fill="url(#roomBg)"/>

  <g opacity="0.16">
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

  <rect x="2" y="280" width="836" height="98" fill="#2A1F1A"/>
  <rect x="2" y="280" width="836" height="4" fill="#3F2E26"/>
  <rect x="2" y="328" width="836" height="2" fill="#1F1612" opacity="0.6"/>

  <g shape-rendering="crispEdges">
    <rect x="54" y="76" width="122" height="114" fill="#334155"/>
    <rect x="60" y="82" width="110" height="102" fill="url(#skyGrad)"/>
    {celestial}
    {weather_fx}
    <rect x="113" y="82" width="4" height="102" fill="#1E293B"/>
    <rect x="60" y="131" width="110" height="4" fill="#1E293B"/>
    <rect x="46" y="190" width="138" height="8" fill="#64748B"/>
    <rect x="46" y="198" width="138" height="4" fill="#334155"/>
    <text x="115" y="213" text-anchor="middle" fill="#94A3B8" font-family="Consolas, monospace" font-size="8.2">{xml_escape(sub_window)}</text>
  </g>

  <g>
    <rect x="315" y="34" width="210" height="42" rx="6" fill="#0B0F19" stroke="#00F2FF" stroke-width="2"/>
    <rect x="319" y="38" width="202" height="34" rx="4" fill="#111827" stroke="#8B5CF6" stroke-opacity="0.7" stroke-width="1"/>
    <text x="420" y="61" text-anchor="middle" fill="#00F2FF" font-family="Consolas, monospace" font-size="22" font-weight="700" letter-spacing="6">ASTREON</text>
  </g>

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

  <g shape-rendering="crispEdges">
    <rect x="606" y="160" width="154" height="7" fill="#6B4C35"/>
    <rect x="616" y="130" width="14" height="30" fill="{book_palette[0]}"/>
    <rect x="632" y="134" width="12" height="26" fill="{book_palette[1]}"/>
    <rect x="646" y="127" width="15" height="33" fill="{book_palette[2]}"/>
    <rect x="663" y="136" width="12" height="24" fill="{book_palette[3]}"/>
    <rect x="677" y="131" width="14" height="29" fill="{book_palette[4]}"/>
    <rect x="720" y="144" width="16" height="16" fill="#9A3412"/>
    <rect x="724" y="134" width="8" height="10" fill="#22C55E"/>
    <rect x="718" y="137" width="6" height="6" fill="#4ADE80"/>
  </g>

  <g shape-rendering="crispEdges">
    <rect x="606" y="216" width="154" height="7" fill="#6B4C35"/>
    <circle cx="635" cy="200" r="15" fill="url(#arcGlow)"/>
    <circle cx="635" cy="200" r="10" fill="#0F172A" stroke="#00F2FF" stroke-width="2"/>
    <circle cx="635" cy="200" r="4" fill="#00F2FF" class="led"/>
    <rect x="674" y="196" width="14" height="12" fill="#FACC15"/>
    <rect x="678" y="208" width="6" height="5" fill="#EAB308"/>
    <rect x="675" y="213" width="12" height="3" fill="#CA8A04"/>
    <rect x="706" y="196" width="14" height="12" fill="#8B5CF6"/>
    <rect x="710" y="208" width="6" height="5" fill="#7C3AED"/>
    <rect x="707" y="213" width="12" height="3" fill="#6D28D9"/>
  </g>

  <polygon points="244,148 286,148 310,234 218,234" fill="url(#lampGlow)"/>
  <g shape-rendering="crispEdges">
    <rect x="242" y="226" width="24" height="6" fill="#334155"/>
    <rect x="251" y="162" width="5" height="64" fill="#475569"/>
    <rect x="251" y="156" width="20" height="6" fill="#475569"/>
    <polygon points="256,146 280,146 286,160 250,160" fill="#1E293B" stroke="#00F2FF" stroke-width="1"/>
  </g>

  <g>
    <rect x="302" y="102" width="236" height="114" rx="6" fill="#0B0F19" stroke="#334155" stroke-width="3"/>
    <rect x="308" y="108" width="224" height="102" rx="3" fill="#060913"/>
    <rect x="412" y="216" width="16" height="16" fill="#334155"/>
    <rect x="394" y="228" width="52" height="5" fill="#475569"/>
    <text x="316" y="123" fill="#00F2FF" font-family="Consolas, monospace" font-size="9.5" font-weight="700">astreon@github:~$</text>
    <text x="316" y="135" fill="#8B5CF6" font-family="Consolas, monospace" font-size="9.2">$ git log --oneline -n 4</text>
    <g font-family="Consolas, monospace">
      {"".join(commit_rows)}
    </g>
    <rect x="316" y="200" width="7" height="3" fill="#00F2FF" class="cursor"/>
  </g>

  <g shape-rendering="crispEdges">
    <rect x="548" y="214" width="14" height="18" fill="#E2E8F0"/>
    <rect x="562" y="218" width="4" height="10" fill="#CBD5E1"/>
    <rect x="550" y="216" width="10" height="3" fill="#78350F"/>
    <rect x="551" y="205" width="2" height="6" fill="#94A3B8" class="steam"/>
    <rect x="557" y="203" width="2" height="7" fill="#00F2FF" class="steam"/>
  </g>

  <g shape-rendering="crispEdges">
    <rect x="224" y="232" width="366" height="14" fill="#5C4033"/>
    <rect x="224" y="246" width="366" height="3" fill="url(#rgbStrip)" class="rgb"/>
    <rect x="236" y="249" width="14" height="76" fill="#432E24"/>
    <rect x="564" y="249" width="14" height="76" fill="#432E24"/>
    <rect x="404" y="212" width="42" height="44" rx="4" fill="#1E293B" stroke="#00F2FF" stroke-opacity="0.35"/>
    <rect x="421" y="256" width="8" height="46" fill="#334155"/>
    <rect x="402" y="302" width="46" height="5" fill="#475569"/>
  </g>

  <g shape-rendering="crispEdges">
    <rect x="192" y="286" width="96" height="34" fill="#1E293B" stroke="#334155"/>
    <rect x="206" y="270" width="44" height="16" fill="#F8FAFC"/>
    <rect x="214" y="272" width="28" height="12" fill="#0F172A"/>
    <rect x="212" y="273" width="2" height="10" fill="#00F2FF" class="led"/>
    <rect x="258" y="278" width="22" height="8" fill="#E2E8F0"/>
    <rect x="256" y="282" width="6" height="6" fill="#CBD5E1"/>
    <rect x="276" y="282" width="6" height="6" fill="#CBD5E1"/>
    <rect x="267" y="280" width="4" height="3" fill="#00F2FF" class="led"/>
  </g>

  <g shape-rendering="crispEdges">
    <rect x="48" y="256" width="26" height="34" fill="#9A3412"/>
    <rect x="44" y="252" width="34" height="6" fill="#C2410C"/>
    <rect x="58" y="224" width="6" height="28" fill="#16A34A"/>
    <rect x="44" y="230" width="14" height="7" fill="#22C55E"/>
    <rect x="64" y="235" width="14" height="7" fill="#4ADE80"/>
    <rect x="48" y="218" width="12" height="7" fill="#4ADE80"/>
  </g>

  <g shape-rendering="crispEdges">
    <rect x="646" y="302" width="84" height="12" rx="4" fill="#1E1B4B" stroke="#8B5CF6" stroke-opacity="0.5"/>
    <rect x="668" y="284" width="34" height="18" fill="#F59E0B"/>
    <rect x="698" y="278" width="18" height="18" fill="#FBBF24"/>
    <rect x="700" y="273" width="5" height="5" fill="#F59E0B"/>
    <rect x="710" y="273" width="5" height="5" fill="#F59E0B"/>
    <rect x="703" y="286" width="4" height="2" fill="#451A03"/>
    <rect x="710" y="286" width="4" height="2" fill="#451A03"/>
    <rect x="654" y="294" width="14" height="6" fill="#D97706"/>
    <text x="720" y="270" fill="#00F2FF" font-family="Consolas, monospace" font-size="11" font-weight="700" class="z1">Z</text>
    <text x="730" y="260" fill="#8B5CF6" font-family="Consolas, monospace" font-size="9" font-weight="700" class="z2">z</text>
  </g>
  </g>
  <rect x="1" y="1" width="838" height="378" rx="14" fill="none" stroke="#00F2FF" stroke-opacity="0.45" stroke-width="1.5"/>
</svg>
'''


def render_holo_card_svg(stats, timestamp_short):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="415" height="195" viewBox="0 0 415 195" fill="none">
  <defs>
    <linearGradient id="holoBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00F2FF"/>
      <stop offset="50%" stop-color="#8B5CF6"/>
      <stop offset="100%" stop-color="#4ADE80"/>
    </linearGradient>
    <linearGradient id="sheenGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#00F2FF" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="1" y="1" width="413" height="193" rx="12"/>
    </clipPath>
  </defs>
  <style>
    @keyframes sheenMove {{ 0% {{ transform: translateX(-460px) skewX(-18deg); }} 100% {{ transform: translateX(520px) skewX(-18deg); }} }}
    .sheen {{ animation: sheenMove 5.5s ease-in-out infinite; }}
  </style>
  <g clip-path="url(#cardClip)">
    <rect x="1" y="1" width="413" height="193" rx="12" fill="#0D1117"/>
    <rect x="-120" y="0" width="130" height="200" fill="url(#sheenGrad)" class="sheen"/>
  </g>
  <rect x="1" y="1" width="413" height="193" rx="12" stroke="url(#holoBorder)" stroke-width="1.5"/>

  <g font-family="Segoe UI, Ubuntu, sans-serif">
    <text x="20" y="29" fill="#00F2FF" font-size="14" font-weight="700">ROUSHAN KUMAR</text>
    <text x="20" y="45" fill="#8B949E" font-family="Consolas, monospace" font-size="10.5">@Hey-Astreon // BCA CSIT · India</text>
    <rect x="305" y="17" width="90" height="22" rx="11" fill="#161B22" stroke="#8B5CF6" stroke-width="1"/>
    <text x="350" y="31.5" text-anchor="middle" fill="#C4B5FD" font-family="Consolas, monospace" font-size="9.5" font-weight="700">FULL-STACK</text>
  </g>
  <line x1="20" y1="56" x2="395" y2="56" stroke="#21262D"/>

  <g font-family="Segoe UI, Ubuntu, sans-serif">
    <rect x="20" y="68" width="118" height="48" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="32" y="86" fill="#8B949E" font-size="9.5">COMMITS</text>
    <text x="32" y="106" fill="#00F2FF" font-size="17" font-weight="700">{stats["commits"]}</text>

    <rect x="148" y="68" width="118" height="48" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="160" y="86" fill="#8B949E" font-size="9.5">PUBLIC REPOS</text>
    <text x="160" y="106" fill="#E6EDF3" font-size="17" font-weight="700">{stats["repos"]}</text>

    <rect x="276" y="68" width="119" height="48" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="288" y="86" fill="#8B949E" font-size="9.5">STARS</text>
    <text x="288" y="106" fill="#F59E0B" font-size="17" font-weight="700">{stats["stars"]}</text>

    <rect x="20" y="126" width="118" height="48" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="32" y="144" fill="#8B949E" font-size="9.5">PRs / ISSUES</text>
    <text x="32" y="164" fill="#8B5CF6" font-size="17" font-weight="700">{stats["prs"]} / {stats["issues"]}</text>

    <rect x="148" y="126" width="118" height="48" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="160" y="144" fill="#8B949E" font-size="9.5">STREAK (CUR/MAX)</text>
    <text x="160" y="164" fill="#4ADE80" font-size="16" font-weight="700">{stats["cur_streak"]}d / {stats["max_streak"]}d</text>

    <rect x="276" y="126" width="119" height="48" rx="7" fill="#161B22" stroke="#21262D"/>
    <text x="288" y="144" fill="#8B949E" font-size="9.5">FOLLOWERS</text>
    <text x="288" y="164" fill="#E6EDF3" font-size="17" font-weight="700">{stats["followers"]}</text>
  </g>
  <text x="395" y="186.5" text-anchor="end" fill="#6E7681" font-family="Consolas, monospace" font-size="8.5">UPDATED {xml_escape(timestamp_short)}</text>
</svg>
'''


def render_language_orbit_svg(langs):
    palette = ["#3178C6", "#8B5CF6", "#4ADE80", "#FACC15", "#F97316"]
    total = sum(v for _, v in langs[:5]) or 1
    orbits = [30, 45, 60]
    speeds = ["8s", "13s", "18s", "23s", "28s"]
    cx, cy = 122, 117

    rings = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#21262D" stroke-dasharray="3 3"/>'
        for r in orbits
    )

    planets = []
    legend = []
    for i, (name, val) in enumerate(langs[:5]):
        pct = (val / total) * 100
        color = palette[i % len(palette)]
        r_orbit = orbits[i % len(orbits)]
        angle = i * (2 * math.pi / max(1, len(langs[:5])))
        px = round(cx + r_orbit * math.cos(angle), 1)
        py = round(cy + r_orbit * math.sin(angle), 1)
        p_rad = max(5, min(9, round(4 + pct / 18)))
        planets.append(
            f'<g style="transform-origin: {cx}px {cy}px; animation: spin {speeds[i % len(speeds)]} linear infinite;">'
            f'<circle cx="{px}" cy="{py}" r="{p_rad}" fill="{color}" stroke="#0D1117" stroke-width="1.5"/>'
            f'</g>'
        )
        ly = 68 + i * 23
        legend.append(
            f'<circle cx="238" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="250" y="{ly}" fill="#E6EDF3" font-size="11.5" font-weight="600">{xml_escape(name)}</text>'
            f'<text x="394" y="{ly}" text-anchor="end" fill="#8B949E" font-family="Consolas, monospace" font-size="10.5">{pct:.1f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="415" height="195" viewBox="0 0 415 195" fill="none">
  <defs>
    <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#00F2FF" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="orbBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8B5CF6"/>
      <stop offset="100%" stop-color="#00F2FF"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
  </style>
  <rect x="1" y="1" width="413" height="193" rx="12" fill="#0D1117" stroke="url(#orbBorder)" stroke-width="1.5"/>
  <text x="20" y="29" fill="#8B5CF6" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="700" letter-spacing="0.5">LANGUAGE UNIVERSE</text>
  <line x1="20" y1="40" x2="395" y2="40" stroke="#21262D"/>

  {rings}
  <circle cx="{cx}" cy="{cy}" r="24" fill="url(#coreGlow)"/>
  <circle cx="{cx}" cy="{cy}" r="14" fill="#161B22" stroke="#00F2FF" stroke-width="2"/>
  <text x="{cx}" y="{cy + 3}" text-anchor="middle" fill="#00F2FF" font-family="Consolas, monospace" font-size="7.5" font-weight="700">DEV</text>
  {"".join(planets)}

  <g font-family="Segoe UI, Ubuntu, sans-serif">
    {"".join(legend)}
  </g>
</svg>
'''


def render_ops_status_svg(services, timestamp_short):
    cards = []
    for i, (name, detail, status_txt, ok) in enumerate(services[:3]):
        x = 16 + i * 272
        dot = "#4ADE80" if ok else "#F59E0B"
        badge_bg = "#052E16" if ok else "#451A03"
        cards.append(
            f'<rect x="{x}" y="14" width="260" height="46" rx="8" fill="#161B22" stroke="#21262D"/>'
            f'<circle cx="{x + 20}" cy="37" r="5" fill="{dot}" class="pulse"/>'
            f'<text x="{x + 34}" y="33" fill="#E6EDF3" font-family="Segoe UI, Ubuntu, sans-serif" font-size="12" font-weight="700">{xml_escape(name)}</text>'
            f'<text x="{x + 34}" y="49" fill="#8B949E" font-family="Consolas, monospace" font-size="9.5">{xml_escape(detail)}</text>'
            f'<rect x="{x + 188}" y="26" width="60" height="22" rx="11" fill="{badge_bg}" stroke="{dot}" stroke-opacity="0.6"/>'
            f'<text x="{x + 218}" y="40.5" text-anchor="middle" fill="{dot}" font-family="Consolas, monospace" font-size="9.5" font-weight="700">{xml_escape(status_txt)}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="80" viewBox="0 0 840 80" fill="none">
  <style>
    @keyframes pulseDot {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1; }} }}
    .pulse {{ animation: pulseDot 2s ease-in-out infinite; }}
  </style>
  <rect x="1" y="1" width="838" height="78" rx="10" fill="#0D1117" stroke="#21262D" stroke-width="1.2"/>
  {"".join(cards)}
  <text x="824" y="72.5" text-anchor="end" fill="#6E7681" font-family="Consolas, monospace" font-size="8">CHECKED {xml_escape(timestamp_short)}</text>
</svg>
'''


def render_commit_equalizer_svg(weekly_counts, total_year):
    counts = weekly_counts[-52:] if weekly_counts else [2] * 52
    while len(counts) < 52:
        counts.insert(0, 0)
    max_val = max(max(counts), 1)
    bar_w = 11
    gap = 4.5
    base_y = 136
    max_h = 84

    bars = []
    for i, c in enumerate(counts):
        x = round(18 + i * (bar_w + gap), 1)
        h = max(4, round((c / max_val) * max_h)) if c > 0 else 4
        y = base_y - h
        opacity = "0.28" if c == 0 else "0.95"
        delay = round((i % 12) * 0.14, 2)
        bars.append(
            f'<rect x="{x}" y="{y}" width="{bar_w}" height="{h}" rx="2.5" fill="url(#eqGrad)" opacity="{opacity}" '
            f'style="animation: eqGlow 2.8s {delay}s ease-in-out infinite;"/>'
        )

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    m_labels = "".join(
        f'<text x="{24 + idx * 67}" y="154" fill="#6E7681" font-family="Consolas, monospace" font-size="9.5">{m}</text>'
        for idx, m in enumerate(months)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="170" viewBox="0 0 840 170" fill="none">
  <defs>
    <linearGradient id="eqGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#00F2FF"/>
      <stop offset="100%" stop-color="#8B5CF6"/>
    </linearGradient>
    <linearGradient id="eqBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F2FF" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0.5"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes eqGlow {{ 0%, 100% {{ filter: brightness(0.92); }} 50% {{ filter: brightness(1.22); }} }}
  </style>
  <rect x="1" y="1" width="838" height="168" rx="12" fill="#0D1117" stroke="url(#eqBorder)" stroke-width="1.2"/>
  <text x="20" y="29" fill="#00F2FF" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="700" letter-spacing="0.5">52-WEEK COMMIT EQUALIZER</text>
  <text x="820" y="29" text-anchor="end" fill="#8B949E" font-family="Consolas, monospace" font-size="10.5">{xml_escape(str(total_year))} contributions (past year)</text>
  <line x1="20" y1="40" x2="820" y2="40" stroke="#21262D"/>
  {"".join(bars)}
  <line x1="18" y1="{base_y + 2}" x2="822" y2="{base_y + 2}" stroke="#21262D"/>
  {m_labels}
</svg>
'''


def render_terminal_resume_svg(npm_version):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="64" viewBox="0 0 840 64" fill="none">
  <defs>
    <linearGradient id="termBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F2FF"/>
      <stop offset="50%" stop-color="#8B5CF6"/>
      <stop offset="100%" stop-color="#4ADE80"/>
    </linearGradient>
    <linearGradient id="termGlow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F2FF" stop-opacity="0.10"/>
      <stop offset="55%" stop-color="#8B5CF6" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes blinkCur {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes pulseNpm {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1; }} }}
    .cur {{ animation: blinkCur 1s infinite; }}
    .npmdot {{ animation: pulseNpm 2s ease-in-out infinite; }}
  </style>
  <rect x="1" y="1" width="838" height="62" rx="12" fill="#0D1117"/>
  <rect x="1" y="1" width="838" height="62" rx="12" fill="url(#termGlow)" stroke="url(#termBorder)" stroke-width="1.5"/>

  <circle cx="24" cy="32" r="5" fill="#EF4444" opacity="0.9"/>
  <circle cx="40" cy="32" r="5" fill="#F59E0B" opacity="0.9"/>
  <circle cx="56" cy="32" r="5" fill="#4ADE80" opacity="0.9"/>
  <line x1="76" y1="16" x2="76" y2="48" stroke="#21262D" stroke-width="1.2"/>

  <text x="94" y="25" fill="#8B949E" font-family="Segoe UI, Ubuntu, sans-serif" font-size="9.5" font-weight="700" letter-spacing="1.2">INTERACTIVE TERMINAL RESUME</text>
  <text x="94" y="46" fill="#00F2FF" font-family="Consolas, monospace" font-size="17" font-weight="700">$</text>
  <text x="112" y="46" fill="#E6EDF3" font-family="Consolas, monospace" font-size="17" font-weight="700">npx hey-astreon</text>
  <rect x="275" y="32" width="8" height="16" rx="1.5" fill="#00F2FF" class="cur"/>

  <text x="646" y="36" text-anchor="end" fill="#8B949E" font-family="Consolas, monospace" font-size="10.5">Copy below to run</text>
  <rect x="662" y="18" width="156" height="28" rx="14" fill="#161B22" stroke="#4ADE80" stroke-opacity="0.65" stroke-width="1.1"/>
  <circle cx="678" cy="32" r="4" fill="#4ADE80" class="npmdot"/>
  <text x="690" y="35.5" fill="#E6EDF3" font-family="Consolas, monospace" font-size="10.5" font-weight="700">npm v{xml_escape(npm_version)}</text>
  <text x="803" y="35.5" text-anchor="end" fill="#4ADE80" font-family="Consolas, monospace" font-size="11" font-weight="700">&#x2197;</text>
</svg>
'''


def render_architecture_map_svg():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="252" viewBox="0 0 840 252" fill="none">
  <defs>
    <linearGradient id="archBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F2FF" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="#8B5CF6" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#4ADE80" stop-opacity="0.55"/>
    </linearGradient>
    <radialGradient id="hubHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#00F2FF" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0"/>
    </radialGradient>
    <marker id="arrCyan" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#00F2FF"/>
    </marker>
    <marker id="arrViolet" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#8B5CF6"/>
    </marker>
    <marker id="arrGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#4ADE80"/>
    </marker>
    <marker id="arrAmber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#F59E0B"/>
    </marker>
  </defs>
  <style>
    @keyframes flowDash { to { stroke-dashoffset: -22; } }
    @keyframes hubPulse { 0%, 100% { opacity: 0.72; } 50% { opacity: 1; } }
    .flow { stroke-dasharray: 6 5; animation: flowDash 1.6s linear infinite; }
    .hubRing { animation: hubPulse 2.8s ease-in-out infinite; }
  </style>

  <rect x="1" y="1" width="838" height="250" rx="12" fill="#0D1117" stroke="url(#archBorder)" stroke-width="1.3"/>
  <text x="20" y="28" fill="#00F2FF" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="700" letter-spacing="0.5">STACK &amp; PROJECT MAP</text>
  <text x="820" y="28" text-anchor="end" fill="#8B949E" font-family="Consolas, monospace" font-size="10">CORE CAPABILITIES -&gt; SHIPPED SYSTEMS</text>
  <line x1="20" y1="39" x2="820" y2="39" stroke="#21262D"/>

  <path d="M 212 84 C 272 84, 278 134, 336 134" stroke="#00F2FF" stroke-width="1.8" fill="none" opacity="0.85" class="flow" marker-end="url(#arrCyan)"/>
  <path d="M 212 145 L 334 145" stroke="#8B5CF6" stroke-width="1.8" fill="none" opacity="0.9" class="flow" marker-end="url(#arrViolet)"/>
  <path d="M 212 206 C 272 206, 278 156, 336 156" stroke="#4ADE80" stroke-width="1.8" fill="none" opacity="0.85" class="flow" marker-end="url(#arrGreen)"/>

  <path d="M 504 130 C 562 130, 566 75, 622 75" stroke="#00F2FF" stroke-width="1.8" fill="none" opacity="0.85" class="flow" marker-end="url(#arrCyan)"/>
  <path d="M 504 140 C 562 140, 566 122, 622 122" stroke="#8B5CF6" stroke-width="1.8" fill="none" opacity="0.9" class="flow" marker-end="url(#arrViolet)"/>
  <path d="M 504 150 C 562 150, 566 168, 622 168" stroke="#4ADE80" stroke-width="1.8" fill="none" opacity="0.85" class="flow" marker-end="url(#arrGreen)"/>
  <path d="M 504 160 C 562 160, 566 215, 622 215" stroke="#F59E0B" stroke-width="1.8" fill="none" opacity="0.85" class="flow" marker-end="url(#arrAmber)"/>

  <g font-family="Segoe UI, Ubuntu, sans-serif">
    <rect x="24" y="61" width="188" height="46" rx="9" fill="#161B22" stroke="#00F2FF" stroke-width="1.5"/>
    <text x="40" y="81" fill="#E6EDF3" font-size="12" font-weight="700">Core Languages</text>
    <text x="40" y="97" fill="#8B949E" font-family="Consolas, monospace" font-size="9.5">TS &#183; Python &#183; C# &#183; JS</text>

    <rect x="24" y="122" width="188" height="46" rx="9" fill="#161B22" stroke="#8B5CF6" stroke-width="1.5"/>
    <text x="40" y="142" fill="#E6EDF3" font-size="12" font-weight="700">AI &amp; Vision</text>
    <text x="40" y="158" fill="#8B949E" font-family="Consolas, monospace" font-size="9.5">Gemini &#183; Groq &#183; Deepgram</text>

    <rect x="24" y="183" width="188" height="46" rx="9" fill="#161B22" stroke="#4ADE80" stroke-width="1.5"/>
    <text x="40" y="203" fill="#E6EDF3" font-size="12" font-weight="700">Cloud &amp; Databases</text>
    <text x="40" y="219" fill="#8B949E" font-family="Consolas, monospace" font-size="9.5">Turso &#183; Supabase &#183; Docker</text>
  </g>

  <ellipse cx="420" cy="145" rx="94" ry="52" fill="url(#hubHalo)"/>
  <polygon points="362,107 478,107 506,145 478,183 362,183 334,145" fill="#161B22" stroke="#00F2FF" stroke-width="2.2" class="hubRing"/>
  <polygon points="366,112 474,112 499,145 474,178 366,178 341,145" fill="none" stroke="#8B5CF6" stroke-opacity="0.55" stroke-width="1"/>
  <text x="420" y="141" text-anchor="middle" fill="#00F2FF" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13.5" font-weight="700" letter-spacing="0.4">ASTREON STACK</text>
  <text x="420" y="158" text-anchor="middle" fill="#8B949E" font-family="Consolas, monospace" font-size="9.5">Full-Stack &amp; AI Builder</text>

  <g font-family="Segoe UI, Ubuntu, sans-serif">
    <rect x="628" y="56" width="188" height="38" rx="8" fill="#161B22" stroke="#00F2FF" stroke-opacity="0.85" stroke-width="1.3"/>
    <circle cx="645" cy="75" r="4" fill="#00F2FF"/>
    <text x="657" y="72" fill="#E6EDF3" font-size="11.5" font-weight="700">Stride OS</text>
    <text x="657" y="86" fill="#8B949E" font-family="Consolas, monospace" font-size="9">Next.js 16 &#183; Career OS</text>

    <rect x="628" y="103" width="188" height="38" rx="8" fill="#161B22" stroke="#8B5CF6" stroke-opacity="0.85" stroke-width="1.3"/>
    <circle cx="645" cy="122" r="4" fill="#8B5CF6"/>
    <text x="657" y="119" fill="#E6EDF3" font-size="11.5" font-weight="700">Coco AI</text>
    <text x="657" y="133" fill="#8B949E" font-family="Consolas, monospace" font-size="9">Electron &#183; Desktop Copilot</text>

    <rect x="628" y="149" width="188" height="38" rx="8" fill="#161B22" stroke="#4ADE80" stroke-opacity="0.85" stroke-width="1.3"/>
    <circle cx="645" cy="168" r="4" fill="#4ADE80"/>
    <text x="657" y="165" fill="#E6EDF3" font-size="11.5" font-weight="700">Astra Vision</text>
    <text x="657" y="179" fill="#8B949E" font-family="Consolas, monospace" font-size="9">JS &#183; Visual Perception</text>

    <rect x="628" y="196" width="188" height="38" rx="8" fill="#161B22" stroke="#F59E0B" stroke-opacity="0.85" stroke-width="1.3"/>
    <circle cx="645" cy="215" r="4" fill="#F59E0B"/>
    <text x="657" y="212" fill="#E6EDF3" font-size="11.5" font-weight="700">ZK Password Vault</text>
    <text x="657" y="226" fill="#8B949E" font-family="Consolas, monospace" font-size="9">Client-Side Crypto</text>
  </g>
</svg>
'''


BOT_COMMIT_RE = re.compile(
    r"^(chore\((telemetry|visuals|profile|agent)\):|update high-fidelity 3d skyline)",
    re.IGNORECASE,
)


def is_bot_commit(message):
    first = (message or "").strip().splitlines()[0] if (message or "").strip() else ""
    if not first:
        return True
    if "[skip ci]" in first.lower():
        return True
    return bool(BOT_COMMIT_RE.search(first))


def parse_iso_utc(ts):
    if not ts:
        return None
    try:
        return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None


def format_age(dt, now_utc):
    if not dt:
        return "recently"
    secs = max(0, int((now_utc - dt).total_seconds()))
    if secs < 3600:
        return f"{max(1, secs // 60)}m ago"
    if secs < 86400:
        return f"{secs // 3600}h ago"
    days = secs // 86400
    if days < 60:
        return f"{days}d ago"
    return f"{days // 30}mo ago"


def bucket_8_weeks(commit_dates, now_utc):
    buckets = [0] * 8
    for dt in commit_dates:
        if not dt:
            continue
        days_ago = (now_utc - dt).total_seconds() / 86400.0
        if 0 <= days_ago < 56:
            week_idx = 7 - int(days_ago // 7)
            if 0 <= week_idx < 8:
                buckets[week_idx] += 1
    return buckets


def build_mini_visual(kind, accent):
    if kind == "stride":
        circ = 2 * math.pi * 21
        dash = round(circ * 0.94, 1)
        return (
            f'<rect x="266" y="58" width="131" height="96" rx="9" fill="#111827" stroke="{accent}" stroke-opacity="0.32"/>'
            f'<text x="276" y="73" fill="#8B949E" font-family="Consolas, monospace" font-size="7.5" letter-spacing="0.5">ATS MATCH</text>'
            f'<rect x="276" y="81" width="38" height="4" rx="2" fill="#21262D"/>'
            f'<rect x="276" y="90" width="30" height="4" rx="2" fill="#21262D"/>'
            f'<rect x="276" y="99" width="34" height="4" rx="2" fill="#21262D"/>'
            f'<rect x="276" y="108" width="24" height="4" rx="2" fill="#21262D"/>'
            f'<rect x="274" y="78" width="42" height="2" rx="1" fill="{accent}" opacity="0.85" class="scan"/>'
            f'<circle cx="356" cy="108" r="21" fill="none" stroke="#1E293B" stroke-width="4.5"/>'
            f'<circle cx="356" cy="108" r="21" fill="none" stroke="{accent}" stroke-width="4.5" stroke-linecap="round" '
            f'stroke-dasharray="{dash} {round(circ, 1)}" transform="rotate(-90 356 108)"/>'
            f'<text x="356" y="111" text-anchor="middle" fill="#E6EDF3" font-family="Segoe UI, sans-serif" font-size="11.5" font-weight="700">94</text>'
            f'<text x="356" y="120" text-anchor="middle" fill="{accent}" font-family="Consolas, monospace" font-size="6">SCORE</text>'
            f'<text x="276" y="143" fill="{accent}" font-family="Consolas, monospace" font-size="7.5" opacity="0.9">13 SCRAPERS &#183; A4</text>'
        )
    if kind == "coco":
        bar_heights = [14, 28, 40, 22, 44, 30, 16]
        bars = []
        for idx, h in enumerate(bar_heights):
            bx = 281 + idx * 14.5
            by = 114 - h / 2
            delay = round(idx * 0.16, 2)
            bars.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="7.5" height="{h}" rx="3.7" fill="url(#cocoWave)" '
                f'style="transform-origin: {bx + 3.75:.1f}px 114px; animation: wave {1.3 + (idx % 3) * 0.25:.2f}s {delay}s ease-in-out infinite;"/>'
            )
        return (
            f'<rect x="266" y="58" width="131" height="96" rx="9" fill="#111827" stroke="{accent}" stroke-opacity="0.32"/>'
            f'<text x="276" y="73" fill="#8B949E" font-family="Consolas, monospace" font-size="7.5" letter-spacing="0.5">LIVE STT</text>'
            f'<circle cx="381" cy="70" r="3" fill="#4ADE80" class="pulseDot"/>'
            f'{"".join(bars)}'
            f'<text x="276" y="144" fill="#C4B5FD" font-family="Consolas, monospace" font-size="7.5" opacity="0.9">STEALTH &#183; MULTI-AI</text>'
        )
    if kind == "astra":
        return (
            f'<rect x="266" y="58" width="131" height="96" rx="9" fill="#111827" stroke="{accent}" stroke-opacity="0.32"/>'
            f'<path d="M 278 72 L 278 66 L 284 66 M 379 66 L 385 66 L 385 72 M 278 136 L 278 142 L 284 142 M 379 142 L 385 142 L 385 136" '
            f'stroke="{accent}" stroke-width="1.3" fill="none" opacity="0.7"/>'
            f'<circle cx="331.5" cy="102" r="24" fill="none" stroke="{accent}" stroke-opacity="0.28" stroke-dasharray="3 3"/>'
            f'<circle cx="331.5" cy="102" r="14" fill="none" stroke="{accent}" stroke-opacity="0.45"/>'
            f'<g style="transform-origin: 331.5px 102px; animation: radarSpin 6s linear infinite;">'
            f'<line x1="331.5" y1="102" x2="331.5" y2="76" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M 331.5 102 L 331.5 78 A 24 24 0 0 1 350 87 Z" fill="{accent}" fill-opacity="0.20"/>'
            f'</g>'
            f'<line x1="302" y1="102" x2="361" y2="102" stroke="{accent}" stroke-opacity="0.28" stroke-width="1"/>'
            f'<line x1="331.5" y1="73" x2="331.5" y2="131" stroke="{accent}" stroke-opacity="0.28" stroke-width="1"/>'
            f'<circle cx="331.5" cy="102" r="2.8" fill="{accent}"/>'
            f'<text x="331.5" y="144" text-anchor="middle" fill="{accent}" font-family="Consolas, monospace" font-size="7.2" opacity="0.9">VISION LOCK</text>'
        )
    # zk vault
    cells = []
    op_delays = [0.0, 0.35, 0.7, 0.15, 0.5, 0.85, 0.25, 0.6, 0.95, 0.1, 0.45, 0.8]
    idx = 0
    for r in range(2):
        for c in range(6):
            cx = 281 + c * 17
            cy = 113 + r * 11
            delay = op_delays[idx % len(op_delays)]
            fill = accent if (r + c) % 2 == 0 else "#FDE68A"
            cells.append(
                f'<rect x="{cx}" y="{cy}" width="12" height="7" rx="1.5" fill="{fill}" '
                f'style="animation: cipher 2.4s {delay}s ease-in-out infinite;"/>'
            )
            idx += 1
    return (
        f'<rect x="266" y="58" width="131" height="96" rx="9" fill="#111827" stroke="{accent}" stroke-opacity="0.32"/>'
        f'<path d="M 322 86 L 322 79 A 9.5 9.5 0 0 1 341 79 L 341 86" fill="none" stroke="{accent}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<rect x="317" y="85" width="29" height="20" rx="4" fill="#1F2937" stroke="{accent}" stroke-width="1.6"/>'
        f'<circle cx="331.5" cy="94" r="2.6" fill="{accent}"/>'
        f'<rect x="330.3" y="96" width="2.4" height="5" rx="1" fill="{accent}"/>'
        f'{"".join(cells)}'
        f'<text x="331.5" y="144" text-anchor="middle" fill="{accent}" font-family="Consolas, monospace" font-size="7.2" opacity="0.9">ZERO-KNOWLEDGE</text>'
    )


def render_project_card_svg(cfg, data):
    accent = cfg["accent"]
    flagship = cfg["flagship"]
    border_id = f"b_{cfg['id']}"
    if flagship:
        other = "#8B5CF6" if cfg["id"] == "stride" else "#00F2FF"
        border_def = (
            f'<linearGradient id="{border_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{accent}"/>'
            f'<stop offset="100%" stop-color="{other}"/>'
            f'</linearGradient>'
        )
        stroke_ref = f"url(#{border_id})"
        stroke_w = "1.7"
    else:
        border_def = ""
        stroke_ref = accent
        stroke_w = "1.2"

    # Build stack chips
    chips = []
    chip_x = 18
    for tag in cfg["chips"][:3]:
        w = max(38, round(len(tag) * 5.8 + 14))
        chips.append(
            f'<rect x="{chip_x}" y="135" width="{w}" height="19" rx="4.5" fill="#161B22" stroke="#30363D" stroke-width="0.9"/>'
            f'<text x="{chip_x + w / 2:.1f}" y="147.5" text-anchor="middle" fill="#C9D1D9" font-family="Consolas, monospace" font-size="8.6">{xml_escape(tag)}</text>'
        )
        chip_x += w + 6

    # Build 8-week sparkline
    sp = data["sparkline"][-8:]
    while len(sp) < 8:
        sp.insert(0, 0)
    sp_max = max(max(sp), 1)
    sp_bars = []
    for i, val in enumerate(sp):
        sx = 18 + i * 10
        sh = max(3, round((val / sp_max) * 20)) if val > 0 else 3
        sy = 205 - sh
        op = "0.24" if val == 0 else "0.95"
        sp_bars.append(f'<rect x="{sx}" y="{sy}" width="6.5" height="{sh}" rx="1.5" fill="{accent}" opacity="{op}"/>')

    status_dot = "#4ADE80" if data["status_ok"] else "#F59E0B"
    if cfg["id"] == "coco":
        status_dot = "#8B5CF6"
    elif cfg["id"] == "zk":
        status_dot = "#F59E0B"
    status_w = max(56, round(len(data["status_label"]) * 5.9 + 20))
    status_x = 397 - status_w

    meta_text = f"&#9733; {data['stars']} &#183; {data['forks']} forks &#183; {data['age']}"
    coco_grad = (
        '<linearGradient id="cocoWave" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#00F2FF"/>'
        '<stop offset="100%" stop-color="#8B5CF6"/>'
        '</linearGradient>'
        if cfg["id"] == "coco"
        else ""
    )
    role_w = max(68, round(len(cfg["role"]) * 5.9 + 16))
    lang_label = data["lang"] or cfg["fallback_lang"]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="415" height="220" viewBox="0 0 415 220" fill="none">
  <defs>
    {border_def}
    {coco_grad}
    <radialGradient id="glow_{cfg['id']}" cx="80%" cy="15%" r="65%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{0.14 if flagship else 0.08}"/>
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    @keyframes scan {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(31px); }} }}
    @keyframes wave {{ 0%, 100% {{ transform: scaleY(0.55); opacity: 0.78; }} 50% {{ transform: scaleY(1.0); opacity: 1; }} }}
    @keyframes radarSpin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes cipher {{ 0%, 100% {{ opacity: 0.18; }} 50% {{ opacity: 0.92; }} }}
    @keyframes pulseDot {{ 0%, 100% {{ opacity: 0.5; }} 50% {{ opacity: 1; }} }}
    .scan {{ animation: scan 2.8s ease-in-out infinite; }}
    .pulseDot {{ animation: pulseDot 2s ease-in-out infinite; }}
  </style>

  <rect x="1" y="1" width="413" height="218" rx="12" fill="#0D1117"/>
  <rect x="1" y="1" width="413" height="218" rx="12" fill="url(#glow_{cfg['id']})" stroke="{stroke_ref}" stroke-opacity="{0.95 if flagship else 0.55}" stroke-width="{stroke_w}"/>

  <rect x="18" y="15" width="{role_w}" height="19" rx="9.5" fill="#161B22" stroke="{accent}" stroke-opacity="0.65" stroke-width="0.9"/>
  <text x="{18 + role_w / 2:.1f}" y="27.5" text-anchor="middle" fill="{accent}" font-family="Consolas, monospace" font-size="8.3" font-weight="700">{xml_escape(cfg["role"])}</text>
  <circle cx="{28 + role_w}" cy="24.5" r="3" fill="{accent}"/>
  <text x="{36 + role_w}" y="27.5" fill="#8B949E" font-family="Consolas, monospace" font-size="8.8">{xml_escape(lang_label)}</text>

  <rect x="{status_x}" y="15" width="{status_w}" height="19" rx="9.5" fill="#161B22" stroke="{status_dot}" stroke-opacity="0.6" stroke-width="0.9"/>
  <circle cx="{status_x + 10}" cy="24.5" r="2.8" fill="{status_dot}" class="pulseDot"/>
  <text x="{status_x + 18}" y="27.5" fill="{status_dot}" font-family="Consolas, monospace" font-size="8.2" font-weight="700">{xml_escape(data["status_label"])}</text>

  <line x1="18" y1="45" x2="397" y2="45" stroke="#21262D"/>

  <g font-family="Segoe UI, Ubuntu, sans-serif">
    <text x="18" y="72" fill="#E6EDF3" font-size="16.5" font-weight="700">{xml_escape(cfg["title"])}</text>
    <text x="18" y="88" fill="{accent}" font-family="Consolas, monospace" font-size="9.5">{xml_escape(cfg["subtitle"])}</text>
    <text x="18" y="108" fill="#9CA3AF" font-size="10.6">{xml_escape(cfg["line1"])}</text>
    <text x="18" y="123" fill="#9CA3AF" font-size="10.6">{xml_escape(cfg["line2"])}</text>
  </g>
  {"".join(chips)}

  {build_mini_visual(cfg["id"], accent)}

  <line x1="18" y1="168" x2="397" y2="168" stroke="#21262D"/>
  <text x="18" y="180" fill="#6E7681" font-family="Consolas, monospace" font-size="7.5" letter-spacing="0.4">8W MOMENTUM</text>
  {"".join(sp_bars)}
  <text x="397" y="198" text-anchor="end" fill="#8B949E" font-family="Consolas, monospace" font-size="9.2">{meta_text}</text>
</svg>
'''


def render_action_pill_svg(label, accent, primary=False):
    fill = "#161B22"
    stroke_op = "0.78" if primary else "0.38"
    txt_color = "#E6EDF3" if primary else "#9CA3AF"
    dot_fill = accent if primary else "#6E7681"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="202" height="28" viewBox="0 0 202 28" fill="none">
  <rect x="0.8" y="0.8" width="200.4" height="26.4" rx="7.5" fill="{fill}" stroke="{accent}" stroke-opacity="{stroke_op}" stroke-width="1.1"/>
  <circle cx="15" cy="14" r="2.8" fill="{dot_fill}"/>
  <text x="103" y="17.5" text-anchor="middle" fill="{txt_color}" font-family="Consolas, monospace" font-size="9.6" font-weight="700">{xml_escape(label)}</text>
</svg>
'''


def main():
    print(f"Generating v5.0 Profile Assets for {USERNAME}...")
    token = os.getenv("GITHUB_TOKEN")
    headers = {"User-Agent": "Astreon-Profile-v5"}
    if token:
        headers["Authorization"] = f"token {token}"

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    ist_now = now_utc + datetime.timedelta(hours=5, minutes=30)
    timestamp = now_utc.strftime("%Y-%m-%d %H:%M:%S UTC")
    timestamp_short = now_utc.strftime("%Y-%m-%d UTC")

    # 1. User + all public repos (reused for stats, languages, project cards & live commits)
    stats = {
        "commits": "890+", "repos": 15, "stars": 5, "prs": 2, "issues": 2,
        "followers": 5, "cur_streak": 2, "max_streak": 9,
    }
    lang_totals = {}
    repos_by_name = {}
    repos = []
    try:
        user_data = gh_get(USER_URL, headers)
        stats["repos"] = user_data.get("public_repos", stats["repos"])
        stats["followers"] = user_data.get("followers", stats["followers"])
        repos = gh_get(f"{REPOS_URL}&sort=pushed&direction=desc", headers)
        stats["stars"] = sum(r.get("stargazers_count", 0) for r in repos)
        for r in repos:
            repos_by_name[r["name"]] = r
            lang = r.get("language")
            if lang:
                lang_totals[lang] = lang_totals.get(lang, 0) + max(1, r.get("size", 1))
    except Exception as e:
        print(f"REST metrics warning: {e}")

    # 2. Check live external service statuses + npm + Coco AI release
    weather_cond, weather_label = fetch_patna_weather()
    npm_version = "1.0.1"
    try:
        pkg = gh_get(NPM_PKG_URL, {"User-Agent": "Astreon-Profile-v5"}, timeout=6)
        latest = pkg.get("dist-tags", {}).get("latest")
        if latest:
            npm_version = latest
    except Exception:
        pass
    coco_tag = "v1.0.52"
    try:
        rel = gh_get(COCO_RELEASE_URL, headers, timeout=8)
        if rel.get("tag_name"):
            coco_tag = rel["tag_name"]
    except Exception:
        pass
    stride_code, stride_ok = check_http_status(STRIDE_URL)
    broker_code, broker_ok = check_http_status(BROKER_HEALTH_URL)
    services = [
        ("Stride", "astrework.app", "LIVE" if stride_ok else "STANDBY", stride_ok),
        ("Coco AI", f"Release {coco_tag}", "LIVE", True),
        ("Cloud Broker", "Supabase /health", f"HTTP {broker_code}" if broker_ok else "IDLE", broker_ok),
    ]

    # 3. Real commits + 8-week sparklines (replaces empty PushEvent.payload.commits)
    featured_cfgs = [
        {
            "id": "stride",
            "repo": "Career_Engine",
            "role": "★ FLAGSHIP",
            "flagship": True,
            "accent": "#00F2FF",
            "fallback_lang": "TypeScript",
            "title": "Stride",
            "subtitle": "Career OS · Next.js 16",
            "line1": "2-stage ATS scoring, A4 resumes,",
            "line2": "13 job scrapers & autofill HUD.",
            "chips": ["Prisma 7", "Turso", "Playwright"],
            "btn1": ("Source Repo ↗", True),
            "btn2": ("Architecture ↗", False),
            "status_label": "LIVE" if stride_ok else "STANDBY",
            "status_ok": stride_ok,
        },
        {
            "id": "coco",
            "repo": "COCO-AI",
            "role": "★ FLAGSHIP",
            "flagship": True,
            "accent": "#8B5CF6",
            "fallback_lang": "TypeScript",
            "title": "Coco AI",
            "subtitle": "Desktop Copilot · Electron",
            "line1": "Win32 stealth STT, multi-tier AI",
            "line2": "failover & signed auto-updater.",
            "chips": ["Deepgram", "Gemini", "Groq"],
            "btn1": (f"{coco_tag} .exe ↗", True),
            "btn2": ("Source / Docs ↗", False),
            "status_label": coco_tag,
            "status_ok": True,
        },
        {
            "id": "astra",
            "repo": "Astra-Vision",
            "role": "● ACTIVE",
            "flagship": False,
            "accent": "#4ADE80",
            "fallback_lang": "JavaScript",
            "title": "Astra Vision",
            "subtitle": "Visual Perception · JS",
            "line1": "Screen analysis, visual perception",
            "line2": "& real-time processing engine.",
            "chips": ["Vision", "Realtime", "Web"],
            "btn1": ("Source Repo ↗", False),
            "btn2": ("Live Demo ↗", True),
            "status_label": "LIVE",
            "status_ok": True,
        },
        {
            "id": "zk",
            "repo": "Zero-Knowledge-Password-Manager",
            "role": "● SECURITY",
            "flagship": False,
            "accent": "#F59E0B",
            "fallback_lang": "TypeScript",
            "title": "ZK Password Vault",
            "subtitle": "Zero-Knowledge · Crypto",
            "line1": "Client-side encrypted password",
            "line2": "vault with local-first security.",
            "chips": ["Crypto", "Local-First", "ZK"],
            "btn1": ("Source Repo ↗", False),
            "btn2": ("Security Docs ↗", True),
            "status_label": "LOCAL",
            "status_ok": True,
        },
    ]

    repo_names_to_scan = [c["repo"] for c in featured_cfgs]
    if USERNAME not in repo_names_to_scan:
        repo_names_to_scan.append(USERNAME)

    featured_data = {}
    all_real_commits = []
    for rname in repo_names_to_scan:
        rmeta = repos_by_name.get(rname, {})
        per_page = 100 if rname != USERNAME else 20
        commit_dates = []
        try:
            clist = gh_get(f"https://api.github.com/repos/{USERNAME}/{rname}/commits?per_page={per_page}", headers, timeout=10)
            for item in clist:
                cobj = item.get("commit", {})
                msg = (cobj.get("message") or "").splitlines()[0]
                dt = parse_iso_utc(cobj.get("committer", {}).get("date") or cobj.get("author", {}).get("date"))
                if not is_bot_commit(msg):
                    commit_dates.append(dt)
                    all_real_commits.append((dt or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc), item.get("sha", "0000000"), rname, msg))
        except Exception as e:
            print(f"Commits fetch warning ({rname}): {e}")
        if rname in [c["repo"] for c in featured_cfgs]:
            pushed_dt = parse_iso_utc(rmeta.get("pushed_at")) or (commit_dates[0] if commit_dates else None)
            featured_data[rname] = {
                "stars": rmeta.get("stargazers_count", 0),
                "forks": rmeta.get("forks_count", 0),
                "lang": rmeta.get("language") or "",
                "age": format_age(pushed_dt, now_utc),
                "sparkline": bucket_8_weeks(commit_dates, now_utc),
            }

    all_real_commits.sort(key=lambda x: x[0], reverse=True)
    recent_commits = [(sha, rname, msg) for _, sha, rname, msg in all_real_commits[:4]]
    push_events = []
    seen_repos = set()
    for _, _, rname, msg in all_real_commits:
        if rname != USERNAME and rname not in seen_repos and len(push_events) < 3:
            push_events.append({
                "repo": rname,
                "url": f"https://github.com/{USERNAME}/{rname}",
                "summary": clean_commit_msg(msg),
            })
            seen_repos.add(rname)

    # 4. GraphQL 52-week calendar & totals (when GITHUB_TOKEN is available)
    weekly_counts = []
    total_year = 890
    if token:
        try:
            gql = f'''
            query {{
              user(login: "{USERNAME}") {{
                contributionsCollection {{
                  totalCommitContributions
                  restrictedContributionsCount
                  contributionCalendar {{
                    totalContributions
                    weeks {{
                      contributionDays {{
                        date
                        contributionCount
                      }}
                    }}
                  }}
                }}
                pullRequests {{ totalCount }}
                issues {{ totalCount }}
              }}
            }}
            '''
            res = gh_graphql(gql, token)
            u = res.get("data", {}).get("user", {})
            cc = u.get("contributionsCollection", {})
            cal = cc.get("contributionCalendar", {})
            weeks = cal.get("weeks", [])
            if weeks:
                weekly_counts = [
                    sum(int(d.get("contributionCount", 0)) for d in w.get("contributionDays", []))
                    for w in weeks
                ]
                cur_s, max_s = compute_streaks(weeks)
                stats["cur_streak"] = cur_s
                stats["max_streak"] = max_s
            if cal.get("totalContributions"):
                total_year = cal["totalContributions"]
            total_commits = cc.get("totalCommitContributions", 0) + cc.get("restrictedContributionsCount", 0)
            if total_commits:
                stats["commits"] = total_commits
            if "pullRequests" in u:
                stats["prs"] = u["pullRequests"]["totalCount"]
            if "issues" in u:
                stats["issues"] = u["issues"]["totalCount"]
        except Exception as e:
            print(f"GraphQL metrics warning: {e}")

    if not weekly_counts:
        weekly_counts = [
            3, 5, 2, 0, 4, 8, 6, 12, 9, 4, 7, 15, 11,
            6, 18, 22, 14, 9, 13, 19, 25, 16, 8, 12, 20, 28,
            15, 10, 14, 24, 30, 18, 11, 22, 19, 16, 27, 21, 13,
            17, 26, 20, 15, 29, 34, 22, 18, 24, 31, 28, 36, 42,
        ]

    sorted_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True) or [
        ("TypeScript", 70), ("C#", 16), ("Python", 6), ("JavaScript", 5), ("HTML", 3)
    ]

    os.makedirs("assets", exist_ok=True)
    outputs = {
        "assets/pixel-studio.svg": render_pixel_studio_svg(recent_commits, sorted_langs, ist_now, weather_cond, weather_label),
        "assets/dev-holo-card.svg": render_holo_card_svg(stats, timestamp_short),
        "assets/language-orbit.svg": render_language_orbit_svg(sorted_langs),
        "assets/ops-status.svg": render_ops_status_svg(services, timestamp_short),
        "assets/commit-equalizer.svg": render_commit_equalizer_svg(weekly_counts, total_year),
        "assets/terminal-resume.svg": render_terminal_resume_svg(npm_version),
        "assets/architecture-map.svg": render_architecture_map_svg(),
    }
    for cfg in featured_cfgs:
        pdata = featured_data.get(cfg["repo"], {
            "stars": 0, "forks": 0, "lang": cfg["fallback_lang"], "age": "—", "sparkline": [0] * 8,
        })
        pdata["status_label"] = cfg["status_label"]
        pdata["status_ok"] = cfg["status_ok"]
        outputs[f"assets/proj-{cfg['id']}.svg"] = render_project_card_svg(cfg, pdata)
        outputs[f"assets/btn-{cfg['id']}-1.svg"] = render_action_pill_svg(cfg["btn1"][0], cfg["accent"], primary=cfg["btn1"][1])
        outputs[f"assets/btn-{cfg['id']}-2.svg"] = render_action_pill_svg(cfg["btn2"][0], cfg["accent"], primary=cfg["btn2"][1])

    for path, content in outputs.items():
        ET.fromstring(content)  # Fail fast if any SVG is invalid XML
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    print(f"Generated & XML-validated {len(outputs)} SVGs successfully.")
    if recent_commits:
        print("Live commits:", " | ".join(f"{s[:7]} {r}" for s, r, _ in recent_commits))

    # 5. Update README audit log
    readme_path = "README.md"
    if not os.path.exists(readme_path):
        return
    log_content = f"**`Last Updated: {timestamp}`**\n\n### Recent Commits\n\n"
    if not push_events:
        log_content += "*- No recent public pushes yet.*\n"
    else:
        for ev in push_events:
            log_content += f"- **[{ev['repo']}]({ev['url']})**: *{ev['summary']}*\n"

    with open(readme_path, "r", encoding="utf-8") as f:
        readme = f.read()
    pattern = r"(<!-- START_AUDIT_LOG -->\n).*?(\n<!-- END_AUDIT_LOG -->)"
    new_readme = re.sub(pattern, rf"\1{log_content}\2", readme, count=1, flags=re.DOTALL)
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(new_readme)
    print("Profile v5.0 assets and audit log updated.")


if __name__ == "__main__":
    main()
