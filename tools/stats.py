"""Builds the GitHub stats cards (cards/*.svg) and the project badges (badges/*.svg) in the banner's style, and puts the
count badges (downloads, installs, users) in the README.

Usage: python tools/stats.py .   (run from the repo folder; needs GITHUB_TOKEN, since GitHub's GraphQL API needs a token)
The hourly workflow runs it with the workflow's own token, which sees public activity only.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from carousel import AMBER, HAIR, MUTED, PANEL, RAISED, SEC, STATS, TEXT, USER, esc, icon, led, mono, t  # noqa: E402

# The projects: (repository, badge file name, in progress). The README, tiles and banner show them by stars (see sort_projects).
PROJECTS = [('AudioDesk', 'audiodesk', False), ('CastDesk', 'castdesk', False), ('Headroom', 'headroom', False),
            ('KnobHub', 'knobhub', True), ('KnobHub-Apps', 'knobhub-apps', False), ('SensorPanel', 'sensorpanel', False),
            ('Leftovers', 'leftovers', False),
            ('OmniOS', 'omnios', True), ('Netflix-5.1-Surround', 'netflix-51', False),
            ('WaterTankSensor', 'water-tank', False), ('LPGSensorStand', 'lpg-stand', True)]
# How the banner's alt text names a project, where that isn't its repository name
ALT_NAMES = {'KnobHub': 'Knob Hub', 'KnobHub-Apps': 'Knob Hub Apps', 'Netflix-5.1-Surround': 'Netflix 5.1 Surround',
             'WaterTankSensor': 'Water Tank Sensor', 'LPGSensorStand': 'LPG Sensor Stand'}
NOT_IN_LANGUAGES = {USER}  # the profile repository's own tools aren't project code
# Count badges after each project's stars badge: its GitHub release downloads, then these stores. A count of 0 is left
# out. Each store: (store, extension ID, the word for the count its page shows, its page)
STORES = {'headroom': [('VS Code Marketplace', 'shyam-sangeeth.headroom-for-claude-code', 'installs',
                        'https://marketplace.visualstudio.com/items?itemName=shyam-sangeeth.headroom-for-claude-code'),
                       ('Open VSX', 'shyam-sangeeth.headroom-for-claude-code', 'downloads',
                        'https://open-vsx.org/extension/shyam-sangeeth/headroom-for-claude-code')],
          'netflix-51': [('Edge Add-ons', 'binkliomfaficonojepgobcoekpfapnj', 'users',
                          'https://microsoftedge.microsoft.com/addons/detail/51-surround-for-netflix/binkliomfaficonojepgobcoekpfapnj'),
                         ('Chrome Web Store', 'cllnkgdfinglhhajmjnjohpinioklfde', 'users',
                          'https://chromewebstore.google.com/detail/51-surround-for-netflix/cllnkgdfinglhhajmjnjohpinioklfde')]}
SLUGS = {'GitHub': 'github', 'VS Code Marketplace': 'marketplace', 'Open VSX': 'openvsx', 'Edge Add-ons': 'edge',
         'Chrome Web Store': 'chrome'}
TOOLTIPS = {'GitHub': 'Downloads of all GitHub releases', 'VS Code Marketplace': 'Installs on the VS Code Marketplace',
            'Open VSX': 'Downloads on Open VSX', 'Edge Add-ons': 'Users on Microsoft Edge Add-ons',
            'Chrome Web Store': 'Users on the Chrome Web Store'}
# The stores' marks (24 x 24, filled), from Simple Icons: VS Code from version 12, the last one that has it
LOGOS = {'VS Code Marketplace': 'M23.15 2.587L18.21.21a1.494 1.494 0 0 0-1.705.29l-9.46 8.63-4.12-3.128a.999.999 0 0 0-1.276.057L.327 7.261A1 1 0 0 0 '
                                '.326 8.74L3.899 12 .326 15.26a1 1 0 0 0 .001 1.479L1.65 17.94a.999.999 0 0 0 1.276.057l4.12-3.128 9.46 8.63a1.492 '
                                '1.492 0 0 0 1.704.29l4.942-2.377A1.5 1.5 0 0 0 24 20.06V3.939a1.5 1.5 0 0 0-.85-1.352zm-5.146 14.861L10.826 12l7.178'
                                '-5.448v10.896z',
         'GitHub': 'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724'
                   '-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 '
                   '1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22'
                   '-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285'
                   '-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 '
                   '2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12',
         'Edge Add-ons': 'M21.86 17.86q.14 0 .25.12.1.13.1.25t-.11.33l-.32.46-.43.53-.44.5q-.21.25-.38.42l-.22.23q-.58.53-1.34 1.04-.76.51-1.6.9'
                         '1-.86.4-1.74.64t-1.67.24q-.9 0-1.69-.28-.8-.28-1.48-.78-.68-.5-1.22-1.17-.53-.66-.92-1.44-.38-.77-.58-1.6-.2-.83-.2-1.'
                         '67 0-1 .32-1.96.33-.97.87-1.8.14.95.55 1.77.41.82 1.02 1.5.6.68 1.38 1.21.78.54 1.64.9.86.36 1.77.56.92.2 1.8.2 1.12 0'
                         ' 2.18-.24 1.06-.23 2.06-.72l.2-.1.2-.05zm-15.5-1.27q0 1.1.27 2.15.27 1.06.78 2.03.51.96 1.24 1.77.74.82 1.66 1.4-1.47-'
                         '.2-2.8-.74-1.33-.55-2.48-1.37-1.15-.83-2.08-1.9-.92-1.07-1.58-2.33T.36 14.94Q0 13.54 0 12.06q0-.81.32-1.49.31-.68.83-1'
                         '.23.53-.55 1.2-.96.66-.4 1.35-.66.74-.27 1.5-.39.78-.12 1.55-.12.7 0 1.42.1.72.12 1.4.35.68.23 1.32.57.63.35 1.16.83-.'
                         '35 0-.7.07-.33.07-.65.23v-.02q-.63.28-1.2.74-.57.46-1.05 1.04-.48.58-.87 1.26-.38.67-.65 1.39-.27.71-.42 1.44-.15.72-.'
                         '15 1.38zM11.96.06q1.7 0 3.33.39 1.63.38 3.07 1.15 1.43.77 2.62 1.93 1.18 1.16 1.98 2.7.49.94.76 1.96.28 1 .28 2.08 0 .'
                         '89-.23 1.7-.24.8-.69 1.48-.45.68-1.1 1.22-.64.53-1.45.88-.54.24-1.11.36-.58.13-1.16.13-.42 0-.97-.03-.54-.03-1.1-.12-.'
                         '55-.1-1.05-.28-.5-.19-.84-.5-.12-.09-.23-.24-.1-.16-.1-.33 0-.15.16-.35.16-.2.35-.5.2-.28.36-.68.16-.4.16-.95 0-1.06-.'
                         '4-1.96-.4-.91-1.06-1.64-.66-.74-1.52-1.28-.86-.55-1.79-.89-.84-.3-1.72-.44-.87-.14-1.76-.14-1.55 0-3.06.45T.94 7.55q.7'
                         '1-1.74 1.81-3.13 1.1-1.38 2.52-2.35Q6.68 1.1 8.37.58q1.7-.52 3.58-.52Z',
         'Open VSX': 'M3.12 0h8.86l4.421 7.667H7.56Zm3.892 8.685h8.86l-4.42 7.648h-8.86Zm9.976 0 4.42 7.648L16.988 24l-4.42-7.667Z',
         'Chrome Web Store': ('M12 0C8.21 0 4.831 1.757 2.632 4.501l3.953 6.848A5.454 5.454 0 0 1 12 6.545h10.691A12 12 0 0 0 12 0zM1.931 5.4'
                              '7A11.943 11.943 0 0 0 0 12c0 6.012 4.42 10.991 10.189 11.864l3.953-6.847a5.45 5.45 0 0 1-6.865-2.29zm13.342 2.'
                              '166a5.446 5.446 0 0 1 1.45 7.09l.002.001h-.002l-5.344 9.257c.206.01.413.016.621.016 6.627 0 12-5.373 12-12 0-1'
                              '.54-.29-3.011-.818-4.364zM12 16.364a4.364 4.364 0 1 1 0-8.728 4.364 4.364 0 0 1 0 8.728Z')}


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


def store_count(store, ext_id):
    """The downloads of every file in a repository's GitHub releases, the installs the Marketplace page shows (not its raw
    download count, which includes updates), Open VSX's downloads, or the users the Edge Add-ons or Chrome Web Store page
    shows. The Chrome Web Store has no API: its page embeds the listing's data, with the user count at [0][14], which stays
    empty until the store publishes a count for a new listing (counted as 0, so the badge is left out)."""
    if store == 'Chrome Web Store':
        with urllib.request.urlopen(urllib.request.Request('https://chromewebstore.google.com/detail/' + ext_id,
                                                           headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r:
            page = r.read().decode('utf-8')
        data = re.search(r"AF_initDataCallback\(\{key: 'ds:0'.*?data:(\[.*?\]), sideChannel", page, re.S)
        if not data:
            raise ValueError('no listing data on the page')
        return int(json.loads(data.group(1))[0][14] or 0)
    if store == 'Edge Add-ons':
        url = 'https://microsoftedge.microsoft.com/addons/getproductdetailsbycrxid/' + ext_id
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'profile-stats'}), timeout=60) as r:
            return int(json.load(r)['activeInstallCount'])
    if store == 'GitHub':
        total, page = 0, 1
        while True:
            url = f'https://api.github.com/repos/{USER}/{ext_id}/releases?per_page=100&page={page}'
            headers = {'User-Agent': 'profile-stats', 'Accept': 'application/vnd.github+json'}
            if os.environ.get('GITHUB_TOKEN'):
                headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                releases = json.load(r)
            total += sum(a['download_count'] for rel in releases for a in rel['assets'])
            if len(releases) < 100:
                return total
            page += 1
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


def luminance(hex_color):
    def channel(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(hex_color[i:i + 2]) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def visible(hex_color, bg=PANEL, ratio=3.0):
    """GitHub's colour for a language, lightened towards white only as far as it needs to stand out from the card
    (3:1, the contrast for graphics): PowerShell's navy and C's grey would vanish otherwise."""
    rgb = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    for k in range(21):
        mixed = '#' + ''.join(f'{round(c + (255 - c) * k / 20):02x}' for c in rgb)
        if (luminance(mixed) + 0.05) / (luminance(bg) + 0.05) >= ratio:
            return mixed
    return '#ffffff'


def languages_card(d):
    """A ranked list with thin bars in each language's GitHub colour; each project counts the same, so one large
    repository can't take over."""
    total = {}
    colors = {}
    for r in d['repositories']['nodes']:
        if r['name'] in NOT_IN_LANGUAGES:
            continue
        edges = r['languages']['edges']
        size = sum(e['size'] for e in edges) or 1
        for e in edges:
            n = e['node']['name']
            total[n] = total.get(n, 0) + e['size'] / size
            colors[n] = e['node'].get('color')
    allsize = sum(total.values()) or 1
    ranked = sorted(total.items(), key=lambda kv: -kv[1])[:6]
    w, h = 312, 288
    s = frame(w, h, 'Languages', 'per project')
    top = ranked[0][1] / allsize if ranked else 1
    for i, (n, v) in enumerate(ranked):
        frac = v / allsize
        y = 80 + i * 32
        color = visible(colors[n]) if colors.get(n) else MUTED  # a language without a GitHub colour stays grey
        s += f'<circle cx="28" cy="{y - 4.5}" r="4" fill="{color}"/>'
        s += t(40, y, n, size=13) + mono(w - 24, y, f'{frac * 100:.1f}%', fill=SEC, anchor='end')
        bw = (w - 48) * frac / top
        s += f'<rect x="24" y="{y + 8}" width="{w - 48}" height="3" rx="1.5" fill="{RAISED}"/>'
        s += f'<rect x="24" y="{y + 8}" width="{max(bw, 2):.1f}" height="3" rx="1.5" fill="{color}"/>'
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
    """A small tag in the same style: the download icon (people, for users) and the bare count, then the store's mark. The
    word and the store's name are in the title."""
    cw = 7.2
    figure = f'{num(count)} {word[:-1] if count == 1 else word}'
    parts = [(32 + len(num(count)) * cw, lambda x: icon('users' if word == 'users' else 'download', x + 8, 4, 12, MUTED) + mono(x + 24, 14, num(count), fill=TEXT)),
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
    for path, svg in files.items():
        (root / path).write_text(svg, encoding='utf-8', newline='\n')
    print(f'{len(files)} files written')
    totals = count_badges(root)
    sort_projects(root, {name: by_name[name]['stargazerCount'] for name, _, _ in PROJECTS}, totals)


def count_badges(root):
    """Writes each project's count badges and puts them in the README between its markers, leaving out counts of 0.
    When a count can't be fetched, the last badge stays. Returns each project's counts added up."""
    readme = (root / 'README.md').read_text(encoding='utf-8')
    totals = {}
    for name, fname, _ in PROJECTS:
        sources = [('GitHub', name, 'downloads', f'https://github.com/{USER}/{name}/releases')] + STORES.get(fname, [])
        tags = []
        totals[name] = 0
        for store, ext_id, word, page in sources:
            path = root / f'badges/{fname}-{SLUGS[store]}.svg'
            try:
                n = store_count(store, ext_id)
            except Exception as e:  # a store being down shouldn't stop the rest
                print(f'{name} on {store}: {e}; keeping {path.name}')
                n = None
                if path.exists():  # its last count still counts towards the order
                    totals[name] += int(re.search(r'<title>([\d,]+)', path.read_text(encoding='utf-8')).group(1).replace(',', ''))
            if n == 0:
                path.unlink(missing_ok=True)
                continue
            if n:
                totals[name] += n
                path.write_text(store_badge(store, n, word), encoding='utf-8', newline='\n')
            if path.exists():
                tip = TOOLTIPS[store]
                tags.append(f' <a href="{page}"><img src="badges/{path.name}" height="20" align="top" alt="{tip}" title="{tip}"></a>')
        marker = re.compile(f'(<!-- counts:{re.escape(fname)} -->).*?(<!-- /counts -->)')
        if not marker.search(readme):
            raise SystemExit(f'README.md has no <!-- counts:{fname} --> marker')
        readme = marker.sub(lambda m: m.group(1) + ''.join(tags) + m.group(2), readme)
    (root / 'README.md').write_text(readme, encoding='utf-8', newline='\n')
    return totals


def sort_projects(root, stars, totals):
    """Most stars first, then most downloads, installs and users added up, then the order of PROJECTS. Saves the order
    in tools/stats.json for carousel.py (banner cards and slides), and puts the README's tiles, Projects list and banner
    alt text in it."""
    names = [name for name, _, _ in PROJECTS]
    order = sorted(names, key=lambda n: (-stars[n], -totals[n], names.index(n)))
    stats_file = root / STATS
    saved = json.loads(stats_file.read_text(encoding='utf-8')) if stats_file.exists() else {}
    stats_file.write_text(json.dumps({**saved, 'order': order}, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('order: ' + ', '.join(f'{n} ({stars[n]}, {totals[n]})' for n in order))

    readme = (root / 'README.md').read_text(encoding='utf-8')
    rank = {n: i for i, n in enumerate(order)}

    def by_order(items, what):
        repos = [repo for repo, _ in items]
        if sorted(repos) != sorted(names):
            raise SystemExit(f'README.md: the {what} are {repos}, not the projects in PROJECTS')
        return [text for _, text in sorted(items, key=lambda it: rank[it[0]])]

    # the tiles under the banner, three to a row
    tile = re.compile(f'<a href="https://github.com/{USER}/([^"]+)"><img src="tiles/[^>]*></a>')
    m = re.search(r'(<p align="center">\n)(.*?)(\n</p>)', readme, re.S)
    tiles = by_order([(t.group(1), t.group(0)) for t in tile.finditer(m.group(2))], 'tiles')
    rows = '<br>\n'.join(' '.join(tiles[i:i + 3]) for i in range(0, len(tiles), 3))
    readme = readme[:m.start(2)] + rows + readme[m.end(2):]

    # the Projects list: one block (title line and description) per project
    start = readme.index('## Projects\n') + len('## Projects\n')
    end = readme.index('\n## ', start)
    blocks = readme[start:end].strip('\n').split('\n\n')
    title = re.compile(rf'\*\*\[[^\]]+\]\(https://github.com/{USER}/([^)]+)\)\*\*')
    keyed = []
    for b in blocks:
        t = title.match(b)
        if not t:
            raise SystemExit(f'README.md: a block in Projects has no project title: {b[:60]}')
        keyed.append((t.group(1), b))
    readme = readme[:start] + '\n' + '\n\n'.join(by_order(keyed, 'Projects blocks')) + '\n' + readme[end:]

    # the banner's alt text names the slides in order
    alt = ', '.join(ALT_NAMES.get(n, n) for n in order[:-1]) + ' and ' + ALT_NAMES.get(order[-1], order[-1])
    readme = re.sub(r'(a slide for each project \()[^)]*(\))', lambda a: a.group(1) + alt + a.group(2), readme, count=1)
    (root / 'README.md').write_text(readme, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    build(sys.argv[1])
