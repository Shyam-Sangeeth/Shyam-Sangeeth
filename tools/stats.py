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
from carousel import AMBER, HAIR, MUTED, PANEL, RAISED, SEC, TEXT, USER, esc, icon, led, mono, t  # noqa: E402

# The projects in the README's Projects list, in its order: (repository, badge file name, in progress)
PROJECTS = [('AudioDesk', 'audiodesk', False), ('CastDesk', 'castdesk', False), ('Headroom', 'headroom', False),
            ('KnobHub', 'knobhub', True), ('KnobHub-Apps', 'knobhub-apps', False), ('SensorPanel', 'sensorpanel', False),
            ('Leftovers', 'leftovers', False),
            ('OmniOS', 'omnios', True), ('Edge_5.1_Audio_Netflix', 'netflix-51', False)]
NOT_IN_LANGUAGES = {USER}  # the profile repository's own tools aren't project code
# Extensions in the VS Code stores: (badge file name, store, extension ID, the count each store shows on its page)
STORES = [('headroom-marketplace', 'VS Code Marketplace', 'shyam-sangeeth.headroom-for-claude-code', 'installs'),
          ('headroom-openvsx', 'Open VSX', 'shyam-sangeeth.headroom-for-claude-code', 'downloads')]
# The stores' marks (24 x 24, filled), from Simple Icons: VS Code from version 12, the last one that has it
LOGOS = {'VS Code Marketplace': 'M23.15 2.587L18.21.21a1.494 1.494 0 0 0-1.705.29l-9.46 8.63-4.12-3.128a.999.999 0 0 0-1.276.057L.327 7.261A1 1 0 0 0 '
                                '.326 8.74L3.899 12 .326 15.26a1 1 0 0 0 .001 1.479L1.65 17.94a.999.999 0 0 0 1.276.057l4.12-3.128 9.46 8.63a1.492 '
                                '1.492 0 0 0 1.704.29l4.942-2.377A1.5 1.5 0 0 0 24 20.06V3.939a1.5 1.5 0 0 0-.85-1.352zm-5.146 14.861L10.826 12l7.178'
                                '-5.448v10.896z',
         'Open VSX': 'M3.12 0h8.86l4.421 7.667H7.56Zm3.892 8.685h8.86l-4.42 7.648h-8.86Zm9.976 0 4.42 7.648L16.988 24l-4.42-7.667Z'}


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
                languages(first: 20, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } } } } }''',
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


def store_count(store, ext_id):
    """The installs the Marketplace page shows (not its raw download count, which includes updates), or Open VSX's downloads."""
    if store == 'Open VSX':
        url = 'https://open-vsx.org/api/' + ext_id.replace('.', '/', 1)
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'profile-stats'}), timeout=60) as r:
            return int(json.load(r)['downloadCount'])
    body = json.dumps({'filters': [{'criteria': [{'filterType': 7, 'value': ext_id}]}], 'flags': 0x100}).encode()
    req = urllib.request.Request('https://marketplace.visualstudio.com/_apis/public/gallery/extensionquery', data=body,
                                 headers={'Content-Type': 'application/json', 'Accept': 'application/json;api-version=7.2-preview.1',
                                          'User-Agent': 'profile-stats'})
    with urllib.request.urlopen(req, timeout=60) as r:
        ext = json.load(r)['results'][0]['extensions'][0]
    return int(next(st['value'] for st in ext['statistics'] if st['statisticName'] == 'install'))


# ---------------------------------------------------------------- drawing
def frame(w, h, title, sub=None):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><title>{esc(title)}</title>'
         f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{PANEL}" stroke="{HAIR}"/>')
    s += t(24, 40, title, size=15, weight=500)
    if sub:
        s += mono(w - 24, 40, sub, anchor='end')
    return s


def num(n):
    return f'{n:,}'


def fmt(d):
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    return f'{d.day} {d:%b %Y}'


def streaks(days, today):
    longest, run = 0, 0
    for ds in sorted(days):
        if days[ds] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    cur, d = 0, today
    if days.get(d.isoformat(), 0) == 0:  # nothing yet today: count from yesterday
        d -= dt.timedelta(days=1)
    while days.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    return cur, longest


def days_word(n):
    return f'{n} day' + ('' if n == 1 else 's')


def figures_card(d, days, today):
    """A short table of plain figures; the current streak, which is live, carries the LED."""
    repos = d['repositories']['nodes']
    cur, longest = streaks(days, today)
    joined = dt.date.fromisoformat(d['createdAt'][:10])
    rows = [('Public repositories', num(d['repositories']['totalCount'])), ('Releases', num(sum(r['releases']['totalCount'] for r in repos))),
            (f'Commits in {today.year}', num(d['thisYear']['totalCommitContributions'])),
            (f'Contributions in {today.year}', num(d['thisYear']['contributionCalendar']['totalContributions'])),
            ('All contributions', num(sum(days.values()))), ('On GitHub since', f'{joined:%b %Y}'),
            ('Current streak', days_word(cur)), ('Longest streak', days_word(longest)),
            ('Issues', num(d['issues']['totalCount'])), ('Pull requests', num(d['pullRequests']['totalCount']))]
    w, h = 520, 288
    s = frame(w, h, 'GitHub', 'public activity')
    for i, (label, value) in enumerate(rows):
        col, row = i % 2, i // 2
        x, y = 24 + col * 248, 84 + row * 44
        s += t(x, y, label, size=13, fill=SEC)
        s += t(x + 224, y, value, size=16, weight=500, anchor='end', extra=' font-variant-numeric="tabular-nums"')
        if label == 'Current streak' and cur:
            s += led(x + 224 - len(value) * 8.6 - 12, y - 5)
        if row < 4:
            s += f'<line x1="{x}" y1="{y + 18}" x2="{x + 224}" y2="{y + 18}" stroke="{HAIR}"/>'
    return s + '</svg>\n'


def languages_card(d):
    """A ranked list with thin bars; each project counts the same, so one large repository can't take over."""
    total = {}
    for r in d['repositories']['nodes']:
        if r['name'] in NOT_IN_LANGUAGES:
            continue
        edges = r['languages']['edges']
        size = sum(e['size'] for e in edges) or 1
        for e in edges:
            n = e['node']['name']
            total[n] = total.get(n, 0) + e['size'] / size
    allsize = sum(total.values()) or 1
    ranked = sorted(total.items(), key=lambda kv: -kv[1])[:6]
    w, h = 312, 288
    s = frame(w, h, 'Languages', 'per project')
    top = ranked[0][1] / allsize if ranked else 1
    for i, (n, v) in enumerate(ranked):
        frac = v / allsize
        y = 80 + i * 32
        s += t(24, y, n, size=13) + mono(w - 24, y, f'{frac * 100:.1f}%', fill=SEC, anchor='end')
        bw = (w - 48) * frac / top
        s += f'<rect x="24" y="{y + 8}" width="{w - 48}" height="3" rx="1.5" fill="{RAISED}"/>'
        s += f'<rect x="24" y="{y + 8}" width="{max(bw, 2):.1f}" height="3" rx="1.5" fill="{AMBER if i == 0 else MUTED}"/>'
    return s + '</svg>\n'


def activity_card(days, today):
    """The main chart: contributions per week for the last 52 weeks, the last week ending today."""
    weeks = []
    for i in range(51, -1, -1):
        we = today - dt.timedelta(days=7 * i)
        weeks.append((we, sum(days.get((we - dt.timedelta(days=k)).isoformat(), 0) for k in range(7))))
    w, h = 840, 300
    x0, x1, y0, y1 = 56, w - 24, 72, h - 48
    top = max(max(v for _, v in weeks), 1)
    step = next(s for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000) if top / s <= 4)
    ymax = step * -(-top // step)

    def X(i):
        return x0 + (x1 - x0) * i / (len(weeks) - 1)

    def Y(v):
        return y1 - (y1 - y0) * v / ymax
    total = sum(v for _, v in weeks)
    s = frame(w, h, 'Activity', f'{num(total)} contributions in the last 12 months, per week')
    for v in range(0, ymax + 1, step):
        s += f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{HAIR}"/>'
        s += mono(x0 - 12, Y(v) + 4, str(v), anchor='end')
    last_month = None
    for i, (we, _) in enumerate(weeks):
        if we.month != last_month and i > 0:
            s += mono(X(i), y1 + 24, f'{we:%b}', anchor='middle')
        last_month = we.month
    pts = ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, (_, v) in enumerate(weeks))
    s += f'<polygon points="{x0},{y1} {pts} {x1},{y1}" fill="{AMBER}" fill-opacity="0.08"/>'
    s += f'<polyline points="{pts}" fill="none" stroke="{AMBER}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
    bi = max(range(len(weeks)), key=lambda i: weeks[i][1])
    bx, by = X(bi), Y(weeks[bi][1])
    s += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4" fill="{PANEL}" stroke="{AMBER}" stroke-width="2"/>'
    anchor = 'end' if bx > w - 200 else 'start'
    lx = bx - 12 if anchor == 'end' else bx + 12
    s += mono(lx, max(by + 4, y0 + 4), f'{weeks[bi][1]} in the week to {fmt(weeks[bi][0])}', fill=TEXT, anchor=anchor)
    return s + '</svg>\n'


def badge(repo, wip):
    """A small tag: stars, the latest release when there is one, and the LED when the project is in progress."""
    stars = repo['stargazerCount']
    tag = (repo['latestRelease'] or {}).get('tagName')
    count = repo['releases']['totalCount']
    if tag and (tag[0].isdigit() or (tag[0] in 'vV' and tag[1:2].isdigit())):
        rel = tag if tag[0] in 'vV' else 'v' + tag
    elif count:
        rel = f'{count} release' + ('' if count == 1 else 's')
    else:
        rel = None
    cw = 7.2  # Cascadia Mono / Consolas at 12px
    parts = [(28 + len(str(stars)) * cw, lambda x: icon('star', x + 8, 4, 12, MUTED) + mono(x + 24, 14, str(stars), fill=TEXT))]
    if rel:
        parts.append((16 + len(rel) * cw, lambda x: mono(x + 8, 14, rel, fill=SEC)))
    if wip:
        parts.append((28 + len('in progress') * cw, lambda x: led(x + 12, 10, 3) + mono(x + 20, 14, 'in progress', fill=SEC)))
    w = round(sum(p[0] for p in parts))
    alt = (f'{stars} star' + ('' if stars == 1 else 's') + (f', latest release {rel}' if rel and rel[0] == 'v' else '')
           + (', in progress' if wip else ''))
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 20" width="{w}" height="20"><title>{esc(alt)}</title>'
         f'<rect x="0.5" y="0.5" width="{w - 1}" height="19" rx="6" fill="{PANEL}" stroke="{HAIR}"/>')
    x = 0
    for i, (pw, draw) in enumerate(parts):
        if i:
            s += f'<line x1="{x:.1f}" y1="5" x2="{x:.1f}" y2="15" stroke="{HAIR}"/>'
        s += draw(x)
        x += pw
    return s + '</svg>\n'


def store_badge(store, count, word):
    """A small tag in the same style: the download icon and the count, then the store's mark (its name is in the title)."""
    cw = 7.2
    figure = f'{num(count)} {word[:-1] if count == 1 else word}'
    parts = [(28 + len(figure) * cw, lambda x: icon('download', x + 8, 4, 12, MUTED) + mono(x + 24, 14, figure, fill=TEXT)),
             (28, lambda x: f'<path transform="translate({x + 8:.1f} 4) scale(0.5)" fill="{SEC}" d="{LOGOS[store]}"/>')]
    w = round(sum(p[0] for p in parts))
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 20" width="{w}" height="20"><title>{esc(figure + " on " + store)}</title>'
         f'<rect x="0.5" y="0.5" width="{w - 1}" height="19" rx="6" fill="{PANEL}" stroke="{HAIR}"/>')
    x = 0
    for i, (pw, draw) in enumerate(parts):
        if i:
            s += f'<line x1="{x:.1f}" y1="5" x2="{x:.1f}" y2="15" stroke="{HAIR}"/>'
        s += draw(x)
        x += pw
    return s + '</svg>\n'


def build(repo_dir):
    d, days, today = fetch()
    root = Path(repo_dir)
    (root / 'cards').mkdir(exist_ok=True)
    (root / 'badges').mkdir(exist_ok=True)
    files = {'cards/figures.svg': figures_card(d, days, today), 'cards/languages.svg': languages_card(d),
             'cards/activity.svg': activity_card(days, today)}
    by_name = {r['name']: r for r in d['repositories']['nodes']}
    for name, fname, wip in PROJECTS:
        if name not in by_name:
            raise SystemExit(f'{name} is not among the public repositories')
        files[f'badges/{fname}.svg'] = badge(by_name[name], wip)
    for fname, store, ext_id, word in STORES:
        try:
            files[f'badges/{fname}.svg'] = store_badge(store, store_count(store, ext_id), word)
        except Exception as e:  # a store being down shouldn't stop the rest: keep its last badge
            print(f'{store}: {e}; keeping badges/{fname}.svg')
    for path, svg in files.items():
        (root / path).write_text(svg, encoding='utf-8', newline='\n')
    print(f'{len(files)} files written')


if __name__ == '__main__':
    build(sys.argv[1])
