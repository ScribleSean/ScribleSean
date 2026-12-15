"""Draw a GameCube in colored ASCII, seen from the front and above: carry handle, disc lid with the cube logo,
power / reset / open buttons, two memory card slots above four controller sockets, and side vents.
Each face returns a character and a role; PALETTE maps roles to colors. Writes assets/gamecube.svg."""
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

W, H = 480, 360
COLS, ROWS = 140, 62
CW, CH = 3.32, 5.5
LEFT, TOP = (W - COLS * CW) / 2 + CW / 2, 14
BOX_W, BOX_D, BOX_H = 1.0, 1.0, .74
SCALE, DEPTH, ANG = 206, .62, math.radians(38)
ORIGIN = (82, 318)
HANDLE_H, HANDLE_D = .055, .1

def P(x, y, z):
    back = (BOX_D - z) * SCALE * DEPTH
    return ORIGIN[0] + x * SCALE + back * math.cos(ANG), ORIGIN[1] - y * SCALE - back * math.sin(ANG)

def uv(px, py, o, a, b):
    x, y = px - o[0], py - o[1]
    det = a[0] * b[1] - a[1] * b[0]
    return (x * b[1] - y * b[0]) / det, (a[0] * y - a[1] * x) / det

def quad(px, py, o, ax, bx):
    a = (ax[0] - o[0], ax[1] - o[1]); b = (bx[0] - o[0], bx[1] - o[1])
    u, v = uv(px, py, o, a, b)
    return (u, v) if 0 <= u <= 1 and 0 <= v <= 1 else None

def tone(x):
    """Quantize a 0..1 brightness into one of four tone steps."""
    return min(3, max(0, int(x * 4)))


def front(u, v):
    # u left to right, v top to bottom. Light from above, so the face darkens toward the floor.
    if v < .03: return '-', 'edge'
    if v > .965: return '_', 'edge'
    if u < .016 or u > .984: return '|', 'edge'
    if v < .075: return '=', 'lip'
    if v < .1 and .03 < u < .05: return '*', 'accent'  # power light
    # Memory card door: two slots behind a hinged cover, upper half.
    if .14 < v < .40:
        for a, b in ((.09, .45), (.55, .91)):
            if a < u < b:
                if v < .17: return '-', 'detail'
                if v > .37: return '_', 'detail'
                if u < a + .012 or u > b - .012: return '|', 'detail'
                if .23 < v < .31 and a + .05 < u < b - .05: return ('=' if v < .28 else '_'), 'slot'
                return ' ', 'door'
        if .47 < u < .53 and .2 < v < .34: return ':', 'accent'  # door latch
    if .44 < v < .465 and .05 < u < .95: return '-', 'seam'
    # Four controller sockets, lower half: rounded outline, dark well, three pins.
    if .5 < v < .86:
        for c in (.14, .38, .62, .86):
            dx, dy = (u - c) / .085, (v - .68) / .15
            r = max(abs(dx), abs(dy)) if dy > 0 else math.hypot(dx, dy)
            if .78 < r <= 1: return ('(' if dx < -.5 else ')' if dx > .5 else '-' if dy < 0 else '_'), 'detail'
            if r <= .78:
                if abs(dy) < .15 and any(abs(dx - p) < .12 for p in (-.4, 0, .4)): return 'o', 'pin'
                return '.', 'well'
    if v > .9:
        if u < .1 or u > .9: return '#', 'foot'
        return '_', 'foot'
    return ' ', f'front{tone(1 - v)}'


def top(u, v):
    # u left to right, v back (0) to front (1). Lit from the back left.
    if v < .05 or v > .95: return '_', 'edge'
    if u < .03 or u > .97: return '/', 'edge'
    du, dv = u - .5, (v - .5) * .62
    r = math.hypot(du, dv)
    # Disc lid: a raised rim, a darker recessed disc with a highlight, and the cube logo with its G-shaped opening.
    if .285 < r < .31: return 'o', 'detail'
    if .27 < r <= .285: return '.', 'rim'
    if r <= .27:
        lx, ly = du * 2.2, dv / .62 * 2.2
        m = max(abs(lx - ly * .5), abs(ly))
        if .26 < m < .34 and not (lx - ly * .5 > .2 and -.06 < ly < .1): return '#', 'accent'
        if .12 < lx - ly * .5 < .3 and abs(ly - .02) < .045: return '#', 'accent'
        if m < .12: return '@', 'accent'
        if du < -.06 and dv < -.04 and .17 < r < .23: return '`', 'lidhi'
        return ' ', 'lid'
    # Buttons along the front of the top: power (left), reset (middle), open (right).
    for c, rad in ((.14, .06), (.5, .035), (.85, .075)):
        d = math.hypot(u - c, (v - .85) * .62)
        if d < rad:
            if d < rad * .45: return ('O' if rad > .05 else 'o'), 'buttoncap'
            return ('(' if u < c - rad * .3 else ')' if u > c + rad * .3 else '-'), 'button'
    return ' ', f'top{tone(.35 + v * .5 + (1 - u) * .2)}'


def side(u, v):
    # u front (0) to back (1), v top to bottom. In shadow, darkening toward the back and the floor.
    if u < .03 or u > .97: return '|', 'edge'
    if v < .04 or v > .955: return '/', 'edge'
    if .14 < u < .86 and .16 < v < .84:
        k = int((u - .14) * 60)
        if k % 3 == 0 and int((v - .16) * 22) % 5 != 4: return '|', 'vent'
    if v > .9: return '_', 'foot'
    return ' ', f'side{tone(1 - u * .55 - v * .35)}'


