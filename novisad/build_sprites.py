"""Novi Sad style: icon set -> MapLibre sprites (light + dark, @1x and @2x) + a preview sheet.

Every POI icon is one glyph on a 24-unit grid, drawn white inside a category-coloured badge.
Run inside the QGIS Python env (needs PyQt5.QtSvg):  o4w.cmd python build_sprites.py <outdir>
"""
import json, math, os, sys
from PyQt5.QtCore import QByteArray, QRectF, Qt
from PyQt5.QtGui import QImage, QPainter, QColor, QFont
from PyQt5.QtSvg import QSvgRenderer
from PyQt5.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv[:1])
OUT = sys.argv[1] if len(sys.argv) > 1 else 'sprites'
os.makedirs(OUT, exist_ok=True)

# category colours: one hue per group, equal-ish lightness so no group shouts
CAT = {
    'culture':   '#7b5aa6',
    'heritage':  '#99693a',
    'leisure':   '#2b8a78',
    'education': '#9a7b22',
    'health':    '#c4473f',
    'food':      '#d6762a',
    'shop':      '#bc5386',
    'lodging':   '#4a6fa8',
    'transport': '#4d5b6b',
}


def star(cx=12, cy=12, r1=6.2, r2=2.7):
    pts = []
    for i in range(10):
        r = r1 if i % 2 == 0 else r2
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}")
    return 'M' + ' L'.join(pts) + 'Z'


