"""Grafická vrstva: notifikace UNKNOWN NUMBER, displej mobilu, titulky, finální karta.

Šablona je neměnná pro celou sérii — to je podpis značky v gridu.
Signální oranžová se používá JEN tady.
"""

import math

SIGNAL = '#f26b2a'
CARD = '#f7f4ee'
INK = '#1b1714'
CIRCLED = {1: '①', 2: '②', 3: '③', 4: '④', 5: '⑤', 6: '⑥'}


def _esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def _wrap(text, n=30):
    out, line = [], ''
    for w in text.split():
        if len(line) + len(w) + 1 > n and line:
            out.append(line)
            line = w
        else:
            line = (line + ' ' + w).strip()
    if line:
        out.append(line)
    return out


# ---------------------------------------------------------------- karta pravidla

def rule_card(num, text, clock, w=1080, h=1920, y=250, appear=1.0):
    """Notifikace přes scénu. appear 0..1 = naskakování."""
    a = max(0.0, min(1.0, appear))
    e = 1 - (1 - a) ** 3
    dy = (1 - e) * 60
    op = e
    cw, cx = 880, (w - 880) / 2
    lines = _wrap(text, 26)
    ch = 150 + len(lines) * 72

    g = ['<g opacity="%.3f" transform="translate(0,%.1f)">' % (op, dy)]
    g.append('<rect x="%.0f" y="%.0f" width="%d" height="%d" rx="26" '
             'fill="#000" opacity="0.28"/>' % (cx + 8, y + 10, cw, ch))
    g.append('<rect x="%.0f" y="%.0f" width="%d" height="%d" rx="26" fill="%s"/>'
             % (cx, y, cw, ch, CARD))
    g.append('<path d="M%.0f,%.0f h%d a26,26 0 0 1 26,26 v38 h-%d v-38 '
             'a26,26 0 0 1 26,-26 Z" fill="%s"/>'
             % (cx + 26, y, cw - 52, cw, SIGNAL))
    g.append('<rect x="%.0f" y="%.0f" width="%d" height="26" fill="%s"/>'
             % (cx, y + 38, cw, SIGNAL))
    g.append('<text x="%.0f" y="%.0f" font-family="Arial Black, Arial, sans-serif" '
             'font-size="34" font-weight="900" fill="#fff" letter-spacing="2">'
             '⚠ UNKNOWN NUMBER</text>' % (cx + 34, y + 52))
    g.append('<text x="%.0f" y="%.0f" font-family="Arial, sans-serif" '
             'font-size="34" font-weight="700" fill="#fff" text-anchor="end">%s</text>'
             % (cx + cw - 34, y + 52, clock))
    g.append('<text x="%.0f" y="%.0f" font-family="Arial Black, Arial, sans-serif" '
             'font-size="76" font-weight="900" fill="%s">RULE %s</text>'
             % (cx + 34, y + 148, INK, CIRCLED.get(num, str(num))))
    for i, ln in enumerate(lines):
        g.append('<text x="%.0f" y="%.0f" font-family="Arial, sans-serif" '
                 'font-size="56" font-weight="700" fill="%s">%s</text>'
                 % (cx + 34, y + 222 + i * 72, INK, _esc(ln)))
    g.append('</g>')
    return ''.join(g)


# ---------------------------------------------------------------- displej mobilu

