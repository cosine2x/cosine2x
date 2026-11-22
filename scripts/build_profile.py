#!/usr/bin/env python3
"""
manual live data:   python3 scripts/build_profile.py
"""
import argparse, calendar, datetime as dt, json, os, random, sys, urllib.request
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))

USERNAME = "cosine2x"
LOCATION = "Somewhere in the general multiverse"

ACCENT = "#bd93f9"
HEADER = "#bd93f9"
LABEL = "#ff79c6"
DOT = "#6272a4"
VALUE = "#d6bcfa"
STATS = "#bd93f9"
DIV = "#44475a"
BG = "#060606"
BORDER = "#252525"

ap = argparse.ArgumentParser()
ap.add_argument("--user", default=USERNAME)
ap.add_argument("--out", default=os.path.join(HERE, "..", "profile.svg"))
ap.add_argument("--offline", action="store_true")
ap.add_argument("--created")
ap.add_argument("--repos", type=int)
ap.add_argument("--stars", type=int)
ap.add_argument("--commits", type=int)
ap.add_argument("--followers", type=int)
args = ap.parse_args()


def api(path):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-card"},
    )
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


if args.offline:
    created = dt.datetime.strptime(args.created, "%Y-%m-%d")
    repos, stars, commits, followers = args.repos, args.stars, args.commits, args.followers
else:
    u = api("/users/" + args.user)
    created = dt.datetime.strptime(u["created_at"], "%Y-%m-%dT%H:%M:%SZ")
    repos, followers = u["public_repos"], u["followers"]
    stars, page = 0, 1
    while True:
        batch = api("/users/%s/repos?per_page=100&page=%d" % (args.user, page))
        if not batch:
            break
        stars += sum(r["stargazers_count"] for r in batch)
        page += 1
    commits = api("/search/commits?q=author:%s&per_page=1" % args.user)["total_count"]


def uptime(start, now):
    y, m, d = now.year - start.year, now.month - start.month, now.day - start.day
    if d < 0:
        m -= 1
        pm, py = (now.month - 1, now.year) if now.month > 1 else (12, now.year - 1)
        d += calendar.monthrange(py, pm)[1]
    if m < 0:
        y, m = y - 1, m + 12
    parts = ["%d %s%s" % (n, u, "" if n == 1 else "s") for n, u in ((y, "year"), (m, "month"), (d, "day")) if n]
    return ", ".join(parts) or "0 days"


UPTIME = uptime(created, dt.datetime.now(dt.timezone.utc).replace(tzinfo=None))
REPOS, STARS, COMMITS, FOLLOWERS = (str(v) for v in (repos, stars, commits, followers))
USER = args.user + "@github"

assets = json.load(open(os.path.join(HERE, "assets.json"), encoding="utf-8"))

PADX, PADY = 14, 10
ART_W = ART_H = 280
BOX_X, BOX_W, BOX_H = 296, 504, 280
W = PADX * 2 + BOX_X + BOX_W
H = PADY * 2 + max(ART_H, BOX_H)
FONT = "'JetBrains Mono','SF Mono',SFMono-Regular,ui-monospace,Menlo,Consolas,'DejaVu Sans Mono','Liberation Mono',monospace"

rnd = random.Random(7)


def f(x):
    return ("%.2f" % x).rstrip("0").rstrip(".")

rows = assets["portrait"]
n_rows, n_cols = len(rows), max(len(r) for r in rows)
cw_art, rh_art = ART_W / n_cols, ART_H / n_rows
fs_art = cw_art / 0.6
T_PORTRAIT = 3.0
portrait = []
for i, line in enumerate(rows):
    y = (i + 1) * rh_art - rh_art * 0.22
    portrait.append(
        '<text class="r" x="0" y="%s" textLength="%s" style="animation-delay:%ss">%s</text>'
        % (f(y), f(cw_art * len(line)), f(i * T_PORTRAIT / n_rows), escape(line))
    )

FS, CW = 13.5, 8.1
X0 = BOX_X + 13.5
BASELINES = [23, 42, 61, 90, 109, 128]
SCRAMBLE = list("01#$%&*+=?<>/\\|~^ABCDEFGHKMNRSXZabdefghkmnrsxz23456789")
FRAME, N_FRAMES, PER_CELL = 0.05, 3, 0.011
LINE_START = [0.15, 0.55, 0.95, 1.55, 1.95, 2.35]
glyphs, lines_svg = [], []


def put_char(ch, col, li, cls):
    if ch == " ":
        return
    x, y = X0 + col * CW, BASELINES[li]
    t = LINE_START[li] + col * PER_CELL
    for k in range(N_FRAMES):
        glyphs.append('<text class="g %s" x="%s" y="%s" style="animation-delay:%ss">%s</text>'
                      % (cls, f(x), f(y), f(t + k * FRAME), escape(rnd.choice(SCRAMBLE))))
    glyphs.append('<text class="f %s" x="%s" y="%s" style="animation-delay:%ss">%s</text>'
                  % (cls, f(x), f(y), f(t + N_FRAMES * FRAME), escape(ch)))


def put_str(s, col, li, cls):
    for i, ch in enumerate(s):
        put_char(ch, col + i, li, cls)