def handle_front(u, v):
    # The carry handle's front face, standing above the back edge; the grip hole shows the lid behind.
    if v < .14: return '_', 'edge'
    if u < .03 or u > .97: return '|', 'edge'
    if .12 < u < .88 and v > .45: return None
    if .12 < u < .88 and v > .32: return '_', 'edge'
    if .1 < u < .12 or .88 < u < .9: return '|', 'detail'
    return '=', 'handle'


def handle_top(u, v):
    if v < .2 or v > .85: return '_', 'edge'
    if u < .03 or u > .97: return '/', 'edge'
    return '-', 'handlehi'


def shadow(px, py):
    cx, cy = P(.5, 0, .5)
    d = math.hypot((px - cx - 28) / 150, (py - cy + 2) / 18)
    return ('.' if d > .55 else ':', 'shadow') if d < 1 else None

def surface(px, py):
    f = quad(px, py, P(0, BOX_H, BOX_D), P(1, BOX_H, BOX_D), P(0, 0, BOX_D))
    if f: return front(*f)
    s = quad(px, py, P(1, BOX_H, BOX_D), P(1, BOX_H, 0), P(1, 0, BOX_D))
    if s: return side(*s)
    hx0, hx1, hz = .06, .94, HANDLE_D
    hf = quad(px, py, P(hx0, BOX_H + HANDLE_H, hz), P(hx1, BOX_H + HANDLE_H, hz), P(hx0, BOX_H, hz))
    if hf:
        r = handle_front(*hf)
        if r: return r
    ht = quad(px, py, P(hx0, BOX_H + HANDLE_H, hz), P(hx1, BOX_H + HANDLE_H, hz), P(hx0, BOX_H + HANDLE_H, 0))
    if ht: return handle_top(*ht)
    hs = quad(px, py, P(hx1, BOX_H + HANDLE_H, hz), P(hx1, BOX_H + HANDLE_H, 0), P(hx1, BOX_H, hz))
    if hs: return ('|' if hs[0] < .1 or hs[0] > .9 else '/'), 'edge'
    t = quad(px, py, P(0, BOX_H, 0), P(1, BOX_H, 0), P(0, BOX_H, 1))
    if t: return top(*t)
    return shadow(px, py)

# Soft platinum-lilac shell with dark outlines and a peach logo. Each face has four tone steps (0 darkest);
# the lid disc sits a clear step darker than the top so it reads at phone size.
PALETTE = {'edge': '#3d3355', 'detail': '#3d3355', 'lip': '#8f84a8', 'slot': '#3d3355', 'pin': '#eeeaf3', 'well': '#4f4467',
           'foot': '#6f6489', 'accent': '#cf8460', 'button': '#3d3355', 'buttoncap': '#7d72a0', 'vent': '#4f4467',
           'handle': '#8f84a8', 'handlehi': '#b9b0cd', 'shadow': '#e4ddd4', 'seam': '#a59bbc', 'door': '#c2b9d3',
           'lid': '#968aaf', 'lidhi': '#d9d2e6', 'rim': '#6f6489',
           'top0': '#c3bad6', 'top1': '#cdc5dd', 'top2': '#d7d0e4', 'top3': '#e1dbeb',
           'front0': '#a49ab9', 'front1': '#afa5c3', 'front2': '#bab1cc', 'front3': '#c5bdd5',
           'side0': '#7d7297', 'side1': '#887da1', 'side2': '#9388ab', 'side3': '#9e94b5'}
FILLS = {'lid': ':', 'door': '.', **{f'{face}{t}': ch for face in ('top', 'front') for t, ch in enumerate(':::.')},
         **{f'side{t}': '/' for t in range(4)}}


def render():
    cells = []
    for row in range(ROWS):
        y = TOP + row * CH
        for col in range(COLS):
            x = LEFT + col * CW
            c = surface(x, y - 1.8)
            if not c:
                continue
            ch, role = c
            if ch == ' ':
                ch = FILLS.get(role)
            color = PALETTE.get(role)
            if ch and color:
                cells.append((x, y, ch, color))
    # Crop to the drawing so it fills the README column, on phones too.
    pad = 6
    x0, x1 = min(c[0] for c in cells) - CW / 2 - pad, max(c[0] for c in cells) + CW / 2 + pad
    y0, y1 = min(c[1] for c in cells) - CH - pad, max(c[1] for c in cells) + 2 + pad
    w, h = x1 - x0, y1 - y0
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" role="img" aria-labelledby="title desc">',
           '<title id="title">GameCube in colored ASCII</title>',
           '<desc id="desc">A code-drawn GameCube: carry handle, disc lid with the cube logo, power, reset and open buttons, two memory card slots above four controller sockets, and side vents.</desc>',
           '<g font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="5.6" font-weight="700" text-anchor="middle">']
    out += [f'<text x="{x:.1f}" y="{y:.1f}" fill="{c}">{escape(ch)}</text>' for x, y, ch, c in cells]
    out.append('</g></svg>')
    dest = ROOT / 'assets' / 'gamecube.svg'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text('\n'.join(out) + '\n')


if __name__ == '__main__':
    render()
