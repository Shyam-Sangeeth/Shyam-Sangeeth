"""Builds projects-carousel.svg (the banner, then one animated diagram per project, sliding like a carousel)
and tiles/*.svg (each banner card on its own, for the clickable tiles under the carousel).

Usage: python tools/carousel.py . [--stats] [--slides-to <dir>]   (run from the repo folder)
--stats fetches the follower and star counts into tools/stats.json first; without it the saved counts are used.
--slides-to also writes each slide alone (slide-N.svg) for checking the layout.
"""
import re
import sys
from pathlib import Path

W, H = 1000, 435
HOLD, MOVE = 5.3, 0.7  # seconds a slide stays, seconds the move takes

F = 'Segoe UI, Helvetica, Arial, sans-serif'
M = 'Consolas, Courier New, monospace'
BG, CARD, EDGE, WIRE, DEEP = '#070d1c', '#0b1833', '#2a5a9a', '#1d3a66', '#071226'
CYAN, TEXT, MUTED = '#5ee6ff', '#eaf2ff', '#7fa8d9'
ORANGE, GREEN, RED, PURPLE, BLUE = '#ffb04d', '#36d39a', '#ff6b6b', '#b25cff', '#2f7fff'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def t(x, y, s, size=14, fill=TEXT, weight=None, anchor=None, font=F, ls=None, extra=''):
    a = f' font-weight="{weight}"' if weight else ''
    a += f' text-anchor="{anchor}"' if anchor else ''
    a += f' letter-spacing="{ls}"' if ls else ''
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}"{a}{extra}>{esc(s)}</text>'


def mono(x, y, s, size=10, fill=MUTED, **k):
    return t(x, y, s, size=size, fill=fill, font=M, **k)


