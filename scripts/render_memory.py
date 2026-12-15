"""Render the real contribution calendar on a GameCube memory card: the days sit on the card's label,
deeper lilac means a busier day."""
from html import escape

LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
CELLS = ['#ece8ef', '#dacfe8', '#bea9da', '#9d84c6', '#7a5fae']
W, H = 900, 300


def render(calendar):
    colors = dict(zip(LEVELS, CELLS))
    weeks = calendar['weeks']
    days = [d for w in weeks for d in w['contributionDays']]
    total = calendar['totalContributions']
    active = sum(d['contributionCount'] > 0 for d in days)
    span = f', {days[0]["date"]} to {days[-1]["date"]}' if days else ''
    desc = escape(f'{active} active days and {total} contributions{span}. Deeper lilac means more contributions.')
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
           '<title id="title">Contribution memory card</title>',
           f'<desc id="desc">{desc}</desc>',
           # Card body: a clipped corner, grip ridges at the back end, a label for the calendar.
           f'<path d="M16 8 H{W - 70} L{W - 12} 66 V{H - 16} a10 10 0 0 1 -10 10 H16 a10 10 0 0 1 -10 -10 V18 a10 10 0 0 1 10 -10 Z" fill="#e9e4f1" stroke="#cfc6de" stroke-width="2"/>']
    out += [f'<rect x="{W - 52}" y="{92 + i * 18}" width="30" height="8" rx="3" fill="#d6cde4"/>' for i in range(9)]
    out.append(f'<rect x="36" y="34" width="{W - 124}" height="180" rx="8" fill="#fbfaf7" stroke="#ddd5e6" stroke-width="1.5"/>')
    cw = (W - 124 - 36) / max(len(weeks), 53)
    for x, week in enumerate(weeks):
        for day in week['contributionDays']:
            label = escape(f'{day["date"]}: {day["contributionCount"]} contributions')
            out.append(f'<rect x="{54 + x * cw:.1f}" y="{52 + day["weekday"] * 21.5}" width="{cw - 3.4:.1f}" height="16" rx="3" '
                       f'fill="{colors[day["contributionLevel"]]}"><title>{label}</title></rect>')
    out.append(f'<text x="40" y="{H - 34}" font-family="ui-monospace, Menlo, monospace" font-size="26" fill="#776d88">'
               f'{escape(f"{active} days saved · {total} blocks")}</text>')
    out.append('</svg>')
    return '\n'.join(out)