W = 'fill="#fff"'
WS = 'fill="none" stroke="#fff" stroke-width="1.4" stroke-linecap="round"'
GLYPH = {
    'museum': ('culture', f'<path {W} d="M12 5.8 18.2 9.3H5.8Z M6.6 10.2h1.7v5.4H6.6z M9.4 10.2h1.7v5.4H9.4z M12.9 10.2h1.7v5.4h-1.7z M15.7 10.2h1.7v5.4h-1.7z M5.8 16.3h12.4v1.7H5.8z"/>'),
    'theatre': ('culture', f'<path {W} fill-rule="evenodd" d="M6.8 6.8h10.4v4.4c0 3.6-2.5 6.6-5.2 6.6s-5.2-3-5.2-6.6z M8.9 9.9a1.2 1.2 0 1 0 2.4 0a1.2 1.2 0 1 0-2.4 0z M12.7 9.9a1.2 1.2 0 1 0 2.4 0a1.2 1.2 0 1 0-2.4 0z M9.4 12.9q2.6 2.9 5.2 0q-2.6 1.3-5.2 0z"/>'),
    'library': ('culture', f'<path {W} d="M5.4 7.6q3.4-1.1 6 .7v9.2q-2.6-1.6-6-.6z M12.6 8.3q2.6-1.8 6-.7v9.3q-3.4-1-6 .6z"/>'),
    'worship': ('heritage', f'<path {W} fill-rule="evenodd" d="M11.25 5.2h1.5v1.5h1.5v1.5h-1.5v1.4l4.2 3.1v5.6H7.05v-5.6l4.2-3.1V8.2h-1.5V6.7h1.5z M11 14.3h2v4h-2z"/>'),
    'monument': ('heritage', f'<path {W} d="M11 5.6h2l1.1 9.4H9.9z M8 15.7h8v2.3H8z"/>'),
    'castle': ('heritage', f'<path {W} fill-rule="evenodd" d="M6.6 6.6h2.1v2h1.6v-2h3.4v2h1.6v-2h2.1v11.4H6.6z M10.8 14.2a1.2 1.2 0 0 1 2.4 0V18h-2.4z"/>'),
    'attraction': ('leisure', f'<path {W} d="{star()}"/>'),
    'viewpoint': ('leisure', f'<path {W} fill-rule="evenodd" d="M5.2 12q6.8-7.6 13.6 0q-6.8 7.6-13.6 0z M9.6 12a2.4 2.4 0 1 0 4.8 0a2.4 2.4 0 1 0-4.8 0z"/>'),
    'university': ('education', f'<path {W} d="M12 6.4 19 9.8 12 13.2 5 9.8Z M8 11.6v3q4 2.6 8 0v-3l-4 2z"/><path {WS} d="M17.8 10.4v4"/>'),
    'school': ('education', f'<path {W} d="M5.4 7.6q3.4-1.1 6 .7v9.2q-2.6-1.6-6-.6z M12.6 8.3q2.6-1.8 6-.7v9.3q-3.4-1-6 .6z"/>'),
    'hospital': ('health', f'<path {W} d="M10.4 6.2h3.2v4.2h4.2v3.2h-4.2v4.2h-3.2v-4.2H6.2v-3.2h4.2z"/>'),
    'pharmacy': ('health', f'<g transform="rotate(-45 12 12)"><path {W} d="M8.6 9.4h3.4v5.2H8.6a2.6 2.6 0 0 1 0-5.2z"/><path fill="#fff" fill-opacity=".55" d="M12 9.4h3.4a2.6 2.6 0 0 1 0 5.2H12z"/></g>'),
    'restaurant': ('food', f'<path {W} d="M7.6 5.8h.9v4.1h.6V5.8h.9v4.1h.6V5.8h.9v4.6c0 1-.6 1.7-1.3 1.9v5.7H9.7v-5.7c-.7-.2-1.3-.9-1.3-1.9z M15.6 5.8c-1.3.9-2 3-2 5.6h1.4v6.6h1.5V5.8z"/>'),
    'cafe': ('food', f'<path {W} d="M6.2 9h9.2v4.3a3.6 3.6 0 0 1-3.6 3.6H9.8a3.6 3.6 0 0 1-3.6-3.6z"/><path {WS} d="M15.6 10.3h.9a1.9 1.9 0 0 1 0 3.8h-1.1"/><path {WS} d="M9.2 5.6q-.8 1 0 2 M12.2 5.6q-.8 1 0 2"/>'),
    'bar': ('food', f'<path {W} d="M7.8 6.2h8.4l-.6 3.8a3.6 3.6 0 0 1-2.85 3.1v3.6h2.5v1.5H8.75v-1.5h2.5v-3.6a3.6 3.6 0 0 1-2.85-3.1z"/>'),
    'shop': ('shop', f'<path {W} d="M6.8 9.4h10.4l-.8 8.6H7.6z"/><path {WS} d="M9.7 9.2v-.9a2.3 2.3 0 0 1 4.6 0v.9"/>'),
    'hotel': ('lodging', f'<path {W} d="M5.4 7.6h1.6v5.2h3.2V10h6.4a2 2 0 0 1 2 2v5.8H17v-1.7H7v1.7H5.4z M8.6 9.6a1.5 1.5 0 1 1 0 3a1.5 1.5 0 0 1 0-3z"/>'),
    'bus': ('transport', f'<path {W} fill-rule="evenodd" d="M7.6 6h8.8a1.2 1.2 0 0 1 1.2 1.2v8.9a1 1 0 0 1-1 1h-.4v1.3h-1.6v-1.3H9.4v1.3H7.8v-1.3h-.4a1 1 0 0 1-1-1V7.2A1.2 1.2 0 0 1 7.6 6z M8 8h8v3.8H8z M8.2 13.9a.9.9 0 1 0 1.8 0a.9.9 0 1 0-1.8 0z M14 13.9a.9.9 0 1 0 1.8 0a.9.9 0 1 0-1.8 0z"/>'),
    'rail': ('transport', f'<path {W} fill-rule="evenodd" d="M8.6 5.6h6.8a2.1 2.1 0 0 1 2.1 2.1v6.6a2.1 2.1 0 0 1-2.1 2.1H8.6a2.1 2.1 0 0 1-2.1-2.1V7.7a2.1 2.1 0 0 1 2.1-2.1z M8.3 7.6h7.4v3.4H8.3z M8.6 13.6a.9.9 0 1 0 1.8 0a.9.9 0 1 0-1.8 0z M13.6 13.6a.9.9 0 1 0 1.8 0a.9.9 0 1 0-1.8 0z"/><path {WS} d="M9.2 16.8 7.8 18.6 M14.8 16.8l1.4 1.8"/>'),
}

THEMES = {
    'light': {'ring': '#ffffff', 'shadow': '#3a3428', 'arrow': '#a69c88', 'shield_road': ('#ffffff', '#6b665c')},
    'dark':  {'ring': '#1a1e25', 'shadow': '#000000', 'arrow': '#5d6675', 'shield_road': ('#2a3039', '#8c96a5')},
}


