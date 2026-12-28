"""Builds projects-carousel.svg (the banner, then one animated diagram per project, sliding like a carousel)
and tiles/*.svg (a small link tile per project, for the row under the carousel).

Usage: python tools/carousel.py . [--stats] [--slides-to <dir>]   (run from the repo folder)
--stats fetches the follower and star counts into tools/stats.json first; without it the saved counts are used.
The projects (banner cards, slides and tiles) follow the order stats.py saved in tools/stats.json: most stars first.
--slides-to also writes each slide alone (slide-N.svg) for checking the layout.

Style: graphite panels, three text tones, one amber accent. Amber marks the main signal in a diagram and,
as a small "power LED" dot, things that are live or in progress. Line icons are from Lucide (ISC licence).
"""
import json
import math
import re
import sys
from pathlib import Path

W, H = 1000, 435
HOLD, MOVE = 5.3, 0.7  # seconds a slide stays, seconds the move takes

F = 'Segoe UI Variable Text, Segoe UI, -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif'
M = 'Cascadia Mono, Consolas, SF Mono, Menlo, monospace'
# graphite ramp
DEEP, PANEL, CARD, RAISED, HAIR = '#0f0f10', '#141415', '#19191b', '#232325', '#2c2c2f'
TEXT, SEC, MUTED = '#ededed', '#a1a1a6', '#85858b'
AMBER, GREEN, RED = '#f5a524', '#4cc38a', '#e5484d'
USER = 'Shyam-Sangeeth'
STATS = 'tools/stats.json'

# Lucide icons, 24-unit paths
ICONS = {
    'audio': ['M2 10v3', 'M6 6v11', 'M10 3v18', 'M14 8v7', 'M18 5v13', 'M22 10v3'],
    'cast': ['M2 8V6a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-6', 'M2 12a9 9 0 0 1 8 8', 'M2 16a5 5 0 0 1 4 4', 'M2 20h.01'],
    'gauge': ['m12 14 4-4', 'M3.34 19a10 10 0 1 1 17.32 0'],
    'knob': ['M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18', 'M12 12V7'],
    'grid': ['M4 3h6a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z',
             'M14 3h6a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1h-6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z',
             'M14 13h6a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1h-6a1 1 0 0 1-1-1v-6a1 1 0 0 1 1-1z',
             'M4 13h6a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-6a1 1 0 0 1 1-1z'],
    'activity': ['M22 12h-4l-3 9L9 3l-3 9H2'],
    'gamepad': ['M6 11h4', 'M8 9v4', 'M15 12h.01', 'M18 10h.01',
                'M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1'
                'l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258'
                '-.007-.05-.011-.1-.017-.151A4 4 0 0 0 17.32 5z'],
    'speaker': ['M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z', 'M12 10a4 4 0 1 0 0 8a4 4 0 1 0 0-8',
                'M12 6h.01'],
    'arrow': ['M7 7h10v10', 'M7 17 17 7'],
    'users': ['M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2', 'M9 3a4 4 0 1 0 0 8a4 4 0 1 0 0-8', 'M22 21v-2a4 4 0 0 0-3-3.87',
              'M16 3.13a4 4 0 0 1 0 7.75'],
    'download': ['M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4', 'm7 10 5 5 5-5', 'M12 15V3'],
    'terminal': ['m4 17 6-6-6-6', 'M12 19h8'],
    'windows': ['M3 3h8v8H3z', 'M13 3h8v8h-8z', 'M3 13h8v8H3z', 'M13 13h8v8h-8z'],
    'check': ['M20 6 9 17l-5-5'],
    'star': ['M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01z'],
    'file': ['M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z', 'M14 2v4a2 2 0 0 0 2 2h4'],
    'folder': ['M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z'],
    'trash': ['M3 6h18', 'M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6', 'M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2'],
    'flame': ['M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0'
              'c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z'],
    'droplet': ['M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z'],
    'puzzle': ['M15.39 4.39a1 1 0 0 0 1.68-.474 2.5 2.5 0 1 1 3.014 3.015 1 1 0 0 0-.474 1.68l1.683 1.682a2.414 2.414 0 0 1 0 3.414'
               'L19.61 15.39a1 1 0 0 1-1.68-.474 2.5 2.5 0 1 0-3.014 3.015 1 1 0 0 1 .474 1.68l-1.683 1.682a2.414 2.414 0 0 1-3.414 0'
               'L8.61 19.61a1 1 0 0 0-1.68.474 2.5 2.5 0 1 1-3.014-3.015 1 1 0 0 0 .474-1.68l-1.683-1.682a2.414 2.414 0 0 1 0-3.414'
               'L4.39 8.61a1 1 0 0 1 1.68.474 2.5 2.5 0 1 0 3.014-3.015 1 1 0 0 1-.474-1.68l1.683-1.682a2.414 2.414 0 0 1 3.414 0z'],
}

# The projects: (name, repository, icon, one line). Shown in the order saved in tools/stats.json; this order is the fallback.
PROJECTS = [('AudioDesk', 'AudioDesk', 'audio', 'Sonar helper'), ('CastDesk', 'CastDesk', 'cast', 'YouTube to your PC'),
            ('Headroom', 'Headroom', 'gauge', 'Claude Code usage'), ('Knob Hub', 'KnobHub', 'knob', 'ESP32-S3 PC knob'),
            ('Knob Hub Apps', 'KnobHub-Apps', 'grid', 'Apps for the knob'), ('SensorPanel', 'SensorPanel', 'activity', 'PC sensor screens'),
            ('Leftovers', 'Leftovers', 'folder', 'Old app folders'),
            ('OmniOS', 'OmniOS', 'gamepad', 'Arch gaming OS'), ('5.1 Surround', 'Netflix-5.1-Surround', 'speaker', 'Edge and Chrome'),
            ('Water Tank Sensor', 'WaterTankSensor', 'droplet', 'Level and pump'), ('LPG Sensor Stand', 'LPGSensorStand', 'flame', 'Gas left at home')]
TILE_FILES = ['audiodesk', 'castdesk', 'headroom', 'knobhub', 'knobhub-apps', 'sensorpanel', 'leftovers', 'omnios', 'netflix-51', 'water-tank',
              'lpg-stand']
WIP = {'KnobHub', 'OmniOS', 'LPGSensorStand'}  # in progress: the LED on their banner cards (stats.py's PROJECTS says the same for the badges)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def t(x, y, s, size=14, fill=TEXT, weight=None, anchor=None, font=F, ls=None, extra=''):
    a = f' font-weight="{weight}"' if weight else ''
    a += f' text-anchor="{anchor}"' if anchor else ''
    a += f' letter-spacing="{ls}"' if ls else ''
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}"{a}{extra}>{esc(s)}</text>'


def mono(x, y, s, size=12, fill=MUTED, **k):
    return t(x, y, s, size=size, fill=fill, font=M, **k)