def phone(x, y, scale=1.0, clock='07:12', date='Tuesday, November 24',
          msgs=(), typing=False, sent=None, rot=0.0, glow=1.0):
    """Zamčená obrazovka s hodinami a výpisem zpráv. msgs = [(num, text, time)]"""
    pw, ph = 420, 860
    g = ['<g transform="translate(%.1f,%.1f) rotate(%.2f) scale(%.4f) '
         'translate(%.1f,%.1f)">' % (x, y, rot, scale, -pw / 2, -ph / 2)]
    g.append('<rect x="-16" y="-16" width="%d" height="%d" rx="58" fill="#0d0d10" '
             'stroke="#2a2a30" stroke-width="7"/>' % (pw + 32, ph + 32))
    g.append('<defs><linearGradient id="scr" x1="0" y1="0" x2="0" y2="1">'
             '<stop offset="0%%" stop-color="#2b2340"/>'
             '<stop offset="60%%" stop-color="#53324a"/>'
             '<stop offset="100%%" stop-color="#9c5a52"/></linearGradient></defs>')
    g.append('<rect width="%d" height="%d" rx="44" fill="url(#scr)"/>' % (pw, ph))
    g.append('<text x="%d" y="128" font-family="Arial, sans-serif" font-size="96" '
             'font-weight="300" fill="#fff" text-anchor="middle" opacity="%.2f">%s</text>'
             % (pw / 2, glow, clock))
    g.append('<text x="%d" y="168" font-family="Arial, sans-serif" font-size="26" '
             'fill="#e7dfe0" text-anchor="middle" opacity="0.85">%s</text>'
             % (pw / 2, _esc(date)))

    yy = 214
    for num, text, tm in msgs[-5:]:
        lines = _wrap(text, 28)
        bh = 54 + len(lines) * 26
        g.append('<rect x="18" y="%d" width="%d" height="%d" rx="18" fill="#f4f1ea" '
                 'opacity="0.95"/>' % (yy, pw - 36, bh))
        g.append('<text x="34" y="%d" font-family="Arial, sans-serif" font-size="17" '
                 'font-weight="700" fill="%s">UNKNOWN NUMBER</text>' % (yy + 26, SIGNAL))
        g.append('<text x="%d" y="%d" font-family="Arial, sans-serif" font-size="16" '
                 'fill="#8a8178" text-anchor="end">%s</text>' % (pw - 34, yy + 26, tm))
        for i, ln in enumerate(lines):
            g.append('<text x="34" y="%d" font-family="Arial, sans-serif" '
                     'font-size="21" font-weight="700" fill="#15110f">%s</text>'
                     % (yy + 50 + i * 26, _esc(('RULE %s  ' % CIRCLED.get(num, num))
                                               if (i == 0 and num) else '') + _esc(ln)))
        yy += bh + 12

    if sent:
        g.append('<rect x="%d" y="%d" width="%d" height="52" rx="22" fill="#2f7cf6"/>'
                 % (pw - 36 - 230, yy, 230))
        g.append('<text x="%d" y="%d" font-family="Arial, sans-serif" font-size="23" '
                 'fill="#fff" text-anchor="middle">%s</text>'
                 % (pw - 36 - 115, yy + 33, _esc(sent)))
        yy += 64
    if typing:
        g.append('<rect x="18" y="%d" width="112" height="48" rx="22" fill="#e9e4dc" '
                 'opacity="0.95"/>' % yy)
        for i in range(3):
            g.append('<circle cx="%d" cy="%d" r="7" fill="#7e7569"/>'
                     % (40 + i * 26, yy + 24))
    g.append('</g>')
    return ''.join(g)


# ---------------------------------------------------------------- titulky

def subtitle(text, w=1080, h=1920, y=1430, size=58, color='#ffffff', emph=False):
    if not text:
        return ''
    lines = _wrap(text, 30)
    col = SIGNAL if emph else color
    g = ['<g>']
    for i, ln in enumerate(lines):
        yy = y + i * (size + 14)
        g.append('<text x="%d" y="%d" font-family="Arial Black, Arial, sans-serif" '
                 'font-size="%d" font-weight="900" text-anchor="middle" '
                 'fill="none" stroke="#000" stroke-width="12" stroke-linejoin="round" '
                 'opacity="0.78">%s</text>' % (w / 2, yy, size, _esc(ln)))
        g.append('<text x="%d" y="%d" font-family="Arial Black, Arial, sans-serif" '
                 'font-size="%d" font-weight="900" text-anchor="middle" fill="%s">%s</text>'
                 % (w / 2, yy, size, col, _esc(ln)))
    g.append('</g>')
    return ''.join(g)


def fade(amount, w=1080, h=1920, color='#000'):
    if amount <= 0.001:
        return ''
    return ('<rect width="%d" height="%d" fill="%s" opacity="%.3f"/>'
            % (w, h, color, min(1.0, amount)))


# ---------------------------------------------------------------- POV tělo

