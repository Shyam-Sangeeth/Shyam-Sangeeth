"""Builds the GitHub stats cards (cards/*.svg) and the project badges (badges/*.svg) in the banner's style.

Usage: python tools/stats.py .   (run from the repo folder; needs GITHUB_TOKEN, since GitHub's GraphQL API needs a token)
The hourly workflow runs it with the workflow's own token, which sees public activity only.
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from carousel import (BG, BLUE, CARD, CYAN, DEEP, EDGE, F, GREEN, M, MUTED, ORANGE, TEXT, WIRE, USER, esc, mono, t)  # noqa: E402

# The projects in the README's Projects list, in its order: (repository, badge file name)
PROJECTS = [('AudioDesk', 'audiodesk'), ('CastDesk', 'castdesk'), ('Headroom', 'headroom'), ('KnobHub', 'knobhub'),
            ('KnobHub-Apps', 'knobhub-apps'), ('SensorPanel', 'sensorpanel'), ('OmniOS', 'omnios'),
            ('Edge_5.1_Audio_Netflix', 'netflix-51')]
NOT_IN_LANGUAGES = {USER}  # the profile repository's own tools aren't project code


def gql(query, **variables):
    req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query': query, 'variables': variables}).encode(),
                                 headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'User-Agent': 'profile-stats',
                                          'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    if out.get('errors'):
        raise SystemExit(f'GitHub API error: {out["errors"]}')
    return out['data']


def fetch():
    now = dt.datetime.now(dt.timezone.utc)
    year_start = dt.datetime(now.year, 1, 1, tzinfo=dt.timezone.utc)
    d = gql('''query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
      createdAt
      pullRequests { totalCount }
      issues { totalCount }
      thisYear: contributionsCollection(from: $from, to: $to) { totalCommitContributions contributionCalendar { totalContributions } }
      repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
        totalCount
        nodes { name stargazerCount releases { totalCount } latestRelease { tagName }
                languages(first: 20, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } } } } }''',
            login=USER, **{'from': year_start.isoformat(), 'to': now.isoformat()})['user']
    # every day since the account was made, a year at a time (the API's limit per query)
    days = {}
    start = dt.datetime.fromisoformat(d['createdAt'].replace('Z', '+00:00'))
    while start < now:
        end = min(start + dt.timedelta(days=365), now)
        cal = gql('''query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
          contributionsCollection(from: $from, to: $to) { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }''',
                  login=USER, **{'from': start.isoformat(), 'to': end.isoformat()})
        for w in cal['user']['contributionsCollection']['contributionCalendar']['weeks']:
            for day in w['contributionDays']:
                days[day['date']] = day['contributionCount']
        start = end
    return d, days, now.date()


# ---------------------------------------------------------------- drawing
def frame(w, h, title, sub=None):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><title>{esc(title)}</title>'
         f'<defs><pattern id="cg" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M25 0H0V25" fill="none" '
         f'stroke="#0f1f3c" stroke-width="0.6"/></pattern></defs>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{BG}" stroke="{EDGE}" stroke-width="1.5"/>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#cg)"/>')
    s += t(24, 36, title, size=16, weight=700)
    if sub:
        s += mono(w - 24, 36, sub, size=10, anchor='end', ls=1)
    return s


def num(n):
    return f'{n:,}'


def stats_card(d, year):
    repos = d['repositories']['nodes']
    releases = sum(r['releases']['totalCount'] for r in repos)
    rows = [('Public repositories', d['repositories']['totalCount']), ('Releases', releases),
            (f'Commits in {year}', d['thisYear']['totalCommitContributions']),
            (f'Contributions in {year}', d['thisYear']['contributionCalendar']['totalContributions']),
            ('Issues', d['issues']['totalCount']), ('Pull requests', d['pullRequests']['totalCount'])]
    s = frame(420, 200, 'GitHub stats', 'PUBLIC')
    for i, (label, value) in enumerate(rows):
        x, y = 24 + (i % 2) * 196, 64 + (i // 2) * 44
        s += f'<rect x="{x}" y="{y}" width="184" height="36" rx="8" fill="{CARD}" stroke="{WIRE}"/>'
        s += mono(x + 12, y + 22, label, size=10) + t(x + 172, y + 24, num(value), size=16, weight=700, anchor='end')
    return s + '</svg>\n'


def visible(hexcol):
    """GitHub's colour for a language, lightened when it would vanish on the dark card (PowerShell's is near black)."""
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    if 0.2126 * r + 0.7152 * g + 0.0722 * b >= 70:
        return hexcol
    return '#%02x%02x%02x' % tuple(round(c + (255 - c) * 0.45) for c in (r, g, b))


def languages_card(d):
    total = {}
    colors = {}
    for r in d['repositories']['nodes']:
        if r['name'] in NOT_IN_LANGUAGES:
            continue
        edges = r['languages']['edges']
        size = sum(e['size'] for e in edges)
        for e in edges:  # each project counts the same, so one large repository can't take over
            n = e['node']['name']
            total[n] = total.get(n, 0) + e['size'] / size
            colors[n] = visible(e['node']['color'] or MUTED)
    ranked = sorted(total.items(), key=lambda kv: -kv[1])
    allsize = sum(total.values()) or 1
    top = ranked[:6]
    other = allsize - sum(v for _, v in top)
    parts = [(n, v / allsize, colors[n]) for n, v in top]
    if other / allsize >= 0.005:
        parts.append(('Other', other / allsize, '#4a5d7a'))
    s = frame(420, 200, 'Top languages', 'EACH PROJECT COUNTS THE SAME')
    # one stacked bar, 2px gaps between segments
    x, bw = 24, 372
    gaps = 2 * (len(parts) - 1)
    s += f'<clipPath id="bar"><rect x="24" y="58" width="{bw}" height="12" rx="6"/></clipPath><g clip-path="url(#bar)">'
    for n, frac, col in parts:
        w = max((bw - gaps) * frac, 1.5)
        s += f'<rect x="{x:.1f}" y="58" width="{w:.1f}" height="12" fill="{col}"/>'
        x += w + 2
    s += '</g>'
    for i, (n, frac, col) in enumerate(parts):
        lx, ly = 24 + (i % 2) * 196, 100 + (i // 2) * 26
        s += f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{col}"/>'
        s += t(lx + 18, ly, n, size=13) + mono(lx + 184, ly, f'{frac * 100:.1f}%', size=11, anchor='end')
    return s + '</svg>\n'


def streaks(days, today):
    dates = sorted(days)
    longest, run, run_start, best = 0, 0, None, (None, None)
    for ds in dates:
        if days[ds] > 0:
            if run == 0:
                run_start = ds
            run += 1
            if run > longest:
                longest, best = run, (run_start, ds)
        else:
            run = 0
    # current: ending today, or yesterday if nothing yet today
    cur, d = 0, today
    if days.get(d.isoformat(), 0) == 0:
        d -= dt.timedelta(days=1)
    cur_end = d
    while days.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    cur_start = d + dt.timedelta(days=1)
    return cur, (cur_start, cur_end), longest, best


def fmt(d):
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    return f'{d.day} {d:%b %Y}'


def streak_card(days, today, joined):
    total = sum(days.values())
    cur, (cs, ce), longest, (ls, le) = streaks(days, today)
    s = frame(840, 150, 'Contributions', 'PUBLIC')
    cols = [(140, num(total), 'contributions', f'since {fmt(joined)}', TEXT),
            (420, f'{cur} day' + ('' if cur == 1 else 's'), 'current streak', f'{fmt(cs)} – {fmt(ce)}' if cur else 'none right now', ORANGE),
            (700, f'{longest} day' + ('' if longest == 1 else 's'), 'longest streak', f'{fmt(ls)} – {fmt(le)}' if longest else '–', CYAN)]
    for i, (cx, big, label, note, col) in enumerate(cols):
        s += t(cx, 88, big, size=30, weight=700, anchor='middle', fill=col)
        s += mono(cx, 110, label.upper(), size=10, anchor='middle', ls=2, fill=MUTED)
        s += mono(cx, 128, note, size=10, anchor='middle', fill=MUTED)
        if i:
            s += f'<line x1="{cx - 140}" y1="58" x2="{cx - 140}" y2="132" stroke="{WIRE}"/>'
    return s + '</svg>\n'


def activity_card(days, today):
    # contributions per week for the last 52 weeks, the last week ending today
    end = today
    weeks = []
    for i in range(51, -1, -1):
        we = end - dt.timedelta(days=7 * i)
        weeks.append((we, sum(days.get((we - dt.timedelta(days=k)).isoformat(), 0) for k in range(7))))
    w, h = 840, 230
    x0, x1, y0, y1 = 56, w - 24, 64, h - 44
    top = max(max(v for _, v in weeks), 1)
    # round the axis up to a tidy number
    step = next(s for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000) if top / s <= 4)
    ymax = step * -(-top // step)
    def X(i): return x0 + (x1 - x0) * i / (len(weeks) - 1)
    def Y(v): return y1 - (y1 - y0) * v / ymax
    s = frame(w, h, 'Activity', 'CONTRIBUTIONS PER WEEK · LAST 12 MONTHS')
    for v in range(0, ymax + 1, step):
        s += f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{WIRE}" stroke-width="{1 if v else 1.2}"/>'
        s += mono(x0 - 10, Y(v) + 4, str(v), size=10, anchor='end')
    last_month = None
    for i, (we, _) in enumerate(weeks):
        if we.month != last_month and i > 0:
            s += mono(X(i), y1 + 20, f'{we:%b}', size=10, anchor='middle')
        last_month = we.month
    pts = ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, (_, v) in enumerate(weeks))
    s += (f'<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.28"/>'
          f'<stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient></defs>')
    s += f'<polygon points="{x0},{y1} {pts} {x1},{y1}" fill="url(#area)"/>'
    s += f'<polyline points="{pts}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-linejoin="round"/>'
    # label the busiest week only
    bi = max(range(len(weeks)), key=lambda i: weeks[i][1])
    bx, by = X(bi), Y(weeks[bi][1])
    s += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4.5" fill="{BG}" stroke="{CYAN}" stroke-width="2"/>'
    anchor = 'end' if bx > w - 160 else 'start'
    lx = bx - 10 if anchor == 'end' else bx + 10
    s += mono(lx, max(by - 8, y0 + 4), f'{weeks[bi][1]} in the week to {fmt(weeks[bi][0])}', size=10, fill=TEXT, anchor=anchor)
    return s + '</svg>\n'


def badge(repo):
    """A small pill: stars, and the latest release when there is one."""
    stars = repo['stargazerCount']
    tag = (repo['latestRelease'] or {}).get('tagName')
    count = repo['releases']['totalCount']
    if tag and (tag[0].isdigit() or (tag[0] in 'vV' and tag[1:2].isdigit())):
        rel = tag if tag[0] in 'vV' else 'v' + tag
    elif count:
        rel = f'{count} release' + ('' if count == 1 else 's')
    else:
        rel = None
    cw = 6.6  # Consolas at 11px
    left = f'{stars}'
    lw = 26 + len(left) * cw
    rw = 16 + len(rel) * cw if rel else 0
    w = round(lw + rw)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 20" width="{w}" height="20">'
         f'<title>{stars} star{"" if stars == 1 else "s"}{", latest release " + esc(rel) if rel and rel[0] == "v" else ""}</title>'
         f'<rect x="0.5" y="0.5" width="{w - 1}" height="19" rx="9.5" fill="{BG}" stroke="{EDGE}"/>'
         f'<path d="M12 4.5 l1.8 3.7 4 .6 -2.9 2.8 .7 4 -3.6 -1.9 -3.6 1.9 .7 -4 -2.9 -2.8 4 -.6z" fill="{ORANGE}"/>'
         + mono(22, 14, left, size=11, fill=TEXT))
    if rel:
        s += f'<line x1="{lw:.1f}" y1="4" x2="{lw:.1f}" y2="16" stroke="{EDGE}"/>' + mono(lw + 8, 14, rel, size=11, fill=CYAN)
    return s + '</svg>\n'


def build(repo_dir):
    d, days, today = fetch()
    root = Path(repo_dir)
    (root / 'cards').mkdir(exist_ok=True)
    (root / 'badges').mkdir(exist_ok=True)
    joined = dt.date.fromisoformat(d['createdAt'][:10])
    files = {'cards/stats.svg': stats_card(d, today.year), 'cards/languages.svg': languages_card(d),
             'cards/streak.svg': streak_card(days, today, joined), 'cards/activity.svg': activity_card(days, today)}
    by_name = {r['name']: r for r in d['repositories']['nodes']}
    for name, fname in PROJECTS:
        if name not in by_name:
            raise SystemExit(f'{name} is not among the public repositories')
        files[f'badges/{fname}.svg'] = badge(by_name[name])
    for path, svg in files.items():
        (root / path).write_text(svg, encoding='utf-8', newline='\n')
    print(f'{len(files)} files written')


if __name__ == '__main__':
    build(sys.argv[1])
