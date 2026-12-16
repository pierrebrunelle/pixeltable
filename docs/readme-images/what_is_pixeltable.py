"""Write what-is-pixeltable-{light,dark}.svg: four points about Pixeltable, each keyed by number to the code it explains.

The images share the look of the README hero in docs/_hero (plate, app.py card, amber accent, code colors) and, like it,
use system font stacks: an SVG in an <img> tag cannot load web fonts. Lines are wrapped with Arial's metrics plus slack,
so the wider system sans faces still fit.
Requires fonttools and pygments, and Arial (on macOS, in /System/Library/Fonts/Supplemental).
"""

from html import escape
from pathlib import Path

from fontTools.ttLib import TTFont
from pygments.lexers import PythonLexer
from pygments.token import Token, _TokenType

# for illustration only: real code defines summarize() before the class; this order keeps the markers apart
CODE = """\
import pixeltable as pxt

TableModel = pxt.model_base()

class Videos(TableModel, name='videos'):
    video: pxt.Video
    first_frame = video.extract_frame(timestamp=0.0)
    summary = summarize(video)

@pxt.udf
def summarize(video: pxt.Video) -> str:
    return my_model.summarize(video)
"""

# (title, text, 0-based first and last line of the point's code in CODE)
POINTS = [
    (
        'Multi-user, transactional database management system',
        'Tables, transactions, atomicity and queries, just like Postgres.',
        4,
        4,
    ),
    (
        'Media and document column types',
        'Video, audio, images, documents and arrays; Pixeltable handles the files, locally or in S3.',
        5,
        5,
    ),
    (
        'Complex orchestration logic via computed columns and views',
        'Model inference and media transformations are part of your data schema.',
        6,
        7,
    ),
    (
        'Fully extensible with custom logic',
        'Add any transformation or API call as a user-defined function, aggregate or iterator.',
        9,
        11,
    ),
]