def pov_lap(w=1080, h=1920, pants='#262a33', jacket='#33506b', skin='#c98f63',
            hold=None, hand_lift=0.0, t=0.0, ink='#211a16'):
    """Vlastní klín a ruce zespodu obrazu — kotva prvního pohledu.

    hold = SVG telefonu (vykreslí se mezi dlaněmi) nebo None.
    """
    iw = 7.0
    br = math.sin(t * 2.0) * 4.0                      # dýchání
    knee_y = h * 0.735 + br
    g = ['<g stroke="%s" stroke-width="%.1f" stroke-linejoin="round" '
         'stroke-linecap="round">' % (ink, iw)]

    # stehna
    for sgn in (-1, 1):
        cx = w * 0.5 + sgn * w * 0.225
        g.append('<path d="M%.0f,%.0f Q%.0f,%.0f %.0f,%.0f L%.0f,%.0f '
                 'Q%.0f,%.0f %.0f,%.0f Z" fill="%s"/>'
                 % (cx - w * 0.195, h + 20,
                    cx - w * 0.175, knee_y + 40, cx - w * 0.135, knee_y,
                    cx + w * 0.135, knee_y,
                    cx + w * 0.175, knee_y + 40, cx + w * 0.195, h + 20, pants))
    # lem bundy přes klín
    g.append('<path d="M%.0f,%.0f Q%.0f,%.0f %.0f,%.0f L%.0f,%.0f Z" fill="%s"/>'
             % (-20, h + 20, w * 0.5, h * 0.905 + br, w + 20, h + 20,
                w + 20, h + 20, jacket))

    # předloktí a dlaně
    px, py = w * 0.5, h * 0.60 + br - hand_lift
    for sgn in (-1, 1):
        sx = w * 0.5 + sgn * w * 0.40
        g.append('<path d="M%.0f,%.0f Q%.0f,%.0f %.0f,%.0f" fill="none" '
                 'stroke="%s" stroke-width="%.0f" stroke-linecap="round"/>'
                 % (sx, h + 30, sx - sgn * w * 0.02, h * 0.86,
                    px + sgn * w * 0.105, py + h * 0.055, ink, 118))
        g.append('<path d="M%.0f,%.0f Q%.0f,%.0f %.0f,%.0f" fill="none" '
                 'stroke="%s" stroke-width="%.0f" stroke-linecap="round"/>'
                 % (sx, h + 30, sx - sgn * w * 0.02, h * 0.86,
                    px + sgn * w * 0.105, py + h * 0.055, skin, 104))
        # rukáv
        g.append('<path d="M%.0f,%.0f Q%.0f,%.0f %.0f,%.0f" fill="none" '
                 'stroke="%s" stroke-width="%.0f"/>'
                 % (sx, h + 30, sx - sgn * w * 0.012, h * 0.95,
                    sx - sgn * w * 0.022, h * 0.90, jacket, 126))

    if hold:
        g.append(hold)

    # prsty přes hrany telefonu
    for sgn in (-1, 1):
        hx = px + sgn * w * 0.105
        hy = py + h * 0.052
        for i in range(3):
            fy = hy - h * 0.028 + i * h * 0.028
            g.append('<path d="M%.0f,%.0f q%.0f,%.0f %.0f,%.0f" fill="none" '
                     'stroke="%s" stroke-width="%.0f" stroke-linecap="round"/>'
                     % (hx + sgn * 22, fy, -sgn * 26, -5, -sgn * 46, 2, skin, 21))
            g.append('<path d="M%.0f,%.0f q%.0f,%.0f %.0f,%.0f" fill="none" '
                     'stroke="%s" stroke-width="%.0f" stroke-linecap="round" '
                     'opacity="0.55"/>'
                     % (hx + sgn * 22, fy + 11, -sgn * 26, -5, -sgn * 46, 2, ink, 2.5))
    g.append('</g>')
    return ''.join(g)


# ---------------------------------------------------------------- finální papír