def badge_svg(name, theme):
    cat, glyph = GLYPH[name]
    t = THEMES[theme]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            f'<circle cx="12" cy="12.6" r="10.6" fill="{t["shadow"]}" fill-opacity=".18"/>'
            f'<circle cx="12" cy="12" r="10.4" fill="{CAT[cat]}" stroke="{t["ring"]}" stroke-width="1.5"/>'
            f'{glyph}</svg>')


def render(svg, w, h, ratio):
    img = QImage(int(w * ratio), int(h * ratio), QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(0, 0, w * ratio, h * ratio))
    p.end()
    return img


def specials(theme):
    t = THEMES[theme]
    fill, stroke = t['shield_road']
    return {
        # one-way arrow, drawn along the line (symbol-placement: line)
        'oneway': ((16, 8), f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 8"><path fill="{t["arrow"]}" d="M1 3.2h9.5V1L15 4l-4.5 3V4.8H1z"/></svg>', {}),
        # stretchable road shields: the middle stretches to fit the ref text (icon-text-fit)
        'shield-motorway': ((22, 18), '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 18"><rect x=".75" y=".75" width="20.5" height="16.5" rx="3.5" fill="#2d7a4c" stroke="#ffffff" stroke-width="1.5"/></svg>',
                            {'stretchX': [[5, 17]], 'stretchY': [[5, 13]], 'content': [5, 3, 17, 15]}),
        'shield-road': ((22, 18), f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 18"><rect x=".75" y=".75" width="20.5" height="16.5" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/></svg>',
                        {'stretchX': [[5, 17]], 'stretchY': [[5, 13]], 'content': [5, 3, 17, 15]}),
        # tiny fallback dot for POIs without a dedicated glyph
        'dot': ((10, 10), f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="3.6" fill="#8a8273" stroke="{t["ring"]}" stroke-width="1.4"/></svg>', {}),
    }


def build(theme, ratio):
    items = [(n, (20, 20), badge_svg(n, theme), {}) for n in GLYPH]
    items += [(n, s, svg, meta) for n, (s, svg, meta) in specials(theme).items()]
    cols, pad = 8, 2
    cell = 24
    rows = math.ceil(len(items) / cols)
    sheet = QImage(int(cols * cell * ratio), int(rows * cell * ratio), QImage.Format_ARGB32_Premultiplied)
    sheet.fill(Qt.transparent)
    p = QPainter(sheet)
    index = {}
    for i, (name, (w, h), svg, meta) in enumerate(items):
        x, y = (i % cols) * cell, (i // cols) * cell
        p.drawImage(int(x * ratio), int(y * ratio), render(svg, w, h, ratio))
        e = {'x': int(x * ratio), 'y': int(y * ratio), 'width': int(w * ratio), 'height': int(h * ratio), 'pixelRatio': ratio}
        for k, v in meta.items():
            e[k] = [[a * ratio for a in pair] for pair in v] if k != 'content' else [c * ratio for c in v]
        index[name] = e
    p.end()
    suffix = '' if ratio == 1 else f'@{ratio}x'
    sheet.save(os.path.join(OUT, f'{theme}{suffix}.png'))
    with open(os.path.join(OUT, f'{theme}{suffix}.json'), 'w') as f:
        json.dump(index, f, indent=1)
    return len(items)


def preview(path, theme='light'):
    """A labelled sheet of the icon system, for the portfolio page."""
    names = list(GLYPH)
    cols, cw, ch, s = 7, 150, 138, 56
    rows = math.ceil(len(names) / cols)
    img = QImage(cols * cw, rows * ch + 10, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor('#f6f2ea'))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    f = QFont('Segoe UI', 10)
    p.setFont(f)
    for i, n in enumerate(names):
        x, y = (i % cols) * cw, (i // cols) * ch
        p.drawImage(int(x + (cw - s) / 2), y + 14, render(badge_svg(n, theme), 24, 24, s / 24))
        p.setPen(QColor('#4a453c'))
        p.drawText(QRectF(x, y + 14 + s + 6, cw, 28), Qt.AlignHCenter, n)
        p.setPen(QColor(CAT[GLYPH[n][0]]))
        p.drawText(QRectF(x, y + 14 + s + 28, cw, 28), Qt.AlignHCenter, GLYPH[n][0])
    p.end()
    img.save(path)


if __name__ == '__main__':
    for th in THEMES:
        for r in (1, 2):
            n = build(th, r)
    preview(os.path.join(OUT, 'icons_preview.png'))
    print('sprites:', n, 'icons per sheet ->', OUT)