def card(x, y, w, h, rx=10, fill=CARD, stroke=EDGE, sw=1.5, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'


def wire(d, dur=2.4, begin=0.0, color=CYAN, base=True):
    out = f'<path d="{d}" fill="none" stroke="{WIRE}" stroke-width="1.5"/>' if base else ''
    return out + (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" pathLength="100" '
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


def header(title, tech, line, tag=None):
    s = t(40, 58, title, size=28, weight=700)
    s += mono(42, 82, tech, size=11, fill=CYAN, ls=3)
    if tag:
        s += mono(42 + len(tech) * 9.6 + 14, 82, tag, size=11, fill=ORANGE, ls=2)
    s += t(40, 110, line, size=14, fill=MUTED)
    return s


def frame():
    return f'<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#cg)"/>'


# ---------------------------------------------------------------- AudioDesk
def audiodesk():
    s = header('AudioDesk', 'C# · WPF · WINDOWS',
               'For each Sonar channel, choose: through Sonar for its EQ and effects, or straight to your device, lossless.')
    rows = [('Game', 215), ('Media', 280), ('Aux', 345)]
    for name, cy in rows:
        s += card(40, cy - 25, 150, 50)
        s += t(58, cy + 1, name, size=15, weight=600) + mono(58, cy + 15, 'channel')
    # channel wires: Game via Sonar (orange), Media direct (green), Aux switches
    s += wire('M190 215 H300', 2.0, 0, ORANGE)
    s += wire('M190 280 H300', 2.0, -0.7, GREEN)
    s += f'<path d="M190 345 H300" fill="none" stroke="{WIRE}" stroke-width="1.5"/>'
    s += f'<g>{blink(6, 0, 0.5)}{wire("M190 345 H300", 2.0, -1.3, ORANGE, base=False)}</g>'
    s += f'<g>{blink(6, 0.5, 1)}{wire("M190 345 H300", 2.0, -1.3, GREEN, base=False)}</g>'
    # AudioDesk card with a switch per channel
    s += card(300, 150, 220, 230)
    s += t(320, 180, 'AudioDesk', size=16, weight=700)
    def pill(cy, label, color):
        return (f'<rect x="420" y="{cy - 12}" width="82" height="24" rx="12" fill="{DEEP}" stroke="{color}" stroke-width="1.5"/>'
                + mono(461, cy + 4, label, size=10, fill=color, anchor='middle', ls=1))
    for name, cy in rows:
        s += t(320, cy + 5, name, size=13, fill=MUTED)
    s += pill(215, 'SONAR', ORANGE) + pill(280, 'DIRECT', GREEN)
    s += f'<g>{blink(6, 0, 0.5)}{pill(345, "SONAR", ORANGE)}</g><g>{blink(6, 0.5, 1)}{pill(345, "DIRECT", GREEN)}</g>'
    # routes
    s += card(600, 150, 170, 70)
    s += t(620, 180, 'SteelSeries Sonar', size=14, weight=600) + mono(620, 200, 'EQ · effects')
    s += card(830, 235, 140, 90)
    s += t(850, 265, 'Your device', size=14, weight=600) + mono(850, 283, 'DAC · headset') + mono(850, 299, 'speakers')
    s += wire('M520 200 H560 V185 H600', 2.2, -0.4, ORANGE)
    s += wire('M770 185 H800 V255 H830', 2.2, -1.2, ORANGE)
    s += mono(612, 240, "plays at Sonar's format", fill=ORANGE)
    s += wire('M520 300 H830', 2.6, -0.9, GREEN)
    s += mono(560, 320, 'lossless: full sample rate, bit depth, channels', fill=GREEN)
    s += mono(320, 368, 'switch per channel, or all at once', size=9)
    return s


# ---------------------------------------------------------------- CastDesk
def castdesk():
    s = header('CastDesk', 'C# · WINFORMS · WEBVIEW2',
               "Your phone's YouTube app finds the PC in its Cast menu like a smart TV, and the video plays on the PC.")
    # phone
    s += card(70, 145, 110, 215, rx=18)
    s += f'<rect x="80" y="163" width="90" height="170" rx="6" fill="{DEEP}"/>'
    s += f'<rect x="88" y="173" width="74" height="44" rx="4" fill="#0a2350"/><path d="M119 186 L133 195 L119 204Z" fill="{CYAN}"/>'
    for i, w in enumerate((60, 44, 52)):
        s += f'<rect x="88" y="{228 + i * 12}" width="{w}" height="5" rx="2.5" fill="{WIRE}"/>'
    # cast icon
    s += (f'<g fill="none" stroke="{CYAN}" stroke-width="2" stroke-linecap="round">'
          f'<path d="M104 300 V290 H146 V318 H130"/><path d="M104 306 A12 12 0 0 1 116 318"/><path d="M104 312 A6 6 0 0 1 110 318"/></g>'
          f'<circle cx="105" cy="317" r="1.8" fill="{CYAN}"/>')
    s += t(125, 385, 'Phone · YouTube app', size=12, fill=MUTED, anchor='middle')
    # CastDesk
    s += card(470, 150, 115, 150)
    s += t(527, 178, 'CastDesk', size=15, weight=700, anchor='middle') + mono(527, 194, 'tray app', anchor='middle')
    s += mono(527, 232, 'answers', size=9, anchor='middle', fill=TEXT) + mono(527, 282, 'opens the', size=9, anchor='middle', fill=TEXT)
    s += mono(527, 294, 'TV app', size=9, anchor='middle', fill=TEXT)
    msgs = [(225, '1', 'SSDP: is there a TV here?', 'H470'), (275, '2', 'DIAL: open YouTube', 'H470'),
            (330, '3', 'play, pause, seek: straight to the TV app', 'H615')]
    for i, (y, n, label, end) in enumerate(msgs):
        s += wire(f'M180 {y} {end}', 2.4 if end == 'H470' else 3.0, -i * 0.8)
        s += mono(200, y - 8, n, size=11, fill=CYAN) + mono(216, y - 8, label, size=11)
    # monitor
    s += card(615, 140, 330, 205)
    s += f'<rect x="627" y="152" width="306" height="181" rx="4" fill="{DEEP}"/>'
    s += f'<circle cx="780" cy="232" r="28" fill="#0a2350" stroke="{CYAN}" stroke-width="1.5"/><path d="M771 218 L794 232 L771 246Z" fill="{CYAN}"/>'
    s += mono(918, 172, '4K', size=12, fill=CYAN, anchor='end', weight=700)
    s += f'<rect x="645" y="306" width="270" height="5" rx="2.5" fill="{WIRE}"/>'
    s += (f'<rect x="645" y="306" width="0" height="5" rx="2.5" fill="{CYAN}"><animate attributeName="width" '
          f'values="0;270" dur="6s" repeatCount="indefinite"/></rect>')
    s += f'<path d="M760 345 L752 368 H808 L800 345" fill="{CARD}" stroke="{EDGE}" stroke-width="1.5"/>'
    s += t(780, 392, "PC · YouTube's own TV app, up to 4K", size=12, fill=MUTED, anchor='middle')
    s += wire('M585 275 H615', 1.6, -0.3)
    return s


# ---------------------------------------------------------------- Headroom
def headroom():
    s = header('Headroom', 'TYPESCRIPT · VS CODE EXTENSION',
               'How much of your Claude Code limits is left, how long it lasts at your pace, and auto-continue after a reset.')
    s += card(40, 150, 200, 230)
    s += t(58, 178, 'Claude Code chats', size=14, weight=600)
    for i, (dot, a, b) in enumerate(((GREEN, 120, 90), (RED, 100, 130), (GREEN, 135, 70))):
        y = 195 + i * 58
        s += f'<rect x="56" y="{y}" width="168" height="44" rx="7" fill="{DEEP}" stroke="{WIRE}"/>'
        s += f'<circle cx="72" cy="{y + 15}" r="4" fill="{dot}"/>'
        s += f'<rect x="84" y="{y + 12}" width="{a}" height="6" rx="3" fill="{WIRE}"/><rect x="72" y="{y + 27}" width="{b}" height="5" rx="2.5" fill="{WIRE}"/>'
    s += mono(56, 372, 'one stopped by a limit', size=9, fill=RED)
    s += wire('M240 265 H300', 1.8)
    # panel
    s += card(300, 140, 400, 250)
    s += t(320, 170, 'Headroom', size=16, weight=700) + mono(680, 170, 'VS CODE PANEL', size=9, anchor='end', ls=2)
    def bar(y, label, pct, color, note):
        w = 360 * pct
        return (t(320, y, label, size=13, fill=TEXT) + mono(680, y, f'{int(pct * 100)}% used', anchor='end', fill=color)
                + f'<rect x="320" y="{y + 9}" width="360" height="10" rx="5" fill="#0a2350"/>'
                + f'<rect x="320" y="{y + 9}" width="{w:.0f}" height="10" rx="5" fill="{color}"><animate attributeName="width" '
                  f'values="0;{w:.0f};{w:.0f}" keyTimes="0;0.25;1" dur="6s" repeatCount="indefinite"/></rect>'
                + mono(320, y + 36, note))
    s += bar(205, '5-hour limit', 0.64, CYAN, 'lasts about 1 h 40 m at your pace')
    s += bar(268, 'Weekly limit', 0.39, BLUE, 'lasts past the weekly reset')
    s += mono(320, 345, 'chat cache expires in 4 m · context 38% full')
    s += mono(320, 368, 'tokens and what they would cost on the API')
    s += wire('M700 265 H730', 1.6, -0.5)
    # auto-continue
    s += card(730, 140, 240, 250)
    s += t(750, 170, 'Auto-continue', size=15, weight=700)
    s += f'<path d="M762 200 V350" stroke="{WIRE}" stroke-width="2"/>'
    s += wire('M762 200 V350', 6, 0, CYAN, base=False)
    steps = [(RED, 'Limit reached, the chat stops'), (ORANGE, 'Counts down to the reset'),
             (GREEN, 'The limit resets'), (CYAN, 'Claude continues the task')]
    for i, (col, label) in enumerate(steps):
        y = 200 + i * 50
        s += f'<circle cx="762" cy="{y}" r="7" fill="{DEEP}" stroke="{col}" stroke-width="2"/>'
        s += f'<circle cx="762" cy="{y}" r="4" fill="{col}">{blink(6, i * 0.25, 1)}</circle>'
        s += t(780, y + 5, label, size=12, fill=TEXT)
    return s


# ---------------------------------------------------------------- Knob Hub
def knob(cx, cy, r, ticks=True, spin=None):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{CARD}" stroke="{EDGE}" stroke-width="2"/>'
    if ticks:
        lines = ''.join(
            f'<line x1="{cx}" y1="{cy - r + 5}" x2="{cx}" y2="{cy - r + 12}" stroke="{WIRE if i % 3 else MUTED}" '
            f'stroke-width="2" stroke-linecap="round" transform="rotate({i * 10} {cx} {cy})"/>' for i in range(36))
        anim = ''
        if spin:
            anim = (f'<animateTransform attributeName="transform" type="rotate" values="{spin}" '
                    f'keyTimes="0;0.30;0.36;0.63;0.69;0.96;1" dur="6s" repeatCount="indefinite"/>')
        s += f'<g>{lines}{anim}</g>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r - 22}" fill="{DEEP}" stroke="{WIRE}" stroke-width="1.5"/>'
    return s


def knobhub():
    s = header('Knob Hub', 'C (LVGL) · C# · ESP32-S3',
               'A knob you turn and touch: its firmware, Knob OS, draws the screens, and the apps run on the PC.',
               tag='IN PROGRESS')
    cx, cy = 170, 268
    rot = ';'.join(f'{a} {cx} {cy}' for a in (0, 0, 40, 40, 80, 80, 120))
    s += knob(cx, cy, 108, spin=rot)
    # three pages on the round screen, 2 s each
    clock = t(cx, cy + 6, '12:45', size=30, weight=600, anchor='middle') + mono(cx, cy + 28, 'Clock', anchor='middle')
    ad = mono(cx, cy - 34, 'AudioDesk', anchor='middle', fill=CYAN)
    for i, (h, col) in enumerate(((44, ORANGE), (30, GREEN), (52, CYAN))):
        x = cx - 30 + i * 24
        ad += f'<rect x="{x}" y="{cy - 18}" width="12" height="62" rx="6" fill="#0a2350"/><rect x="{x}" y="{cy + 44 - h}" width="12" height="{h}" rx="6" fill="{col}"/>'
    media = (mono(cx, cy - 30, 'Media', anchor='middle', fill=CYAN)
             + f'<circle cx="{cx}" cy="{cy + 4}" r="20" fill="#0a2350"/><path d="M{cx - 6} {cy - 7} L{cx + 10} {cy + 4} L{cx - 6} {cy + 15}Z" fill="{TEXT}"/>'
             + mono(cx, cy + 42, 'now playing', size=9, anchor='middle'))
    s += f'<g>{blink(6, 0, 1 / 3)}{clock}</g><g opacity="0">{blink(6, 1 / 3, 2 / 3)}{ad}</g><g opacity="0">{blink(6, 2 / 3, 1)}{media}</g>'
    s += t(cx, 400, 'Knob OS on the knob', size=12, fill=MUTED, anchor='middle')
    # link
    s += wire('M560 232 H285', 2.0, 0)
    s += wire('M285 304 H560', 2.0, -1.0, ORANGE)
    s += mono(300, 222, 'what to draw', fill=CYAN) + mono(300, 324, 'turned, pressed, touched', fill=ORANGE)
    s += mono(422, 272, 'USB or Wi-Fi', size=11, fill=TEXT, anchor='middle')
    # PC
    s += card(560, 150, 400, 235)
    s += t(580, 180, 'Knob Hub', size=16, weight=700) + mono(940, 180, 'TRAY APP ON THE PC', size=9, anchor='end', ls=2)
    apps = ['AudioDesk', 'Media', 'Counter', 'Displays', 'Timer', 'Screen']
    for i, name in enumerate(apps):
        x, y = 580 + (i % 3) * 124, 200 + (i // 3) * 70
        s += card(x, y, 112, 54, rx=8, fill=DEEP, stroke=WIRE)
        s += t(x + 14, y + 25, name, size=13, weight=600) + mono(x + 14, y + 41, 'app', size=9)
    for i, (frm, to) in ((0, (1 / 3, 2 / 3)), (1, (2 / 3, 1))):
        x = 580 + i * 124
        s += f'<rect x="{x}" y="200" width="112" height="54" rx="8" fill="none" stroke="{CYAN}" stroke-width="2" opacity="0">{blink(6, frm, to)}</rect>'
    s += mono(580, 365, 'apps are plugins: a new app needs no firmware update', size=9)
    return s


# ---------------------------------------------------------------- Knob Hub Apps
def check(x, y, col=GREEN):
    return f'<path d="M{x} {y} l4 4 l8 -9" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'


def knobapps():
    s = header('Knob Hub Apps', 'C# · KNOB HUB PLUGINS',
               "Apps for Knob Hub, released as .knobapp files that Knob Hub's Add apps window installs and updates.")
    s += card(40, 150, 230, 235)
    s += t(58, 178, 'GitHub releases', size=14, weight=600)
    for i, name in enumerate(('audiodesk', 'counter', 'displays', 'timer', 'screen')):
        y = 202 + i * 35
        s += f'<path d="M58 {y} h12 l5 5 v15 h-17z" fill="{DEEP}" stroke="{MUTED}" stroke-width="1.2"/>'
        s += mono(84, y + 15, f'{name}.knobapp', size=11, fill=TEXT)
    s += wire('M270 268 H335', 1.8)
    # Add apps window
    s += card(335, 150, 300, 235)
    s += ''.join(f'<circle cx="{353 + i * 14}" cy="168" r="4" fill="{c}"/>' for i, c in enumerate((RED, ORANGE, GREEN)))
    s += t(400, 173, 'Add apps', size=14, weight=600)
    rows = [('AudioDesk', 'installed'), ('Timer', 'update'), ('Screen', 'install')]
    for i, (name, state) in enumerate(rows):
        y = 195 + i * 60
        s += f'<rect x="351" y="{y}" width="268" height="48" rx="7" fill="{DEEP}" stroke="{WIRE}"/>'
        s += t(366, y + 22, name, size=13, weight=600)
        if state == 'installed':
            s += check(370, y + 33) + mono(388, y + 40, 'installed', size=9, fill=GREEN)
        else:
            s += mono(366, y + 39, 'from GitHub', size=9)
            s += f'<rect x="530" y="{y + 12}" width="76" height="24" rx="12" fill="none" stroke="{CYAN}" stroke-width="1.5"/>'
            s += mono(568, y + 28, state.upper(), size=10, fill=CYAN, anchor='middle', ls=1)
    # the Timer row downloads
    s += f'<rect x="440" y="276" width="70" height="4" rx="2" fill="#0a2350"/>'
    s += f'<rect x="440" y="276" width="0" height="4" rx="2" fill="{CYAN}"><animate attributeName="width" values="0;70;70" keyTimes="0;0.6;1" dur="4s" repeatCount="indefinite"/></rect>'
    s += wire('M635 268 H735', 1.8, -0.6)
    # knob running Timer
    cx, cy = 840, 268
    s += knob(cx, cy, 95)
    circ = 2 * 3.14159 * 52
    s += f'<circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="#0a2350" stroke-width="6"/>'
    s += (f'<circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{CYAN}" stroke-width="6" stroke-linecap="round" '
          f'stroke-dasharray="{circ:.1f}" transform="rotate(-90 {cx} {cy})"><animate attributeName="stroke-dashoffset" '
          f'values="0;{circ:.1f}" dur="12s" repeatCount="indefinite"/></circle>')
    s += t(cx, cy + 8, '05:00', size=22, weight=600, anchor='middle') + mono(cx, cy + 26, 'Timer', size=9, anchor='middle')
    s += t(cx, 400, 'runs in Knob Hub, shows on the knob', size=12, fill=MUTED, anchor='middle')
    return s


# ---------------------------------------------------------------- SensorPanel
def sensorpanel():
    s = header('SensorPanel', 'C# · WINDOWS',
               'Live hardware readings on a small screen, with an editor to design the panel.')
    s += card(40, 150, 190, 230)
    s += t(58, 178, 'Sensors', size=14, weight=600)
    for i, name in enumerate(('CPU', 'GPU', 'Memory', 'Drives', 'Fans', 'Framerate')):
        y = 204 + i * 29
        s += f'<circle cx="64" cy="{y - 4}" r="4" fill="{CYAN}"><animate attributeName="opacity" values="0.3;1;0.3" dur="1.6s" begin="{-i * 0.27:.2f}s" repeatCount="indefinite"/></circle>'
        s += t(78, y, name, size=13, fill=TEXT)
    s += wire('M230 265 H285', 1.8)
    s += card(285, 205, 170, 120)
    s += t(303, 235, 'SensorPanel', size=15, weight=700) + mono(303, 255, 'panel editor')
    s += mono(303, 285, 'readings from', size=9) + mono(303, 299, 'LibreHardwareMonitor', size=9) + mono(303, 313, 'and Windows', size=9)
    s += wire('M455 265 H520', 1.8, -0.6)
    # the small screen
    s += card(520, 140, 425, 245, rx=12, fill='#050a16')
    s += f'<rect x="534" y="154" width="397" height="217" rx="6" fill="{DEEP}"/>'
    def gauge(cx, cy, col, label, vals):
        c = 2 * 3.14159 * 34
        offs = ';'.join(f'{c * (1 - v):.1f}' for v in vals)
        return (f'<circle cx="{cx}" cy="{cy}" r="34" fill="none" stroke="#0a2350" stroke-width="8"/>'
                f'<circle cx="{cx}" cy="{cy}" r="34" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" '
                f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{c * (1 - vals[0]):.1f}" transform="rotate(-90 {cx} {cy})">'
                f'<animate attributeName="stroke-dashoffset" values="{offs}" dur="6s" calcMode="spline" '
                f'keySplines="{";".join(["0.45 0 0.55 1"] * (len(vals) - 1))}" repeatCount="indefinite"/></circle>'
                + mono(cx, cy + 4, label, size=11, fill=TEXT, anchor='middle'))
    s += gauge(600, 225, CYAN, 'CPU', (0.42, 0.78, 0.55, 0.42))
    s += gauge(705, 225, ORANGE, 'GPU', (0.86, 0.64, 0.92, 0.86))
    s += mono(790, 190, 'FPS', size=10) + t(790, 222, '144', size=30, weight=700)
    s += mono(790, 248, 'GPU 64°C', size=10)
    s += f'<rect x="790" y="256" width="120" height="6" rx="3" fill="#0a2350"/><rect x="790" y="256" width="77" height="6" rx="3" fill="{GREEN}"/>'
    # scrolling history graph
    pts = []
    import math
    for i in range(0, 721, 12):
        v = 0.5 + 0.28 * math.sin(i / 360 * 2 * math.pi * 3) + 0.15 * math.sin(i / 360 * 2 * math.pi * 7)
        pts.append(f'{550 + i},{355 - v * 50:.1f}')
    s += f'<clipPath id="spclip"><rect x="550" y="290" width="365" height="70"/></clipPath>'
    s += f'<line x1="550" y1="355" x2="915" y2="355" stroke="{WIRE}"/>'
    s += (f'<g clip-path="url(#spclip)"><g><polyline points="{" ".join(pts)}" fill="none" stroke="{CYAN}" stroke-width="2"/>'
          f'<animateTransform attributeName="transform" type="translate" values="0 0;-360 0" dur="6s" repeatCount="indefinite"/></g></g>')
    s += mono(550, 286, 'CPU load, last minute', size=9)
    s += t(732, 405, '3.5" USB display · HDMI screen · picture file', size=12, fill=MUTED, anchor='middle')
    return s


# ---------------------------------------------------------------- OmniOS
def omnios():
    s = header('OmniOS', 'C++20 · QT 6 / QML · ARCH LINUX',
               'A gaming OS on Arch Linux: it boots from USB into a controller-friendly Game Mode.', tag='IN PROGRESS')
    s += card(40, 150, 230, 165)
    s += t(58, 178, 'Boot menu', size=14, weight=600) + mono(250, 178, 'USB', size=9, anchor='end', ls=2)
    items = ('Try OmniOS', 'Install OmniOS', 'Try in Game Mode')
    s += (f'<rect x="54" y="192" width="202" height="30" rx="6" fill="#0a2350" stroke="{CYAN}" stroke-width="1.5">'
          f'<animate attributeName="y" values="192;192;228;228;264;264" keyTimes="0;0.3;0.36;0.63;0.69;1" dur="6s" repeatCount="indefinite"/></rect>')
    for i, name in enumerate(items):
        s += t(68, 212 + i * 36, name, size=13, fill=TEXT)
    # build chain
    s += mono(40, 345, 'BUILT AND TESTED', size=9, ls=2)
    for i, name in enumerate(('Docker', 'ISO', 'QEMU')):
        x = 40 + i * 82
        s += card(x, 356, 66, 30, rx=7, fill=DEEP, stroke=WIRE) + mono(x + 33, 375, name, size=10, fill=TEXT, anchor='middle')
    s += wire('M106 371 H122', 1.2, 0, CYAN) + wire('M188 371 H204', 1.2, -0.6, CYAN)
    s += wire('M270 232 H320', 1.8)
    # Game Mode screen
    s += card(320, 140, 630, 250, rx=12, fill='#050a16')
    s += t(345, 175, 'Game Mode', size=16, weight=700)
    s += t(470, 175, 'Games', size=13, fill=CYAN) + f'<rect x="470" y="181" width="40" height="2" fill="{CYAN}"/>' + t(530, 175, 'Apps', size=13, fill=MUTED)
    tiles = [('Linux', 'native', BLUE), ('Windows', 'Steam + Proton', PURPLE), ('Console', 'emulator', ORANGE),
             ('Linux', 'native', BLUE), ('Windows', 'Steam + Proton', PURPLE)]
    for i, (a, b, col) in enumerate(tiles):
        x = 345 + i * 118
        s += f'<rect x="{x}" y="200" width="104" height="132" rx="10" fill="{CARD}" stroke="{WIRE}"/>'
        s += f'<rect x="{x + 8}" y="208" width="88" height="70" rx="6" fill="{col}" opacity="0.35"/>'
        s += t(x + 10, 300, a, size=13, weight=600) + mono(x + 10, 318, b, size=9)
    sel = ';'.join(str(345 + i * 118 - 4) for i in (0, 0, 1, 1, 2, 2, 3, 3, 0))
    s += (f'<rect x="341" y="196" width="112" height="140" rx="12" fill="none" stroke="{CYAN}" stroke-width="2.5" filter="url(#glow)">'
          f'<animate attributeName="x" values="{sel}" keyTimes="0;0.2;0.25;0.45;0.5;0.7;0.75;0.95;1" dur="6s" repeatCount="indefinite"/></rect>')
    s += (f'<circle cx="352" cy="362" r="9" fill="none" stroke="{GREEN}" stroke-width="1.5"/>' + mono(352, 366, 'A', size=10, fill=GREEN, anchor='middle')
          + t(368, 367, 'Play', size=12, fill=MUTED)
          + f'<circle cx="420" cy="362" r="9" fill="none" stroke="{RED}" stroke-width="1.5"/>' + mono(420, 366, 'B', size=10, fill=RED, anchor='middle')
          + t(436, 367, 'Back', size=12, fill=MUTED))
    s += mono(925, 367, 'library from ~/Games and Steam', size=10, anchor='end')
    return s


# ---------------------------------------------------------------- Netflix 5.1
def netflix():
    s = header('Netflix 5.1 Surround for Edge', 'JAVASCRIPT · BROWSER EXTENSION',
               'Netflix plays in stereo on desktop. This Edge extension unlocks its 5.1 surround audio, in Edge and the Netflix app.')
    s += card(40, 150, 230, 235)
    s += t(58, 178, 'Audio', size=14, weight=600)
    rows = [('English', False), ('English (5.1)', True), ('Hindi (5.1)', False), ('Tamil (5.1)', False)]
    for i, (name, on) in enumerate(rows):
        y = 192 + i * 46
        s += f'<rect x="54" y="{y}" width="202" height="36" rx="6" fill="{"#0a2350" if on else DEEP}" stroke="{CYAN if on else WIRE}"/>'
        s += t(70, y + 23, name, size=13, fill=TEXT if on else MUTED)
        if on:
            s += check(230, y + 17, CYAN)
    s += wire('M270 268 H330', 1.8)
    s += card(330, 213, 175, 110)
    s += (f'<path d="M350 245 h10 a6 6 0 0 1 12 0 h10 v10 a6 6 0 0 1 0 12 v10 h-32z" fill="none" stroke="{CYAN}" stroke-width="2" stroke-linejoin="round"/>')
    s += t(394, 252, '5.1 Surround', size=14, weight=700) + mono(394, 270, 'for Netflix', size=10)
    s += mono(350, 305, 'adds the 5.1 tracks', size=10, fill=CYAN)
    s += wire('M505 268 H570', 1.8, -0.6)
    # room, seen from above
    s += card(570, 140, 380, 250, rx=14)
    s += mono(590, 165, '2.0', size=11, fill=MUTED) + mono(616, 165, '→', size=11, fill=MUTED) + mono(636, 165, '5.1', size=11, fill=CYAN, weight=700)
    lx, ly = 760, 290
    s += f'<circle cx="{lx}" cy="{ly}" r="13" fill="#0a2350" stroke="{MUTED}" stroke-width="1.5"/><path d="M{lx - 6} {ly - 12} h12" stroke="{MUTED}" stroke-width="2"/>'
    s += mono(lx, ly + 30, 'you', size=9, anchor='middle')
    spk = [('L', 650, 195), ('C', 760, 180), ('R', 870, 195), ('LFE', 890, 260), ('SL', 625, 345), ('SR', 895, 345)]
    for i, (name, x, y) in enumerate(spk):
        b = -i * 0.33
        s += (f'<circle cx="{x}" cy="{y}" r="14" fill="none" stroke="{CYAN}" stroke-width="1.5">'
              f'<animate attributeName="r" values="14;34" dur="2s" begin="{b:.2f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0.7;0" dur="2s" begin="{b:.2f}s" repeatCount="indefinite"/></circle>')
        s += f'<rect x="{x - 12}" y="{y - 12}" width="24" height="24" rx="6" fill="{DEEP}" stroke="{CYAN}" stroke-width="1.5"/>'
        s += mono(x, y + 4, name, size=9 if len(name) > 2 else 10, fill=TEXT, anchor='middle')
    return s


SLIDES = [audiodesk, castdesk, headroom, knobhub, knobapps, sensorpanel, omnios, netflix]

# Clickable tiles under the carousel: each is one banner card, cut out with its icon animation.
TILES = ['audiodesk', 'castdesk', 'headroom', 'knobhub', 'knobhub-apps', 'sensorpanel', 'omnios', 'netflix-51']
CARD_TITLES = {'AudioDesk': 'audiodesk', 'CastDesk': 'castdesk', 'Headroom': 'headroom', 'Knob Hub': 'knobhub',
               'Knob Hub Apps': 'knobhub-apps', 'SensorPanel': 'sensorpanel', 'OmniOS': 'omnios', '5.1 Surround': 'netflix-51'}


def build_tiles(repo, bdefs, bbody):
    """A banner card starts at its 220x80 rect and runs until the next card's rect or a group tag."""
    lines = bbody.splitlines()
    card = re.compile(r'<rect x="(\d+)" y="(\d+)" width="220" height="80"')
    starts = [i for i, ln in enumerate(lines) if card.match(ln)]
    out = Path(repo) / 'tiles'
    out.mkdir(exist_ok=True)
    made = set()
    for n, i in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(lines)
        block = []
        for ln in lines[i:end]:
            if ln.startswith('<g') or ln.startswith('</g>'):
                break
            block.append(ln)
        x, y = map(int, card.match(lines[i]).groups())
        title = re.search(r'font-size="17" font-weight="700" fill="#eaf2ff">([^<]+)</text>', ''.join(block)).group(1)
        name = CARD_TITLES[title]
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 224 84" width="224" height="84">'
               f'<title>{esc(title)}</title><defs>{bdefs}</defs><g transform="translate({2 - x} {2 - y})">'
               + '\n'.join(block) + '</g></svg>\n')
        (out / f'{name}.svg').write_text(svg, encoding='utf-8', newline='\n')
        made.add(name)
    missing = set(TILES) - made
    if missing:
        raise SystemExit(f'no banner card found for: {", ".join(sorted(missing))}')
    print(f'{out}: {len(made)} tiles')


USER = 'Shyam-Sangeeth'
STATS = 'tools/stats.json'


def fetch_stats():
    """Followers, and stars on the public repositories the user owns (forks left out), from the GitHub API."""
    import json, os, urllib.request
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


def stats_badges(st):
    """Two pills under the name on the banner slide."""
    def pill(x, icon, num, word):
        return (f'<rect x="{x}" y="350" width="132" height="30" rx="15" fill="{CARD}" stroke="{EDGE}" stroke-width="1.5"/>' + icon
                + t(x + 38, 370, str(num), size=15, weight=700) + mono(x + 40 + len(str(num)) * 9, 369, word, size=11))
    star = (f'<path d="M386 355.5 l3.1 6.3 6.9 1 -5 4.9 1.2 6.9 -6.2 -3.3 -6.2 3.3 1.2 -6.9 -5 -4.9 6.9 -1z" fill="{ORANGE}">'
            f'<animate attributeName="opacity" values="1;0.55;1" dur="2.4s" repeatCount="indefinite"/></path>')
    person = (f'<circle cx="530" cy="361" r="4.5" fill="none" stroke="{CYAN}" stroke-width="1.8"/>'
              f'<path d="M521.5 375 a8.5 7 0 0 1 17 0" fill="none" stroke="{CYAN}" stroke-width="1.8" stroke-linecap="round"/>')
    s_word = 'star' if st['stars'] == 1 else 'stars'
    f_word = 'follower' if st['followers'] == 1 else 'followers'
    return pill(362, star, st['stars'], s_word) + pill(506, person, st['followers'], f_word)


def banner_parts(path):
    src = Path(path).read_text(encoding='utf-8')
    inner = re.search(r'<svg[^>]*>(.*)</svg>', src, re.S).group(1).strip()
    defs = re.search(r'<defs>(.*?)</defs>', inner, re.S).group(1)
    body = re.sub(r'<defs>.*?</defs>', '', inner, count=1, flags=re.S)
    return defs, body


def keyframes(name, step, n, last_to):
    """CSS keyframes: hold each slide, then ease to the next; the last move goes to `last_to`."""
    total = n * (HOLD + MOVE)
    ease = 'cubic-bezier(0.65,0,0.35,1)'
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
    build_tiles(repo, bdefs, bbody)
    import json
    stats_file = Path(repo) / STATS
    if fetch:
        stats = fetch_stats()
        stats_file.write_text(json.dumps(stats, indent=2) + '\n', encoding='utf-8', newline='\n')
    else:
        stats = json.loads(stats_file.read_text(encoding='utf-8'))
    print(f'stats: {stats["stars"]} stars, {stats["followers"]} followers')
    bbody += stats_badges(stats)
    defs = bdefs + (f'<pattern id="cg" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M25 0H0V25" fill="none" '
                    f'stroke="#0f1f3c" stroke-width="0.6"/></pattern><clipPath id="view"><rect width="{W}" height="{H}"/></clipPath>')
    slides = [f'<g>{frame()}{fn()}</g>' for fn in SLIDES]
    n = len(slides) + 1  # banner + projects
    strip_kf, total = keyframes('strip', -W, n, -W * n)
    dot_gap = 16
    pill_kf, _ = keyframes('pill', dot_gap, n, 0)
    style = (f'<style>{strip_kf}{pill_kf}.strip{{animation:strip {total:.1f}s infinite}}'
             f'.pill{{animation:pill {total:.1f}s infinite}}</style>')
    # No prefers-reduced-motion rule: the banner's own animations ignore it too, and with Windows'
    # animation effects off the carousel would never leave the banner.
    strip = f'<g id="banner">{bbody}</g>'
    for i, sl in enumerate(slides, 1):
        strip += f'<g transform="translate({i * W} 0)">{sl}</g>'
    strip += f'<use href="#banner" x="{n * W}"/>'
    x0 = W / 2 - (n - 1) * dot_gap / 2
    dots = ''.join(f'<circle cx="{x0 + i * dot_gap:.0f}" cy="424" r="3" fill="#24477a"/>' for i in range(n))
    dots += f'<g class="pill"><rect x="{x0 - 8:.0f}" y="421" width="16" height="6" rx="3" fill="{CYAN}"/></g>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
           f'<title>Shyam Sangeeth: the banner, then an animated diagram of each project</title>\n{style}\n<defs>{defs}</defs>\n'
           f'<rect width="{W}" height="{H}" fill="{BG}"/>\n<g clip-path="url(#view)"><g class="strip">{strip}</g></g>\n{dots}\n</svg>\n')
    out = Path(repo) / 'projects-carousel.svg'
    out.write_text(svg, encoding='utf-8', newline='\n')
    print(f'{out}: {len(svg.encode()) / 1024:.0f} KB, {n} slides, {total:.1f} s loop')
    if slides_to:
        for i, sl in enumerate(slides, 1):
            one = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}</defs>{sl}</svg>')
            Path(slides_to, f'slide-{i}.svg').write_text(one, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    args = sys.argv[1:]
    to = None
    if '--slides-to' in args:
        to = args[args.index('--slides-to') + 1]
    build(args[0], to, fetch='--stats' in args)