def card(x, y, w, h, rx=12, fill=CARD, stroke=HAIR, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"{extra}/>'


def icon(name, x, y, size=18, color=SEC):
    k = size / 24
    paths = ''.join(f'<path d="{d}"/>' for d in ICONS[name])
    return (f'<g transform="translate({x} {y}) scale({k:.4f})" fill="none" stroke="{color}" stroke-width="{1.5 / k:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round">{paths}</g>')


def led(x, y, r=4):
    """The signature: a small amber power LED for things that are live or in progress."""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{AMBER}"/>'


def wire(d, dur=2.4, begin=0.0, color=AMBER, base=True):
    """A connection with a signal running along it."""
    out = f'<path d="{d}" fill="none" stroke="{HAIR}" stroke-width="1.5"/>' if base else ''
    return out + (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" pathLength="100" '
                  f'stroke-dasharray="6 94"><animate attributeName="stroke-dashoffset" from="100" to="0" dur="{dur}s" '
                  f'begin="{begin}s" repeatCount="indefinite"/></path>')


def blink(period, on_from, on_to, fade=0.04):
    """opacity animation: visible between fractions on_from..on_to of the period, hidden otherwise."""
    a, b = on_from, on_to
    if a <= 0:
        vals, keys = '1;1;0;0', f'0;{b - fade:.3f};{b:.3f};1'
    elif b >= 1:
        vals, keys = '0;0;1;1', f'0;{a:.3f};{a + fade:.3f};1'
    else:
        vals, keys = '0;0;1;1;0;0', f'0;{a:.3f};{a + fade:.3f};{b - fade:.3f};{b:.3f};1'
    return f'<animate attributeName="opacity" values="{vals}" keyTimes="{keys}" dur="{period}s" repeatCount="indefinite"/>'


def header(title, tech, line, wip=False):
    s = t(48, 64, title, size=28, weight=500)
    s += mono(48, 92, tech)
    if wip:
        x = 48 + len(tech) * 7.2 + 20
        s += led(x, 88) + mono(x + 12, 92, 'In progress', fill=SEC)
    s += t(48, 120, line, size=15, fill=SEC)
    return s


def frame():
    return f'<rect width="{W}" height="{H}" fill="{PANEL}"/>'


def title_in(x, y, s, size=14):
    return t(x, y, s, size=size, weight=500)


# ---------------------------------------------------------------- AudioDesk
def audiodesk():
    s = header('AudioDesk', 'C# · WPF · Windows',
               'For each Sonar channel, choose: through Sonar for its EQ and effects, or straight to your device, lossless')
    rows = [('Game', 216), ('Media', 280), ('Aux', 344)]
    for name, cy in rows:
        s += card(48, cy - 24, 152, 48, rx=8)
        s += title_in(64, cy - 3, name) + mono(64, cy + 13, 'channel')
    s += wire('M200 216 H296', 2.0, 0)
    s += wire('M200 280 H296', 2.0, -0.7, GREEN)
    s += f'<path d="M200 344 H296" fill="none" stroke="{HAIR}" stroke-width="1.5"/>'
    s += f'<g>{blink(6, 0, 0.5)}{wire("M200 344 H296", 2.0, -1.3, AMBER, base=False)}</g>'
    s += f'<g opacity="0">{blink(6, 0.5, 1)}{wire("M200 344 H296", 2.0, -1.3, GREEN, base=False)}</g>'
    s += card(296, 144, 224, 248)
    s += title_in(312, 172, 'AudioDesk')

    def tag(cy, label, color):
        return (f'<rect x="420" y="{cy - 12}" width="84" height="24" rx="6" fill="{DEEP}" stroke="{color}"/>'
                + mono(462, cy + 4, label, fill=color, anchor='middle'))
    for name, cy in rows:
        s += t(312, cy + 5, name, size=14, fill=SEC)
    s += tag(216, 'Sonar', AMBER) + tag(280, 'Direct', GREEN)
    s += f'<g>{blink(6, 0, 0.5)}{tag(344, "Sonar", AMBER)}</g><g opacity="0">{blink(6, 0.5, 1)}{tag(344, "Direct", GREEN)}</g>'
    s += mono(312, 380, 'per channel or all at once')
    s += card(600, 160, 168, 64)
    s += title_in(616, 186, 'SteelSeries Sonar') + mono(616, 208, 'EQ and effects')
    s += card(824, 248, 128, 88)
    s += title_in(840, 276, 'Your device') + mono(840, 296, 'DAC, headset') + mono(840, 314, 'or speakers')
    s += wire('M520 204 H560 V192 H600', 2.2, -0.4)
    s += wire('M768 192 H796 V268 H824', 2.2, -1.2)
    s += mono(600, 248, "at Sonar's format")
    s += wire('M520 304 H824', 2.6, -0.9, GREEN)
    s += mono(548, 328, "lossless, at the device's full format")
    return s


# ---------------------------------------------------------------- CastDesk
def castdesk():
    s = header('CastDesk', 'C# · WinForms · WebView2',
               "Your phone's YouTube app finds the PC in its Cast menu like a smart TV, and the video plays on the PC")
    s += card(64, 152, 112, 216, rx=20)
    s += f'<rect x="76" y="168" width="88" height="168" rx="8" fill="{DEEP}"/>'
    s += f'<rect x="84" y="176" width="72" height="44" rx="4" fill="{RAISED}"/><path d="M114 189 L128 198 L114 207Z" fill="{SEC}"/>'
    for i, w in enumerate((60, 44, 52)):
        s += f'<rect x="84" y="{232 + i * 12}" width="{w}" height="4" rx="2" fill="{RAISED}"/>'
    s += icon('cast', 108, 288, 24, SEC)
    s += t(120, 396, 'Phone, YouTube app', size=13, fill=MUTED, anchor='middle')
    s += card(468, 152, 120, 144)
    s += t(528, 180, 'CastDesk', size=14, weight=500, anchor='middle') + mono(528, 198, 'tray app', anchor='middle')
    s += t(528, 236, 'answers', size=13, fill=SEC, anchor='middle')
    s += t(528, 268, 'opens the', size=13, fill=SEC, anchor='middle') + t(528, 284, 'TV app', size=13, fill=SEC, anchor='middle')
    msgs = [(228, '1', 'SSDP: is there a TV here?', 'H468'), (276, '2', 'DIAL: open YouTube', 'H468'),
            (332, '3', 'play, pause, seek: straight to the TV app', 'H612')]
    for i, (y, n, label, end) in enumerate(msgs):
        s += wire(f'M176 {y} {end}', 2.4 if end == 'H468' else 3.0, -i * 0.8)
        s += mono(196, y - 8, n, fill=TEXT) + mono(212, y - 8, label, fill=SEC)
    s += card(612, 144, 340, 208)
    s += f'<rect x="624" y="156" width="316" height="184" rx="6" fill="{DEEP}"/>'
    s += f'<circle cx="782" cy="236" r="28" fill="{RAISED}"/><path d="M774 222 L796 236 L774 250Z" fill="{TEXT}"/>'
    s += mono(924, 180, '4K', fill=SEC, anchor='end')
    s += f'<rect x="644" y="312" width="276" height="4" rx="2" fill="{RAISED}"/>'
    s += (f'<rect x="644" y="312" width="0" height="4" rx="2" fill="{AMBER}"><animate attributeName="width" '
          f'values="0;276" dur="6s" repeatCount="indefinite"/></rect>')
    s += f'<path d="M764 352 L756 372 H808 L800 352" fill="{CARD}" stroke="{HAIR}"/>'
    s += t(782, 396, "PC, YouTube's own TV app, up to 4K", size=13, fill=MUTED, anchor='middle')
    s += wire('M588 228 H612', 1.6, -0.3)
    return s


# ---------------------------------------------------------------- Headroom
def headroom():
    s = header('Headroom', 'TypeScript · VS Code extension',
               'How much of your Claude Code limits is left, how long it lasts at your pace, and auto-continue after a reset')
    s += card(48, 152, 200, 240)
    s += title_in(64, 180, 'Claude Code chats')
    for i, (dot, a, b) in enumerate(((GREEN, 120, 88), (RED, 100, 128), (GREEN, 132, 72))):
        y = 196 + i * 56
        s += f'<rect x="64" y="{y}" width="168" height="44" rx="8" fill="{DEEP}" stroke="{HAIR}"/>'
        s += f'<circle cx="80" cy="{y + 16}" r="4" fill="{dot}"/>'
        s += f'<rect x="92" y="{y + 13}" width="{a}" height="6" rx="3" fill="{RAISED}"/><rect x="80" y="{y + 28}" width="{b}" height="4" rx="2" fill="{RAISED}"/>'
    s += mono(64, 376, 'one stopped by a limit')
    s += wire('M248 272 H296', 1.8)
    s += card(296, 144, 408, 248)
    s += title_in(312, 172, 'Headroom') + mono(688, 172, 'VS Code panel', anchor='end')

    def bar(y, label, pct, color, note):
        w = 376 * pct
        return (t(312, y, label, size=14) + mono(688, y, f'{int(pct * 100)}% used', fill=SEC, anchor='end')
                + f'<rect x="312" y="{y + 8}" width="376" height="8" rx="4" fill="{RAISED}"/>'
                + f'<rect x="312" y="{y + 8}" width="{w:.0f}" height="8" rx="4" fill="{color}"><animate attributeName="width" '
                  f'values="0;{w:.0f};{w:.0f}" keyTimes="0;0.25;1" dur="6s" repeatCount="indefinite"/></rect>'
                + mono(312, y + 36, note))
    s += bar(204, '5-hour limit', 0.64, AMBER, 'lasts about 1 h 40 m at your pace')
    s += bar(268, 'Weekly limit', 0.39, SEC, 'lasts past the weekly reset')
    s += mono(312, 344, 'chat cache expires in 4 m · context 38% full')
    s += mono(312, 368, 'tokens, and what they would cost on the API')
    s += wire('M704 272 H732', 1.6, -0.5)
    s += card(732, 144, 220, 248)
    s += title_in(748, 172, 'Auto-continue')
    s += f'<path d="M760 208 V352" stroke="{HAIR}" stroke-width="2"/>'
    s += wire('M760 208 V352', 6, 0, AMBER, base=False)
    steps = [(RED, 'Limit hit, chat stops'), (AMBER, 'Waits for the reset'), (GREEN, 'The limit resets'), (TEXT, 'Claude carries on')]
    for i, (col, label) in enumerate(steps):
        y = 208 + i * 48
        s += f'<circle cx="760" cy="{y}" r="6" fill="{DEEP}" stroke="{col}" stroke-width="1.5"/>'
        s += f'<circle cx="760" cy="{y}" r="3" fill="{col}" opacity="0">{blink(6, i * 0.25, 1)}</circle>'
        s += t(776, y + 5, label, size=13)
    return s


# ---------------------------------------------------------------- Knob Hub
def knob(cx, cy, r, spin=None):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{CARD}" stroke="{HAIR}" stroke-width="1.5"/>'
    lines = ''.join(
        f'<line x1="{cx}" y1="{cy - r + 6}" x2="{cx}" y2="{cy - r + 12}" stroke="{MUTED if i % 3 == 0 else HAIR}" '
        f'stroke-width="2" stroke-linecap="round" transform="rotate({i * 10} {cx} {cy})"/>' for i in range(36))
    anim = ''
    if spin:
        anim = (f'<animateTransform attributeName="transform" type="rotate" values="{spin}" '
                f'keyTimes="0;0.30;0.36;0.63;0.69;0.96;1" dur="6s" repeatCount="indefinite"/>')
    s += f'<g>{lines}{anim}</g>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r - 24}" fill="{DEEP}" stroke="{HAIR}"/>'
    return s


def knobhub():
    s = header('Knob Hub', 'C (LVGL) · C# · ESP32-S3',
               'A knob you turn and touch: its firmware, Knob OS, draws the screens, and the apps run on the PC', wip=True)
    cx, cy = 176, 276
    rot = ';'.join(f'{a} {cx} {cy}' for a in (0, 0, 40, 40, 80, 80, 120))
    s += knob(cx, cy, 104, spin=rot)
    clock = t(cx, cy + 8, '12:45', size=32, weight=500, anchor='middle') + mono(cx, cy + 32, 'Clock', anchor='middle')
    ad = mono(cx, cy - 32, 'AudioDesk', fill=SEC, anchor='middle')
    for i, (h, col) in enumerate(((44, AMBER), (28, SEC), (52, SEC))):
        x = cx - 30 + i * 24
        ad += f'<rect x="{x}" y="{cy - 16}" width="12" height="60" rx="6" fill="{RAISED}"/><rect x="{x}" y="{cy + 44 - h}" width="12" height="{h}" rx="6" fill="{col}"/>'
    media = (mono(cx, cy - 28, 'Media', fill=SEC, anchor='middle')
             + f'<circle cx="{cx}" cy="{cy + 4}" r="20" fill="{RAISED}"/><path d="M{cx - 6} {cy - 7} L{cx + 10} {cy + 4} L{cx - 6} {cy + 15}Z" fill="{TEXT}"/>'
             + mono(cx, cy + 44, 'now playing', anchor='middle'))
    s += f'<g>{blink(6, 0, 1 / 3)}{clock}</g><g opacity="0">{blink(6, 1 / 3, 2 / 3)}{ad}</g><g opacity="0">{blink(6, 2 / 3, 1)}{media}</g>'
    s += t(cx, 404, 'Knob OS, on the knob', size=13, fill=MUTED, anchor='middle')
    s += wire('M560 236 H288', 2.0, 0)
    s += wire('M288 316 H560', 2.0, -1.0, SEC)
    s += mono(304, 224, 'what to draw') + mono(304, 340, 'turned, pressed, touched')
    s += mono(424, 280, 'USB or Wi-Fi', fill=TEXT, anchor='middle')
    s += card(560, 152, 392, 236)
    s += title_in(576, 180, 'Knob Hub') + mono(936, 180, 'tray app on the PC', anchor='end')
    apps = ['AudioDesk', 'Media', 'Counter', 'Displays', 'Timer', 'Screen']
    for i, name in enumerate(apps):
        x, y = 576 + (i % 3) * 124, 200 + (i // 3) * 68
        s += card(x, y, 112, 56, rx=8, fill=DEEP)
        s += t(x + 12, y + 24, name, size=13, weight=500) + mono(x + 12, y + 42, 'app')
    for i, (frm, to) in ((0, (1 / 3, 2 / 3)), (1, (2 / 3, 1))):
        x = 576 + i * 124
        s += f'<rect x="{x}" y="200" width="112" height="56" rx="8" fill="none" stroke="{AMBER}" stroke-width="1.5" opacity="0">{blink(6, frm, to)}</rect>'
    s += mono(576, 360, 'apps are plugins: no firmware update needed')
    return s


# ---------------------------------------------------------------- Knob Hub Apps
def knobapps():
    s = header('Knob Hub Apps', 'C# · Knob Hub plugins',
               "Apps for Knob Hub, released as .knobapp files that Knob Hub's Add apps window installs and updates")
    s += card(48, 152, 232, 240)
    s += title_in(64, 180, 'GitHub releases')
    for i, name in enumerate(('audiodesk', 'counter', 'displays', 'timer', 'screen')):
        y = 200 + i * 36
        s += icon('file', 64, y, 16, MUTED) + mono(88, y + 13, f'{name}.knobapp', fill=TEXT)
    s += wire('M280 272 H336', 1.8)
    s += card(336, 152, 296, 240)
    s += title_in(352, 180, 'Add apps') + f'<line x1="336" y1="192" x2="632" y2="192" stroke="{HAIR}"/>'
    rows = [('AudioDesk', 'installed'), ('Timer', 'Update'), ('Screen', 'Install')]
    for i, (name, state) in enumerate(rows):
        y = 204 + i * 60
        s += f'<rect x="352" y="{y}" width="264" height="48" rx="8" fill="{DEEP}" stroke="{HAIR}"/>'
        s += t(368, y + 21, name, size=13, weight=500)
        if state == 'installed':
            s += icon('check', 366, y + 27, 14, GREEN) + mono(386, y + 38, 'installed')
        else:
            s += mono(368, y + 38, 'from GitHub')
            s += f'<rect x="524" y="{y + 12}" width="76" height="24" rx="6" fill="{RAISED}" stroke="{HAIR}"/>'
            s += t(562, y + 28, state, size=12, anchor='middle')
    s += f'<rect x="452" y="286" width="56" height="4" rx="2" fill="{RAISED}"/>'
    s += f'<rect x="452" y="286" width="0" height="4" rx="2" fill="{AMBER}"><animate attributeName="width" values="0;56;56" keyTimes="0;0.6;1" dur="4s" repeatCount="indefinite"/></rect>'
    s += wire('M632 272 H752', 1.8, -0.6)
    cx, cy = 848, 272
    s += knob(cx, cy, 96)
    circ = 2 * math.pi * 52
    s += f'<circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{RAISED}" stroke-width="4"/>'
    s += (f'<circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{AMBER}" stroke-width="4" stroke-linecap="round" '
          f'stroke-dasharray="{circ:.1f}" transform="rotate(-90 {cx} {cy})"><animate attributeName="stroke-dashoffset" '
          f'values="0;{circ:.1f}" dur="12s" repeatCount="indefinite"/></circle>')
    s += t(cx, cy + 8, '05:00', size=24, weight=500, anchor='middle') + mono(cx, cy + 28, 'Timer', anchor='middle')
    s += t(cx, 396, 'runs in Knob Hub, shows on the knob', size=13, fill=MUTED, anchor='middle')
    return s


# ---------------------------------------------------------------- SensorPanel
def sensorpanel():
    s = header('SensorPanel', 'C# · Windows', 'Live hardware readings on a small screen, with an editor to design the panel')
    s += card(48, 152, 184, 240)
    s += title_in(64, 180, 'Sensors')
    for i, name in enumerate(('CPU', 'GPU', 'Memory', 'Drives', 'Fans', 'Framerate')):
        y = 212 + i * 30
        s += f'<circle cx="68" cy="{y - 5}" r="3" fill="{MUTED}"/>' + t(80, y, name, size=13)
    s += wire('M232 272 H284', 1.8)
    s += card(284, 208, 172, 128)
    s += title_in(300, 236, 'SensorPanel') + mono(300, 256, 'panel editor')
    s += mono(300, 284, 'readings from') + mono(300, 300, 'LibreHardwareMonitor') + mono(300, 316, 'and Windows')
    s += wire('M456 272 H520', 1.8, -0.6)
    s += card(520, 144, 432, 240, rx=16, fill=DEEP)
    s += f'<rect x="532" y="156" width="408" height="216" rx="8" fill="{PANEL}"/>'

    def gauge(cx, cy, col, label, vals):
        c = 2 * math.pi * 32
        offs = ';'.join(f'{c * (1 - v):.1f}' for v in vals)
        return (f'<circle cx="{cx}" cy="{cy}" r="32" fill="none" stroke="{RAISED}" stroke-width="8"/>'
                f'<circle cx="{cx}" cy="{cy}" r="32" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" '
                f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{c * (1 - vals[0]):.1f}" transform="rotate(-90 {cx} {cy})">'
                f'<animate attributeName="stroke-dashoffset" values="{offs}" dur="6s" calcMode="spline" '
                f'keySplines="{";".join(["0.45 0 0.55 1"] * (len(vals) - 1))}" repeatCount="indefinite"/></circle>'
                + mono(cx, cy + 4, label, fill=TEXT, anchor='middle'))
    s += gauge(604, 228, AMBER, 'CPU', (0.42, 0.78, 0.55, 0.42))
    s += gauge(708, 228, SEC, 'GPU', (0.86, 0.64, 0.92, 0.86))
    s += mono(788, 196, 'FPS') + t(788, 228, '144', size=28, weight=500)
    s += mono(788, 252, 'GPU 64°C')
    s += f'<rect x="788" y="260" width="128" height="4" rx="2" fill="{RAISED}"/><rect x="788" y="260" width="82" height="4" rx="2" fill="{SEC}"/>'
    pts = []
    for i in range(0, 721, 12):
        v = 0.5 + 0.28 * math.sin(i / 360 * 2 * math.pi * 3) + 0.15 * math.sin(i / 360 * 2 * math.pi * 7)
        pts.append(f'{552 + i},{352 - v * 48:.1f}')
    s += f'<clipPath id="spclip"><rect x="552" y="292" width="368" height="64"/></clipPath>'
    s += f'<line x1="552" y1="356" x2="920" y2="356" stroke="{HAIR}"/>'
    s += (f'<g clip-path="url(#spclip)"><g><polyline points="{" ".join(pts)}" fill="none" stroke="{AMBER}" stroke-width="1.5"/>'
          f'<animateTransform attributeName="transform" type="translate" values="0 0;-360 0" dur="6s" repeatCount="indefinite"/></g></g>')
    s += mono(552, 284, 'CPU load, last minute')
    s += t(736, 408, '3.5" USB display, HDMI screen or a picture file', size=13, fill=MUTED, anchor='middle')
    return s


# ---------------------------------------------------------------- Leftovers
def leftovers():
    s = header('Leftovers', 'C# · WPF · Windows',
               'Finds the folders uninstalled apps left behind, and moves only the ones you tick to the Recycle Bin')
    s += card(48, 152, 208, 240)
    s += title_in(64, 180, 'Every folder in')
    roots = ('AppData\\Roaming', 'AppData\\Local', 'AppData\\LocalLow', 'ProgramData', 'Program Files', 'Program Files (x86)')
    s += (f'<g><rect x="60" y="194" width="184" height="28" rx="6" fill="{RAISED}"/><rect x="60" y="200" width="2" height="16" rx="1" fill="{AMBER}"/>'
          f'<animateTransform attributeName="transform" type="translate" values="{";".join(f"0 {i * 30}" for i in range(6))};0 0" '
          f'keyTimes="{";".join(f"{i / 6:.3f}" for i in range(6))};1" calcMode="discrete" dur="6s" repeatCount="indefinite"/></g>')
    for i, name in enumerate(roots):
        y = 212 + i * 30
        s += icon('folder', 72, y - 12, 14, MUTED) + mono(94, y, name, fill=SEC)
    s += wire('M256 272 H296', 1.8)
    s += card(296, 168, 196, 208)
    s += title_in(312, 196, 'Leftovers') + mono(312, 216, 'what still uses it?')
    for i, name in enumerate(('Installed apps', 'Store apps', 'Running programs', 'Services, startup', 'Shortcuts, PATH')):
        y = 248 + i * 24
        s += f'<circle cx="316" cy="{y - 4}" r="3" fill="{MUTED}"/>' + t(328, y, name, size=13)
    s += wire('M492 272 H532', 1.8, -0.6)
    s += card(532, 144, 300, 248)
    s += title_in(548, 172, 'Sorted into groups')
    groups = (('Left by uninstalled apps', 'nothing uses it for 30 days', '9.1 GB', True),
              ('Changed lately', 'check by hand', '610 KB', False),
              ('May hold game saves', 'never ticked for you', '2 KB', False),
              ('Caches and temp files', 'rebuild themselves', '739 MB', False))
    for i, (name, note, size, tick) in enumerate(groups):
        y = 188 + i * 48
        s += f'<rect x="544" y="{y}" width="276" height="40" rx="8" fill="{DEEP}" stroke="{HAIR}"/>'
        s += f'<rect x="556" y="{y + 13}" width="14" height="14" rx="3" fill="none" stroke="{SEC if tick else HAIR}"/>'
        if tick:
            s += (f'<g opacity="0">{blink(6, 0.3, 1)}<rect x="556" y="{y + 13}" width="14" height="14" rx="3" fill="{AMBER}"/>'
                  + icon('check', 557, y + 14, 12, DEEP) + '</g>')
        s += t(580, y + 18, name, size=13, fill=TEXT if tick else SEC) + mono(580, y + 33, note, size=11)
        s += mono(808, y + 25, size, fill=TEXT if tick else MUTED, anchor='end')
    s += f'<g opacity="0">{blink(6, 0.4, 1)}{wire("M832 208 H848 V272 H860", 1.8, 0)}</g>'
    s += card(860, 224, 92, 96)
    s += icon('trash', 894, 240, 24, SEC)
    s += t(906, 288, 'Recycle', size=13, weight=500, anchor='middle') + t(906, 306, 'Bin', size=13, weight=500, anchor='middle')
    s += mono(906, 344, 'only what', anchor='middle') + mono(906, 360, 'you tick', anchor='middle')
    return s


# ---------------------------------------------------------------- OmniOS
def omnios():
    s = header('OmniOS', 'C++20 · Qt 6 / QML · Arch Linux',
               'A gaming OS on Arch Linux that boots from USB into a controller-friendly Game Mode', wip=True)
    s += card(48, 152, 232, 168)
    s += title_in(64, 180, 'Boot menu') + mono(264, 180, 'USB', anchor='end')
    s += (f'<g><rect x="60" y="196" width="208" height="32" rx="8" fill="{RAISED}"/><rect x="60" y="204" width="2" height="16" rx="1" fill="{AMBER}"/>'
          f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 36;0 36;0 72;0 72" '
          f'keyTimes="0;0.3;0.36;0.63;0.69;1" dur="6s" repeatCount="indefinite"/></g>')
    for i, name in enumerate(('Try OmniOS', 'Install OmniOS', 'Try in Game Mode')):
        s += t(76, 217 + i * 36, name, size=13)
    s += mono(48, 352, 'Built and tested')
    for i, name in enumerate(('Docker', 'ISO', 'QEMU')):
        x = 48 + i * 80
        s += card(x, 364, 64, 28, rx=6, fill=DEEP) + mono(x + 32, 382, name, fill=TEXT, anchor='middle')
    s += wire('M112 378 H128', 1.2) + wire('M192 378 H208', 1.2, -0.6)
    s += wire('M280 236 H320', 1.8)
    s += card(320, 144, 632, 248, rx=16, fill=DEEP)
    s += t(344, 180, 'Game Mode', size=16, weight=500)
    s += t(468, 180, 'Games', size=13) + f'<rect x="468" y="188" width="40" height="2" rx="1" fill="{AMBER}"/>' + t(528, 180, 'Apps', size=13, fill=MUTED)
    tiles = [('Linux', 'native', 'terminal'), ('Windows', 'Proton', 'windows'), ('Console', 'emulator', 'gamepad'),
             ('Linux', 'native', 'terminal'), ('Windows', 'Proton', 'windows')]
    for i, (a, b, ic) in enumerate(tiles):
        x = 344 + i * 120
        s += f'<rect x="{x}" y="204" width="104" height="132" rx="10" fill="{CARD}" stroke="{HAIR}"/>'
        s += f'<rect x="{x + 8}" y="212" width="88" height="72" rx="6" fill="{RAISED}"/>' + icon(ic, x + 38, 234, 28, MUTED)
        s += t(x + 12, 304, a, size=13, weight=500) + mono(x + 12, 322, b)
    sel = ';'.join(f'{i * 120} 0' for i in (0, 0, 1, 1, 2, 2, 3, 3, 0))
    s += (f'<g><rect x="340" y="200" width="112" height="140" rx="12" fill="none" stroke="{AMBER}" stroke-width="2"/>'
          f'<animateTransform attributeName="transform" type="translate" values="{sel}" keyTimes="0;0.2;0.25;0.45;0.5;0.7;0.75;0.95;1" '
          f'dur="6s" repeatCount="indefinite"/></g>')
    s += (f'<circle cx="352" cy="364" r="9" fill="none" stroke="{SEC}"/>' + mono(352, 368, 'A', fill=SEC, anchor='middle')
          + t(368, 369, 'Play', size=13, fill=MUTED)
          + f'<circle cx="420" cy="364" r="9" fill="none" stroke="{SEC}"/>' + mono(420, 368, 'B', fill=SEC, anchor='middle')
          + t(436, 369, 'Back', size=13, fill=MUTED))
    s += mono(928, 369, 'library from ~/Games and Steam', anchor='end')
    return s


# ---------------------------------------------------------------- Netflix 5.1
def netflix():
    s = header('Netflix 5.1 Surround', 'JavaScript · browser extension',
               'Netflix plays in stereo on desktop; this extension turns on its 5.1 surround audio, in Edge, Chrome and the Netflix app')
    s += card(48, 152, 232, 240)
    s += title_in(64, 180, 'Audio')
    for i, (name, on) in enumerate((('English', False), ('English (5.1)', True), ('Hindi (5.1)', False), ('Tamil (5.1)', False))):
        y = 196 + i * 44
        s += f'<rect x="60" y="{y}" width="208" height="36" rx="8" fill="{RAISED if on else DEEP}" stroke="{HAIR}"/>'
        s += t(76, y + 23, name, size=13, fill=TEXT if on else SEC)
        if on:
            s += icon('check', 240, y + 10, 16, AMBER)
    s += wire('M280 272 H332', 1.8)
    s += card(332, 216, 176, 112)
    s += icon('puzzle', 352, 236, 24, SEC)
    s += title_in(388, 250, '5.1 Surround') + mono(388, 268, 'for Netflix')
    s += mono(352, 308, 'adds the 5.1 tracks')
    s += wire('M508 272 H572', 1.8, -0.6)
    s += card(572, 144, 380, 248, rx=16)
    s += mono(592, 172, '2.0') + mono(620, 172, '→') + mono(640, 172, '5.1', fill=TEXT)
    lx, ly = 760, 292
    s += f'<circle cx="{lx}" cy="{ly}" r="12" fill="{RAISED}" stroke="{SEC}"/>'
    s += mono(lx, ly + 32, 'you', anchor='middle')
    spk = [('L', 652, 200), ('C', 760, 184), ('R', 868, 200), ('LFE', 892, 264), ('SL', 628, 348), ('SR', 892, 348)]
    for i, (name, x, y) in enumerate(spk):
        b = -i * 0.33
        s += (f'<circle cx="{x}" cy="{y}" r="14" fill="none" stroke="{AMBER}" stroke-width="1.5">'
              f'<animate attributeName="r" values="14;32" dur="2s" begin="{b:.2f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0.6;0" dur="2s" begin="{b:.2f}s" repeatCount="indefinite"/></circle>')
        s += f'<rect x="{x - 12}" y="{y - 12}" width="24" height="24" rx="6" fill="{DEEP}" stroke="{SEC}"/>'
        s += mono(x, y + 4, name, size=11 if len(name) > 2 else 12, fill=TEXT, anchor='middle')
    return s


# ---------------------------------------------------------------- Water Tank Sensor
def watertank():
    s = header('Water Tank Sensor', 'C++ · Arduino Nano · ESP-01 · Home Assistant',
               'Shows how full the water tank is, and lets Home Assistant start and stop the pump')
    # the tank: the water rises while the pump runs (first half) and falls again
    s += f'<rect x="100" y="148" width="64" height="12" rx="4" fill="{RAISED}" stroke="{HAIR}"/>'
    s += card(56, 160, 152, 208, rx=16, fill=DEEP)
    s += ('<clipPath id="wtclip"><rect x="60" y="164" width="144" height="200" rx="12"/></clipPath>'
          f'<g clip-path="url(#wtclip)"><rect x="60" y="272" width="144" height="200" fill="{RAISED}"/>'
          f'<rect x="60" y="272" width="144" height="2" fill="{SEC}"/>'
          '<animateTransform attributeName="transform" type="translate" values="0 0;0 -72;0 -72;0 0" keyTimes="0;0.5;0.55;1" '
          'dur="6s" repeatCount="indefinite"/></g>')
    s += f'<path d="M80 164 V236" stroke="{MUTED}" stroke-width="1.5"/><circle cx="80" cy="240" r="5" fill="{PANEL}" stroke="{SEC}" stroke-width="1.5"/>'
    s += mono(94, 244, 'float switch') + mono(76, 350, 'pressure sensor')
    s += f'<rect x="60" y="340" width="10" height="14" rx="2" fill="{PANEL}" stroke="{SEC}" stroke-width="1.5"/>'
    # the pump and its pipe
    s += f'<path d="M272 316 V184 H208" fill="none" stroke="{HAIR}" stroke-width="8" stroke-linejoin="round"/>'
    s += f'<g>{blink(6, 0, 0.5)}{wire("M272 316 V184 H208", 1.4, 0, AMBER, base=False)}</g>'
    s += f'<rect x="258" y="232" width="28" height="28" rx="6" fill="{CARD}" stroke="{HAIR}"/>' + icon('gauge', 264, 238, 16, SEC)
    s += f'<circle cx="272" cy="340" r="24" fill="{CARD}" stroke="{HAIR}" stroke-width="1.5"/><path d="M264 351 L272 328 L280 351Z" fill="{SEC}"/>'
    s += f'<g>{blink(6, 0, 0.5)}<circle cx="272" cy="340" r="24" fill="none" stroke="{AMBER}" stroke-width="1.5"/></g>'
    s += t(132, 396, 'Tank', size=13, fill=MUTED, anchor='middle') + t(272, 396, 'Pump', size=13, fill=MUTED, anchor='middle')
    s += wire('M286 246 H356', 1.8)
    s += card(356, 152, 208, 184)
    s += title_in(372, 180, 'Nano and ESP-01') + mono(372, 200, 'a reading every 10 s')
    for i, name in enumerate(('Level, 0 to 100%', 'Full or not', 'Is water coming in?', 'Litres pumped')):
        y = 232 + i * 26
        s += f'<circle cx="376" cy="{y - 4}" r="3" fill="{MUTED}"/>' + t(388, y, name, size=13)
    s += wire('M564 232 H640', 1.8, -0.6) + mono(602, 220, 'MQTT', anchor='middle')
    s += card(640, 144, 312, 248)
    s += title_in(656, 172, 'Home Assistant') + mono(936, 172, 'automations', anchor='end')
    s += t(656, 204, 'Water level', size=14)
    s += (f'<rect x="656" y="212" width="280" height="8" rx="4" fill="{RAISED}"/><rect x="656" y="212" width="168" height="8" rx="4" fill="{AMBER}">'
          '<animate attributeName="width" values="168;260;260;168" keyTimes="0;0.5;0.55;1" dur="6s" repeatCount="indefinite"/></rect>')
    rules = (('Tank low', 'pump on', AMBER, (0, 0.5)), ('Tank full', 'pump off', GREEN, (0.5, 1)), ('No water', 'pump off, try later', RED, None))
    for i, (what, then, col, on) in enumerate(rules):
        y = 236 + i * 48
        s += f'<rect x="656" y="{y}" width="280" height="40" rx="8" fill="{DEEP}" stroke="{HAIR}"/>'
        s += f'<circle cx="672" cy="{y + 20}" r="4" fill="{col if on is None else RAISED}"/>'
        if on:
            start = 1 if on[0] == 0 else 0
            s += f'<g opacity="{start}">{blink(6, *on)}<circle cx="672" cy="{y + 20}" r="4" fill="{col}"/></g>'
        s += t(686, y + 25, what, size=13) + mono(924, y + 24, then, fill=SEC, anchor='end')
    s += wire('M640 364 H296', 2.4, -1.0) + mono(468, 356, 'Wi-Fi relay: on, off', anchor='middle')
    return s


# ---------------------------------------------------------------- LPG Sensor Stand
def lpgstand():
    s = header('LPG Sensor Stand', 'ESP-01 · OpenSCAD · KiCad',
               'A stand that measures how much gas is left in a cooking gas cylinder, in two ways', wip=True)
    # the cylinder on its stand
    s += f'<rect x="140" y="144" width="56" height="20" rx="6" fill="none" stroke="{HAIR}" stroke-width="3"/>'
    s += card(88, 160, 160, 168, rx=36, fill=DEEP)
    s += ('<clipPath id="lpgclip"><rect x="92" y="164" width="152" height="160" rx="32"/></clipPath>'
          f'<g clip-path="url(#lpgclip)"><rect x="92" y="228" width="152" height="160" fill="{RAISED}"/><rect x="92" y="228" width="152" height="2" fill="{SEC}"/>'
          '<animateTransform attributeName="transform" type="translate" values="0 0;0 48;0 48;0 0" keyTimes="0;0.8;0.94;1" '
          'dur="12s" repeatCount="indefinite"/></g>')
    for i in range(3):
        s += (f'<path d="M{156 - i * 8} {312 - i * 12} Q168 {302 - i * 12} {180 + i * 8} {312 - i * 12}" fill="none" stroke="{AMBER}" stroke-width="2" '
              f'stroke-linecap="round" opacity="0"><animate attributeName="opacity" values="0;1;0;0" keyTimes="0;0.2;0.5;1" dur="2s" '
              f'begin="{i * 0.25}s" repeatCount="indefinite"/></path>')
    s += f'<rect x="154" y="330" width="28" height="14" rx="3" fill="{CARD}" stroke="{AMBER}" stroke-width="1.5"/>'
    s += f'<rect x="64" y="346" width="208" height="10" rx="3" fill="{RAISED}" stroke="{HAIR}"/>'
    for x in (72, 232):
        s += f'<rect x="{x}" y="358" width="32" height="12" rx="3" fill="{CARD}" stroke="{SEC}" stroke-width="1.5"/>'
    s += t(168, 396, 'Cylinder on its stand', size=13, fill=MUTED, anchor='middle')
    s += wire('M182 337 H312 V216 H384', 2.4) + mono(326, 204, 'height')
    s += wire('M264 364 H340 V304 H384', 2.4, -1.0, SEC) + mono(326, 384, 'weight')
    s += card(384, 160, 200, 192)
    s += title_in(400, 188, 'ESP-01 board') + mono(400, 208, 'outside the cylinder')
    s += title_in(400, 244, 'Ultrasonic sensor', 13) + mono(400, 262, 'height of the liquid')
    s += title_in(400, 298, 'Four load cells', 13) + mono(400, 316, 'weight of the cylinder')
    s += wire('M584 256 H648', 1.8, -0.6) + mono(616, 244, 'Wi-Fi', anchor='middle')
    s += card(648, 144, 304, 248)
    s += title_in(664, 172, 'Home Assistant') + mono(936, 172, 'planned', anchor='end')
    circ = 2 * math.pi * 56
    s += f'<circle cx="800" cy="264" r="56" fill="none" stroke="{RAISED}" stroke-width="10"/>'
    s += (f'<circle cx="800" cy="264" r="56" fill="none" stroke="{AMBER}" stroke-width="10" stroke-linecap="round" stroke-dasharray="{circ:.1f}" '
          f'stroke-dashoffset="{circ * 0.4:.1f}" transform="rotate(-90 800 264)"><animate attributeName="stroke-dashoffset" '
          f'values="{circ * 0.4:.1f};{circ * 0.7:.1f};{circ * 0.7:.1f};{circ * 0.4:.1f}" keyTimes="0;0.8;0.94;1" dur="12s" repeatCount="indefinite"/></circle>')
    s += t(800, 262, 'Gas', size=16, weight=500, anchor='middle') + t(800, 282, 'left', size=16, weight=500, anchor='middle')
    s += mono(800, 352, 'worked out from', anchor='middle') + mono(800, 370, 'height and weight', anchor='middle')
    return s


SLIDES = [audiodesk, castdesk, headroom, knobhub, knobapps, sensorpanel, leftovers, omnios, netflix, watertank, lpgstand]


def ordered(stats):
    """(project, tile file, slide) for each project, in the saved order; projects missing from it go last."""
    order = stats.get('order', [])
    rows = list(zip(PROJECTS, TILE_FILES, SLIDES))
    return sorted(rows, key=lambda r: order.index(r[0][1]) if r[0][1] in order else len(order) + rows.index(r))


def banner_cards(rows):
    """The Projects panel on the banner: two columns of cards, an odd last one centred."""
    s = ''
    h = 56 if len(rows) <= 10 else 45  # a sixth row only fits with lower cards
    for i, ((name, repo, ic, line), _, _) in enumerate(rows):
        x = 638 if i == len(rows) - 1 and i % 2 == 0 else 536 + (i % 2) * 204
        y = 76 + (i // 2) * (h + 8)
        mid = y + h / 2
        s += card(x, y, 196, h, rx=8, fill=PANEL) + icon(ic, x + 16, mid - 9) + t(x + 44, mid - 3, name, weight=500)
        s += mono(x + 44, mid + 14, line)
        if repo in WIP:
            s += led(x + 180, y + 16, 3)
    return s


# ---------------------------------------------------------------- tiles and counts
def tile(name, ic):
    """A quiet link tile: icon, name, and an arrow that says it leads somewhere."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 44" width="200" height="44"><title>{esc(name)}</title>'
            f'<rect x="0.5" y="0.5" width="199" height="43" rx="8" fill="{CARD}" stroke="{HAIR}"/>'
            + icon(ic, 14, 13, 18, SEC) + t(42, 27, name, size=14, weight=500) + icon('arrow', 174, 15, 14, MUTED) + '</svg>\n')


def build_tiles(repo):
    out = Path(repo) / 'tiles'
    out.mkdir(exist_ok=True)
    for (name, _, ic, _), fname in zip(PROJECTS, TILE_FILES):  # one file each, so the order doesn't matter here
        (out / f'{fname}.svg').write_text(tile(name, ic), encoding='utf-8', newline='\n')
    print(f'{out}: {len(PROJECTS)} tiles')


def fetch_stats():
    """Followers, and stars on the public repositories the user owns (forks left out), from the GitHub API."""
    import os
    import urllib.request

    def get(url):
        req = urllib.request.Request(url, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-banner'})
        if os.environ.get('GITHUB_TOKEN'):
            req.add_header('Authorization', 'Bearer ' + os.environ['GITHUB_TOKEN'])
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    followers = get(f'https://api.github.com/users/{USER}')['followers']
    stars, page = 0, 1
    while True:
        repos = get(f'https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}')
        stars += sum(r['stargazers_count'] for r in repos if not r['fork'])
        if len(repos) < 100:
            break
        page += 1
    return {'followers': followers, 'stars': stars}


def counts_line(st):
    """The live counts under the name on the banner, with the LED that marks live things."""
    s_word = 'star' if st['stars'] == 1 else 'stars'
    f_word = 'follower' if st['followers'] == 1 else 'followers'
    return led(52, 272) + mono(64, 277, f"{st['stars']} {s_word} · {st['followers']} {f_word} on GitHub", size=13, fill=SEC)


# ---------------------------------------------------------------- assembly
def banner_parts(path):
    src = Path(path).read_text(encoding='utf-8')
    inner = re.search(r'<svg[^>]*>(.*)</svg>', src, re.S).group(1).strip()
    m = re.search(r'<defs>(.*?)</defs>', inner, re.S)
    defs = m.group(1) if m else ''
    body = re.sub(r'<defs>.*?</defs>', '', inner, count=1, flags=re.S)
    body = re.sub(r'<title>.*?</title>', '', body, count=1, flags=re.S)
    return defs, body


def keyframes(name, step, n, last_to):
    """CSS keyframes: hold each slide, then ease to the next; the last move goes to `last_to`."""
    total = n * (HOLD + MOVE)
    ease = 'cubic-bezier(0.22,1,0.36,1)'
    lines = []
    for i in range(n):
        start = i * (HOLD + MOVE) / total * 100
        end = (i * (HOLD + MOVE) + HOLD) / total * 100
        lines.append(f'{start:.3f}%{{transform:translateX({i * step}px);animation-timing-function:linear}}')
        lines.append(f'{end:.3f}%{{transform:translateX({i * step}px);animation-timing-function:{ease}}}')
    lines.append(f'100%{{transform:translateX({last_to}px)}}')
    return f'@keyframes {name}{{{"".join(lines)}}}', total


def build(repo, slides_to=None, fetch=False):
    bdefs, bbody = banner_parts(Path(repo) / 'projects-banner.svg')
    build_tiles(repo)
    stats_file = Path(repo) / STATS
    if fetch:
        saved = json.loads(stats_file.read_text(encoding='utf-8')) if stats_file.exists() else {}
        stats = {**saved, **fetch_stats()}  # keeps the order stats.py saved
        stats_file.write_text(json.dumps(stats, indent=2) + '\n', encoding='utf-8', newline='\n')
    else:
        stats = json.loads(stats_file.read_text(encoding='utf-8'))
    print(f'stats: {stats["stars"]} stars, {stats["followers"]} followers')
    rows = ordered(stats)
    bbody += banner_cards(rows) + counts_line(stats)
    defs = bdefs + f'<clipPath id="view"><rect width="{W}" height="{H}"/></clipPath>'
    slides = [f'<g>{frame()}{fn()}</g>' for _, _, fn in rows]
    n = len(slides) + 1  # banner + projects
    strip_kf, total = keyframes('strip', -W, n, -W * n)
    dot_gap = 16
    pill_kf, _ = keyframes('pill', dot_gap, n, 0)
    # No prefers-reduced-motion rule: with Windows' animation effects off, the carousel would never leave the banner.
    style = (f'<style>{strip_kf}{pill_kf}.strip{{animation:strip {total:.1f}s infinite}}'
             f'.pill{{animation:pill {total:.1f}s infinite}}</style>')
    strip = f'<g id="banner">{bbody}</g>'
    for i, sl in enumerate(slides, 1):
        strip += f'<g transform="translate({i * W} 0)">{sl}</g>'
    strip += f'<use href="#banner" x="{n * W}"/>'
    x0 = W / 2 - (n - 1) * dot_gap / 2
    dots = ''.join(f'<circle cx="{x0 + i * dot_gap:.0f}" cy="420" r="3" fill="{HAIR}"/>' for i in range(n))
    dots += f'<g class="pill"><rect x="{x0 - 8:.0f}" y="417" width="16" height="6" rx="3" fill="{SEC}"/></g>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
           f'<title>Shyam Sangeeth: the banner, then an animated diagram of each project</title>\n{style}\n<defs>{defs}</defs>\n'
           f'<rect width="{W}" height="{H}" fill="{PANEL}"/>\n<g clip-path="url(#view)"><g class="strip">{strip}</g></g>\n{dots}\n</svg>\n')
    out = Path(repo) / 'projects-carousel.svg'
    out.write_text(svg, encoding='utf-8', newline='\n')
    print(f'{out}: {len(svg.encode()) / 1024:.0f} KB, {n} slides, {total:.1f} s loop')
    if slides_to:
        for i, sl in enumerate([f'<g>{bbody}</g>'] + slides):
            one = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}</defs>{sl}</svg>'
            Path(slides_to, f'slide-{i}.svg').write_text(one, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    args = sys.argv[1:]
    to = args[args.index('--slides-to') + 1] if '--slides-to' in args else None
    build(args[0], to, fetch='--stats' in args)