def manifest(w=1080, h=1920, choice=True, appear=1.0, t=0.0):
    """Manifest linky ve štěrku + volba. Rekvizita ze světa příběhu."""
    a = max(0.0, min(1.0, appear))
    pw, ph = 760, 1180
    px, py = (w - pw) / 2, 300
    tilt = -2.2 + math.sin(t * 0.7) * 0.25
    g = ['<g opacity="%.3f" transform="rotate(%.2f %d %d)">' % (a, tilt, w / 2, h / 2)]
    g.append('<rect x="%.0f" y="%.0f" width="%d" height="%d" fill="#000" '
             'opacity="0.25"/>' % (px + 12, py + 14, pw, ph))
    g.append('<rect x="%.0f" y="%.0f" width="%d" height="%d" fill="#f3efe3" '
             'stroke="#cfc7b5" stroke-width="3"/>' % (px, py, pw, ph))
    F = 'Courier New, Courier, monospace'

    def line(y, txt, size=30, bold=False, anchor='middle', x=None, fill='#201b16'):
        g.append('<text x="%.0f" y="%.0f" font-family="%s" font-size="%d" '
                 'font-weight="%s" fill="%s" text-anchor="%s" letter-spacing="2">%s</text>'
                 % (x if x is not None else w / 2, y, F, size,
                    '700' if bold else '400', fill, anchor, _esc(txt)))

    line(py + 72, 'ROUTE 9 - MORNING', 34, True)
    line(py + 116, '24 SEATS   23 RIDERS', 26)
    line(py + 152, 'REAR DOOR OPENED 07:31 - SEAT 14', 22)
    g.append('<path d="M%.0f,%.0f L%.0f,%.0f" stroke="#b9b1a0" stroke-width="3" '
             'stroke-dasharray="10 10"/>' % (px + 40, py + 184, px + pw - 40, py + 184))
    line(py + 258, 'WHO GETS OFF', 54, True)
    line(py + 320, 'NEXT?', 54, True)
    g.append('<path d="M%.0f,%.0f L%.0f,%.0f" stroke="#b9b1a0" stroke-width="3" '
             'stroke-dasharray="10 10"/>' % (px + 40, py + 366, px + pw - 40, py + 366))

    if choice:
        for i, (lab, sub) in enumerate((
                ('RUN TO THE BUS', 'the little ones are still on it'),
                ('WALK AWAY', 'nobody will believe you'))):
            yy = py + 440 + i * 190
            g.append('<rect x="%.0f" y="%.0f" width="56" height="56" fill="%s" '
                     'stroke="#201b16" stroke-width="4"/>' % (px + 56, yy - 42, SIGNAL))
            line(yy, lab, 40, True, anchor='start', x=px + 136)
            line(yy + 44, '- ' + sub, 22, anchor='start', x=px + 136, fill='#5c5347')
        g.append('<path d="M%.0f,%.0f L%.0f,%.0f" stroke="#b9b1a0" stroke-width="3" '
                 'stroke-dasharray="10 10"/>'
                 % (px + 40, py + 830, px + pw - 40, py + 830))
        line(py + 898, 'PART 2 - YOU DECIDE.', 36, True)
        line(py + 946, 'MOST LIKED COMMENT DECIDES.', 24)
        g.append('<path d="M%.0f,%.0f l40,0 l-20,34 Z" fill="%s"/>'
                 % (w / 2 - 20, py + 986, SIGNAL))
    for i in range(46):
        g.append('<rect x="%.0f" y="%.0f" width="%d" height="60" fill="#201b16"/>'
                 % (px + 120 + i * 11, py + 1046, 3 + (i % 3) * 2))
    line(py + 1148, 'SEAT 14 - PART 1 OF 5', 24, True)
    g.append('</g>')
    return ''.join(g)


def clipboard_text(px, py, scale=1.0, rot=-6.0):
    """Text na klipboardu na palubce."""
    F = 'Courier New, Courier, monospace'
    g = ['<g transform="translate(%.1f,%.1f) rotate(%.1f) scale(%.3f)">'
         % (px, py, rot, scale)]
    g.append('<text x="0" y="0" font-family="%s" font-size="46" font-weight="700" '
             'fill="#2b241c" text-anchor="middle">ROUTE 9</text>' % F)
    g.append('<text x="0" y="62" font-family="%s" font-size="36" fill="#2b241c" '
             'text-anchor="middle">24 SEATS</text>' % F)
    g.append('<text x="0" y="118" font-family="%s" font-size="44" font-weight="700" '
             'fill="#8a2f22" text-anchor="middle">23 RIDERS</text>' % F)
    g.append('</g>')
    return ''.join(g)