# the hero's themes (docs/_hero/build-readme-images.mjs); each image carries its own background
THEMES = {
    'light': {
        'bg': '#fafaf9', 'card': '#ffffff', 'muted': '#f4f4f3', 'fg': '#070000', 'dim': '#595959',
        'border': '#e0e0e0', 'accent': '#d97706', 'chip': '#b45309', 'on_accent': '#ffffff', 'tint': 0.09,
        'code': {'plain': '#070000', 'comment': '#008000', 'str': '#a31515', 'kw': '#af00db', 'fn': '#795e26',
                 'type': '#267f99', 'num': '#098658'},
    },
    'dark': {
        'bg': '#070807', 'card': '#0e110e', 'muted': '#171b17', 'fg': '#f2f2f2', 'dim': '#a6a6a6',
        'border': '#383838', 'accent': '#f1ae03', 'chip': '#f1ae03', 'on_accent': '#020704', 'tint': 0.1,
        'code': {'plain': '#f2f2f2', 'comment': '#6a9955', 'str': '#ce9178', 'kw': '#c586c0', 'fn': '#dcdcaa',
                 'type': '#4ec9b0', 'num': '#b5cea8'},
    },
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

W = 900.0
PAD = 28.0  # plate padding
GAP = 32.0  # between the points and the code card
LEFT_W = 348.0
CHIP = 20.0  # number chip size
CHIP_GAP = 12.0  # chip to text

TITLE_SIZE = 14.5
TITLE_LINE = 20.0
TEXT_SIZE = 13.5
TEXT_LINE = 20.0
POINT_GAP = 26.0

CODE_SIZE = 12.5
CODE_LINE = 23.0
CODE_CHAR = 0.602 * CODE_SIZE  # Menlo and SF Mono advance; Consolas is narrower
HEADER_H = 40.0
CODE_TOP = 16.0  # header to first line, and last line to card bottom
GUTTER = 44.0  # chips sit in the gutter, left of the code


class Metrics:
    def __init__(self, path: str) -> None:
        font = TTFont(path)
        self.cmap = font.getBestCmap()
        self.hmtx = font['hmtx']
        self.upm = font['head'].unitsPerEm

    def width(self, text: str, size: float) -> float:
        # 6% slack covers Segoe UI and San Francisco, which run wider than Arial
        return 1.06 * size * sum(self.hmtx[self.cmap.get(ord(c), self.cmap[ord('n')])][0] for c in text) / self.upm

    def wrap(self, text: str, size: float, width: float) -> list[str]:
        lines = ['']
        for word in text.split():
            candidate = f'{lines[-1]} {word}'.strip()
            if self.width(candidate, size) <= width or lines[-1] == '':
                lines[-1] = candidate
            else:
                lines.append(word)
        return lines


ARIAL = Metrics('/System/Library/Fonts/Supplemental/Arial.ttf')
ARIAL_BOLD = Metrics('/System/Library/Fonts/Supplemental/Arial Bold.ttf')


def token_kind(ttype: _TokenType, nxt: str) -> str:
    if ttype in Token.Keyword or ttype in Token.Operator.Word:
        return 'kw'
    if ttype in Token.Name.Class or ttype in Token.Name.Builtin:
        return 'type'
    if ttype in Token.Name.Function or ttype in Token.Name.Decorator:
        return 'fn'
    if ttype in Token.Literal.String:
        return 'str'
    if ttype in Token.Literal.Number:
        return 'num'
    if ttype in Token.Comment:
        return 'comment'
    # a call such as summarize(video) colors like a function name
    if ttype in Token.Name and nxt == '(':
        return 'fn'
    return 'plain'


def code_lines() -> list[list[tuple[str, str]]]:
    tokens = [(t, v) for t, v in PythonLexer().get_tokens(CODE) if v != '']
    lines: list[list[tuple[str, str]]] = [[]]
    for i, (ttype, value) in enumerate(tokens):
        kind = token_kind(ttype, tokens[i + 1][1] if i + 1 < len(tokens) else '')
        for j, part in enumerate(value.split('\n')):
            if j > 0:
                lines.append([])
            if part:
                lines[-1].append((part, kind))
    while lines and not lines[-1]:
        lines.pop()
    return lines


def text(x: float, y: float, body: str, size: float, fill: str, weight: int = 400, font: str = SANS,
         anchor: str = 'start') -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{body}</text>')


def chip(cx: float, cy: float, n: int, c: dict) -> str:
    h = CHIP / 2
    return (f'<rect x="{cx - h:.1f}" y="{cy - h:.1f}" width="{CHIP}" height="{CHIP}" rx="6" fill="{c["chip"]}"/>'
            + text(cx, cy + 4.3, str(n), 12, c['on_accent'], 700, anchor='middle'))


def render(theme: str) -> str:
    c = THEMES[theme]
    lines = code_lines()

    # code card on the right
    card_x = PAD + LEFT_W + GAP
    card_w = W - PAD - card_x
    code_x = card_x + GUTTER
    card_h = HEADER_H + CODE_TOP + len(lines) * CODE_LINE + CODE_TOP
    longest = max(sum(len(p) for p, _ in ln) for ln in lines)
    assert GUTTER + longest * CODE_CHAR + 16 <= card_w, 'code does not fit the card'


    # points on the left, centered on the card
    text_x = PAD + CHIP + CHIP_GAP
    text_w = LEFT_W - CHIP - CHIP_GAP
    blocks = [(ARIAL_BOLD.wrap(t, TITLE_SIZE, text_w), ARIAL.wrap(b, TEXT_SIZE, text_w)) for t, b, _, _ in POINTS]
    heights = [len(t) * TITLE_LINE + 4 + len(b) * TEXT_LINE for t, b in blocks]
    points_h = sum(heights) + POINT_GAP * (len(blocks) - 1)
    content_h = max(card_h, points_h)
    h = PAD + content_h + PAD
    y = PAD + (content_h - points_h) / 2
    card_y = PAD + (content_h - card_h) / 2

    def line_top(i: int) -> float:
        return card_y + HEADER_H + CODE_TOP + i * CODE_LINE

    out = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="12" fill="{c["bg"]}" stroke="{c["border"]}"/>',
        f'<rect x="{card_x + 0.5}" y="{card_y + 0.5}" width="{card_w - 1}" height="{card_h - 1}" rx="10" '
        f'fill="{c["card"]}" stroke="{c["border"]}"/>',
        # header: muted band with rounded top corners, then a rule
        f'<path d="M{card_x + 1} {card_y + HEADER_H}V{card_y + 11}a10 10 0 0 1 10 -10h{card_w - 22}'
        f'a10 10 0 0 1 10 10V{card_y + HEADER_H}z" fill="{c["muted"]}"/>',
        f'<path d="M{card_x + 0.5} {card_y + HEADER_H + 0.5}h{card_w - 1}" stroke="{c["border"]}"/>',
    ]
    ix, iy = card_x + 16, card_y + 13
    out.append(
        f'<path d="M{ix} {iy}h6.5l4 4V{iy + 14}h-10.5z M{ix + 6.5} {iy}v4h4 M{ix + 3.5} {iy + 7}l-1.5 1.5 1.5 1.5 '
        f'M{ix + 7} {iy + 7}l1.5 1.5-1.5 1.5" fill="none" stroke="{c["accent"]}" stroke-width="1.3" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
    )
    out.append(text(card_x + 38, card_y + 25, 'app.py', 13, c['fg'], 600, MONO))

    # each point's code: a tint across the card and its number in the gutter
    for n, (_, _, first, last) in enumerate(POINTS, 1):
        y0, y1 = line_top(first) + 1.5, line_top(last) + CODE_LINE - 1.5
        out.append(f'<rect x="{card_x + 8}" y="{y0:.1f}" width="{card_w - 16}" height="{y1 - y0:.1f}" rx="5" '
                   f'fill="{c["accent"]}" fill-opacity="{c["tint"]}"/>')
        out.append(chip(card_x + 8 + GUTTER / 2 - 4, (y0 + y1) / 2, n, c))

    for i, ln in enumerate(lines):
        spans = ''.join(f'<tspan fill="{c["code"][k]}">{escape(p)}</tspan>' for p, k in ln)
        out.append(f'<text x="{code_x}" y="{line_top(i) + CODE_LINE / 2 + 4.3:.1f}" font-family="{MONO}" '
                   f'font-size="{CODE_SIZE}" xml:space="preserve">{spans}</text>')

    for n, ((title_lines, body_lines), block_h) in enumerate(zip(blocks, heights), 1):
        out.append(chip(PAD + CHIP / 2, y + TITLE_LINE / 2, n, c))
        baseline = y + TITLE_LINE / 2 + 5
        for t in title_lines:
            out.append(text(text_x, baseline, escape(t), TITLE_SIZE, c['fg'], 600))
            baseline += TITLE_LINE
        baseline += 4
        for b in body_lines:
            out.append(text(text_x, baseline, escape(b), TEXT_SIZE, c['dim']))
            baseline += TEXT_LINE
        y += block_h + POINT_GAP

    title = escape('What is Pixeltable: ' + '; '.join(f'{t}: {b}' for t, b, _, _ in POINTS))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{h:.0f}" viewBox="0 0 {W:.0f} {h:.0f}" '
        f'role="img">\n<title>{title}</title>\n' + '\n'.join(out) + '\n</svg>\n'
    )


if __name__ == '__main__':
    out_dir = Path(__file__).parent
    for theme in THEMES:
        (out_dir / f'what-is-pixeltable-{theme}.svg').write_text(render(theme))
