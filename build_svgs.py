#!/usr/bin/env python3
"""Gera assets/stack.svg e assets/stats.svg no mesmo estilo do assets/header.svg.

Uso:
  python scripts/build_svgs.py            # usa GITHUB_TOKEN e GITHUB_USER (Action)
  python scripts/build_svgs.py --mock     # dados de exemplo, para pré-visualizar
"""
import json, os, sys, datetime, urllib.request
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
W = 860
SANS = "-apple-system, 'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

# ---------------------------------------------------------------- base visual

def card(height, body, extra_css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b0f19"/><stop offset="1" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="accent" spreadMethod="repeat" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#a78bfa"/><stop offset="0.5" stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0" dur="4s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#a78bfa"/><stop offset="0.5" stop-color="#60a5fa"/><stop offset="1" stop-color="#22d3ee"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#7c3aed" stop-opacity="0.30"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1.2" fill="#ffffff" fill-opacity="0.06"/>
    </pattern>
    <clipPath id="card"><rect width="{W}" height="{height}" rx="18"/></clipPath>
  </defs>
  <style>
    .sans {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
    .orb {{ animation: drift 10s ease-in-out infinite alternate; }}
    @keyframes drift {{ from {{ transform: translate(0,0); }} to {{ transform: translate(60px,-20px); }} }}
    {extra_css}
  </style>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{height}" fill="url(#bg)"/>
    <rect width="{W}" height="{height}" fill="url(#dots)"/>
    <circle class="orb" cx="90" cy="{height}" r="200" fill="url(#glow)"/>
  </g>
  <rect x="0.5" y="0.5" width="{W-1}" height="{height-1}" rx="18" fill="none" stroke="#ffffff" stroke-opacity="0.08"/>
{body}
</svg>
'''

def section_label(x, y, text):
    return (f'  <text x="{x}" y="{y}" class="mono" font-size="11" letter-spacing="1.5" fill="#9ca3af">{escape(text.upper())}</text>\n'
            f'  <rect x="{x}" y="{y+9}" width="28" height="2" rx="1" fill="url(#accent)"/>\n')

# ---------------------------------------------------------------- stack.svg

STACK = [
    ("Copilotos & Automação", [
        ("Claude", "Cl", "#D97757"), ("Codex", ">_", "#E5E7EB"), ("Gemini", "Ge", "#A78BFA"), ("n8n", "n8", "#EA4B71")]),
    ("Infra, Dados & Mensageria", [
        ("Docker", "Dk", "#2496ED"), ("PostgreSQL", "Pg", "#6B8FF0"), ("Supabase", "Sb", "#3FCF8E"),
        ("SQL Server", "Sq", "#E2504F"), ("Redis", "Rd", "#FF4438"), ("RabbitMQ", "Rq", "#FF6600"),
        ("Google Cloud", "Gc", "#4285F4")]),
    ("Linguagens & Frameworks", [
        ("C#", "C#", "#B86BB3"), (".NET", ".N", "#8A6BF0"), ("Java", "Jv", "#ED8B00"),
        ("TypeScript", "TS", "#4F9BE8"), ("JavaScript", "JS", "#F7DF1E"), ("Node.js", "Nd", "#7CC36A"),
        ("Express", "Ex", "#E5E7EB"), ("React", "Re", "#61DAFB"), ("Vite", "Vi", "#A66BFF"),
        ("Tailwind", "Tw", "#22D3EE"), ("Git", "Gt", "#F05032")]),
]

def build_stack():
    PAD, LABEL_W, CHIP_H, GAP, ROW_GAP = 32, 204, 32, 7, 26
    CHAR = 7.25  # largura aprox. de um caractere mono 12.5px
    x0, xmax = PAD + LABEL_W, W - PAD
    y = 30
    out = '  <text x="32" y="44" class="mono" font-size="15" fill="#a78bfa">❯</text>\n'
    out += '  <text x="52" y="44" class="mono" font-size="15" fill="#e5e7eb">stack <tspan fill="#6b7280">--all</tspan></text>\n'
    y = 76
    for label, items in STACK:
        out += section_label(PAD, y + 20, label)
        x, row_y = x0, y
        for name, mono, color in items:
            w = 38 + len(name) * CHAR + 12
            if x + w > xmax:
                x, row_y = x0, row_y + CHIP_H + GAP
            out += (f'  <g>\n'
                    f'    <rect x="{x}" y="{row_y}" width="{w:.0f}" height="{CHIP_H}" rx="9" fill="#ffffff" fill-opacity="0.04" stroke="#ffffff" stroke-opacity="0.08"/>\n'
                    f'    <rect x="{x+6}" y="{row_y+6}" width="20" height="20" rx="5" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-opacity="0.45"/>\n'
                    f'    <text x="{x+16}" y="{row_y+20}" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="{color}">{escape(mono)}</text>\n'
                    f'    <text x="{x+34}" y="{row_y+21}" class="mono" font-size="12.5" fill="#e5e7eb">{escape(name)}</text>\n'
                    f'  </g>\n')
            x += w + GAP
        y = row_y + CHIP_H + ROW_GAP
        if label != STACK[-1][0]:
            out += f'  <line x1="{PAD}" y1="{y - ROW_GAP/2}" x2="{W-PAD}" y2="{y - ROW_GAP/2}" stroke="#ffffff" stroke-opacity="0.06"/>\n'
    height = int(y + 6)
    return card(height, out)

# ---------------------------------------------------------------- dados

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
  }
}"""

def fetch(user, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    u = payload["data"]["user"]
    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or "#9ca3af"])[0] += e["size"]
    return {
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "repos": u["repositories"]["totalCount"],
        "total": cc["contributionCalendar"]["totalContributions"],
        "days": [(d["date"], d["contributionCount"]) for d in days],
        "langs": langs,
    }

def mock():
    import random
    random.seed(7)
    today = datetime.date.today()
    days = [((today - datetime.timedelta(days=i)).isoformat(), random.choice([0, 0, 1, 2, 3, 5])) for i in range(365)][::-1]
    for i in range(1, 9):
        days[-i] = (days[-i][0], 3)
    return {"commits": 412, "prs": 38, "issues": 12, "stars": 5, "repos": 56,
            "total": sum(c for _, c in days), "days": days,
            "langs": {"TypeScript": [520, "#3178c6"], "C#": [410, "#178600"], "JavaScript": [300, "#f1e05a"],
                      "Java": [120, "#b07219"], "CSS": [90, "#663399"], "HTML": [60, "#e34c26"]}}

def streaks(days):
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:  # hoje ainda sem contribuição não quebra a sequência
        i -= 1
    current = 0
    while i >= 0 and counts[i] > 0:
        current += 1
        i -= 1
    return current, longest

# ---------------------------------------------------------------- stats.svg

def fmt(n):
    return f"{n:,}".replace(",", ".")

def build_stats(d):
    H = 230
    PAD, GAP = 32, 28
    colw = (W - 2 * PAD - 2 * GAP) / 3
    xs = [PAD + i * (colw + GAP) for i in range(3)]
    out = ""

    # 1) atividade
    x = xs[0]
    out += section_label(x, 40, "Atividade")
    rows = [("Commits (12 meses)", d["commits"]), ("Pull requests", d["prs"]), ("Issues", d["issues"]),
            ("Estrelas", d["stars"]), ("Repositórios", d["repos"])]
    for i, (k, v) in enumerate(rows):
        yy = 84 + i * 29
        out += f'  <text x="{x}" y="{yy}" class="mono" font-size="12.5" fill="#9ca3af">{escape(k)}</text>\n'
        out += f'  <text x="{x+colw:.0f}" y="{yy}" text-anchor="end" class="mono" font-size="13" font-weight="700" fill="#e5e7eb">{fmt(v)}</text>\n'

    out += f'  <line x1="{xs[1]-GAP/2:.0f}" y1="34" x2="{xs[1]-GAP/2:.0f}" y2="{H-34}" stroke="#ffffff" stroke-opacity="0.07"/>\n'
    out += f'  <line x1="{xs[2]-GAP/2:.0f}" y1="34" x2="{xs[2]-GAP/2:.0f}" y2="{H-34}" stroke="#ffffff" stroke-opacity="0.07"/>\n'

    # 2) linguagens
    x = xs[1]
    out += section_label(x, 40, "Linguagens")
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in top) or 1
    out += f'  <clipPath id="bar"><rect x="{x}" y="68" width="{colw:.0f}" height="8" rx="4"/></clipPath>\n  <g clip-path="url(#bar)">\n'
    bx = x
    for name, (size, color) in top:
        bw = colw * size / total
        out += f'    <rect x="{bx:.1f}" y="68" width="{bw+0.5:.1f}" height="8" fill="{color}"/>\n'
        bx += bw
    out += '  </g>\n'
    for i, (name, (size, color)) in enumerate(top):
        cx = x + (i % 2) * (colw / 2)
        cy = 104 + (i // 2) * 28
        out += f'  <circle cx="{cx+5:.0f}" cy="{cy-4}" r="4.5" fill="{color}"/>\n'
        out += f'  <text x="{cx+16:.0f}" y="{cy}" class="mono" font-size="12" fill="#e5e7eb">{escape(name)}</text>\n'
        out += f'  <text x="{cx+colw/2-10:.0f}" y="{cy}" text-anchor="end" class="mono" font-size="11" fill="#6b7280">{100*size/total:.0f}%</text>\n'

    # 3) sequência
    x = xs[2]
    cur, longest = streaks(d["days"])
    out += section_label(x, 40, "Sequência")
    rcx, rcy, r = x + 52, 128, 46
    out += f'  <circle cx="{rcx:.0f}" cy="{rcy}" r="{r}" fill="none" stroke="#ffffff" stroke-opacity="0.08" stroke-width="6"/>\n'
    out += (f'  <circle cx="{rcx:.0f}" cy="{rcy}" r="{r}" fill="none" stroke="url(#ring)" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="{2*3.1416*r*0.82:.1f} 999" transform="rotate(-90 {rcx:.0f} {rcy})">\n'
            f'    <animate attributeName="stroke-dasharray" from="0 999" to="{2*3.1416*r*0.82:.1f} 999" dur="1.4s" fill="freeze"/>\n  </circle>\n')
    out += f'  <text x="{rcx:.0f}" y="{rcy+6}" text-anchor="middle" class="sans" font-size="30" font-weight="800" fill="#e5e7eb">{cur}</text>\n'
    out += f'  <text x="{rcx:.0f}" y="{rcy+24}" text-anchor="middle" class="mono" font-size="10" fill="#9ca3af">dias</text>\n'
    tx = x + 120
    for i, (k, v) in enumerate([("Contribuições", d["total"]), ("Maior sequência", longest)]):
        yy = 104 + i * 50
        out += f'  <text x="{tx:.0f}" y="{yy}" class="mono" font-size="11" fill="#9ca3af">{k}</text>\n'
        out += f'  <text x="{tx:.0f}" y="{yy+22}" class="sans" font-size="20" font-weight="800" fill="#e5e7eb">{fmt(v)}</text>\n'

    stamp = datetime.date.today().strftime("%d/%m/%Y")
    out += f'  <text x="{W-PAD}" y="{H-16}" text-anchor="end" class="mono" font-size="9.5" fill="#4b5563">atualizado em {stamp}</text>\n'
    return card(H, out)

# ---------------------------------------------------------------- main

if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, "stack.svg"), "w") as f:
        f.write(build_stack())
    if "--mock" in sys.argv:
        data = mock()
    else:
        data = fetch(os.environ.get("GITHUB_USER", "mattmascarenhas"), os.environ["GITHUB_TOKEN"])
    with open(os.path.join(ASSETS, "stats.svg"), "w") as f:
        f.write(build_stats(data))
    print("ok: assets/stack.svg, assets/stats.svg")