def divider(c0, c1, li):
    y = BASELINES[li] - 4.6
    t = LINE_START[li] + c0 * PER_CELL
    lines_svg.append('<line class="ln" x1="%s" y1="%s" x2="%s" y2="%s" pathLength="1" style="animation-delay:%ss;animation-duration:%ss"/>'
                     % (f(X0 + c0 * CW), f(y), f(X0 + c1 * CW), f(y), f(t), f(max(0.1, (c1 - c0) * PER_CELL))))


def leader_row(li, label, value, total, vcls, col0=0):
    put_char(".", col0, li, "l")
    put_str(label + ":", col0 + 2, li, "l")
    for c in range(col0 + 2 + len(label) + 2, col0 + total - len(value) - 1):
        put_char(".", c, li, "d")
    put_str(value, col0 + total - len(value), li, vcls)


TOTAL = 56
divider(0, 1.6, 0); put_str(USER, 2, 0, "h"); divider(2 + len(USER) + 1, TOTAL, 0)
leader_row(1, "Uptime", UPTIME, TOTAL, "v")
leader_row(2, "Location", LOCATION, TOTAL, "v")
divider(0, 1.6, 3); put_str("GitHub Stats", 2, 3, "h"); divider(2 + len("GitHub Stats") + 1, TOTAL, 3)
for li, (a, av, b, bv) in ((4, ("Repos", REPOS, "Stars", STARS)), (5, ("Commits", COMMITS, "Followers", FOLLOWERS))):
    leader_row(li, a, av, 26, "s", 0)
    put_char("|", 27, li, "x")
    leader_row(li, b, bv, 26, "s", 29)

wl = assets["welcome"]
INK_COLS = max(len(l.rstrip()) for l in wl)
WX0, WX1, WY0, WY1 = BOX_X + 68.5, BOX_X + 427.6, 190.0, 244.0
wcw, wrh = (WX1 - WX0) / INK_COLS, (WY1 - WY0) / len(wl)
welcome_svg = []
for li, line in enumerate(wl):
    y0, paths, c = WY0 + li * wrh, [], 0
    while c < len(line):
        ch = line[c]
        if ch not in "█▄▀":
            c += 1
            continue
        s = c
        while c < len(line) and line[c] == ch:
            c += 1
        x, w = WX0 + s * wcw, (c - s) * wcw + 0.35
        top, h = {"█": (y0, wrh), "▄": (y0 + wrh / 2, wrh / 2), "▀": (y0, wrh / 2)}[ch]
        paths.append("M%s %sh%sv%sh-%sz" % (f(x), f(top), f(w), f(h), f(w)))
    welcome_svg.append('<path class="w" d="%s" style="animation-delay:%ss"/>' % ("".join(paths), f(0.3 + li * 0.42)))

style = """
text{font-family:%(font)s;font-size:%(fs)spx;white-space:pre}
.pt text{font-size:%(fsa)spx;fill:%(accent)s;stroke:%(accent)s;stroke-width:.07px;paint-order:stroke}
.r{opacity:0;animation:on .12s linear forwards}
.g{opacity:0;animation:blip %(frame)ss steps(1,end) 1}
.f{opacity:0;animation:on .01s linear forwards}
.h{fill:%(h)s}.l{fill:%(l)s}.d{fill:%(d)s}.v{fill:%(v)s}.s{fill:%(s)s}.x{fill:%(x)s}
.ln{stroke:%(x)s;stroke-width:1;fill:none;stroke-dasharray:1;stroke-dashoffset:1;animation:draw .4s linear forwards}
.w{fill:%(accent)s;opacity:0;shape-rendering:crispEdges;animation:on .15s linear forwards}
@keyframes on{to{opacity:1}}
@keyframes blip{from,to{opacity:1}}
@keyframes draw{to{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){.r,.f,.w{animation-duration:0s;animation-delay:0s!important}.g{display:none}.ln{animation-duration:0s;animation-delay:0s!important}}
""" % dict(font=FONT, fs=FS, fsa=f(fs_art), accent=ACCENT, frame=FRAME, h=HEADER, l=LABEL, d=DOT, v=VALUE, s=STATS, x=DIV)

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s: %s repos, %s stars, %s commits, %s followers. Welcome.">'
    % (W, H, W, H, escape(USER), REPOS, STARS, COMMITS, FOLLOWERS),
    "<title>%s</title>" % escape(USER),
    "<style>%s</style>" % style,
    '<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG),
    '<g transform="translate(%d %d)" xml:space="preserve">' % (PADX, PADY),
    '<g class="pt">%s</g>' % "".join(portrait),
    '<rect x="%s" y="0.5" width="%s" height="%s" fill="none" stroke="%s" stroke-width="1"/>' % (BOX_X + 0.5, BOX_W - 1, BOX_H - 1, BORDER),
    "".join(lines_svg), "".join(glyphs), "".join(welcome_svg),
    "</g></svg>",
]
open(args.out, "w", encoding="utf-8").write("\n".join(svg))
print("wrote %s | uptime=%s repos=%s stars=%s commits=%s followers=%s" % (os.path.normpath(args.out), UPTIME, REPOS, STARS, COMMITS, FOLLOWERS))
