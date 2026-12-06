"""Generate cover options as SVG, plus a preview sheet (colour and greyscale, large and thumbnail).

Run from the repo root:  python covers/make_covers.py
Stdlib only. Canvas is 1600 x 2560, the size Kindle recommends for covers.
Kindle and most stores want a raster cover, so the chosen SVG still needs exporting to JPEG/PNG.
"""

from __future__ import annotations

from pathlib import Path

W, H = 1600, 2560
TAGLINE = "FREE · PUBLIC DOMAIN"
SERIF = "Georgia, 'Times New Roman', Times, serif"
SANS = "'Arial Black', Arial, Helvetica, sans-serif"


def text(x, y, size, s, fill, family=SERIF, weight="bold", anchor="middle", length=None, extra=""):
    fit = f' textLength="{length}" lengthAdjust="spacingAndGlyphs"' if length else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{fill}"{fit}{extra}>{s}</text>'
    )


def option_a() -> str:
    """Band: navy block with cream title over a cream foot."""
    navy, cream = "#1d2d50", "#f5f0e1"
    return "\n".join([
        f'<rect width="{W}" height="{H}" fill="{cream}"/>',
        f'<rect width="{W}" height="1760" fill="{navy}"/>',
        f'<rect x="150" y="300" width="1300" height="10" fill="{cream}"/>',
        text(800, 560, 170, "AN OPEN", cream, extra=' letter-spacing="14"'),
        text(800, 860, 240, "ANTHOLOGY", cream, length=1300),
        text(800, 1160, 240, "OF POETRY", cream, length=1300),
        text(800, 1420, 170, "IN ENGLISH", cream, extra=' letter-spacing="14"'),
        f'<rect x="150" y="1540" width="1300" height="10" fill="{cream}"/>',
        f'<rect x="500" y="1960" width="600" height="14" fill="{navy}"/>',
        text(800, 2180, 110, TAGLINE, navy, length=1200),
        f'<rect x="500" y="2290" width="600" height="14" fill="{navy}"/>',
    ])


def option_b() -> str:
    """Big type: heavy black sans on white with one colour bar."""
    red, black = "#c8452c", "#111111"
    x = 240
    return "\n".join([
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<rect width="130" height="{H}" fill="{red}"/>',
        text(x, 640, 400, "OPEN", black, SANS, "900", "start", length=1240),
        text(x, 930, 230, "ANTHOLOGY", black, SANS, "900", "start", length=1240),
        text(x, 1200, 230, "OF POETRY", black, SANS, "900", "start", length=1240),
        text(x, 1470, 230, "IN ENGLISH", black, SANS, "900", "start", length=1240),
        f'<rect x="{x}" y="1600" width="1240" height="28" fill="{black}"/>',
        text(x, 2330, 120, TAGLINE, red, SANS, "900", "start", length=1240),
    ])


def option_c() -> str:
    """Stanza: bars laid out like indented lines of verse."""
    green, cream, gold = "#1e4638", "#f3ecd8", "#e0b85a"
    bars = [  # (x, y, width, colour): two stanzas with indented second and fourth lines
        (300, 1240, 1000, cream), (420, 1340, 760, cream), (300, 1440, 940, gold), (420, 1540, 640, cream),
        (300, 1760, 900, cream), (420, 1860, 820, cream), (300, 1960, 1000, cream), (420, 2060, 560, cream),
    ]
    return "\n".join([
        f'<rect width="{W}" height="{H}" fill="{green}"/>',
        text(800, 430, 230, "An Open", cream, weight="normal"),
        text(800, 740, 310, "Anthology", cream, length=1340),
        text(800, 990, 165, "of Poetry in English", cream, length=1340,
             extra=' font-style="italic"'),
        *[f'<rect x="{bx}" y="{by}" width="{bw}" height="46" rx="23" fill="{c}"/>' for bx, by, bw, c in bars],
        text(800, 2400, 90, TAGLINE, cream, length=1000),
    ])


def option_d() -> str:
    """Ring: a large O (for Open) holding the first words of the title."""
    ink, cream, ochre = "#222426", "#f4eedd", "#e0a83a"
    return "\n".join([
        f'<rect width="{W}" height="{H}" fill="{ink}"/>',
        f'<circle cx="800" cy="1000" r="560" fill="none" stroke="{ochre}" stroke-width="70"/>',
        text(800, 980, 260, "OPEN", cream, length=760),
        text(800, 1190, 175, "ANTHOLOGY", cream, length=900),
        text(800, 1930, 200, "OF POETRY", cream, length=1200),
        text(800, 2170, 200, "IN ENGLISH", cream, length=1200),
        text(800, 2400, 80, TAGLINE, ochre, length=900),
    ])


def essays_ring() -> str:
    """The essays book (docs/essays-plan.md §6): the ring design on a deep green ground."""
    ground, cream, ochre = "#1f3a33", "#f4eedd", "#e0a83a"
    return "\n".join([
        f'<rect width="{W}" height="{H}" fill="{ground}"/>',
        f'<circle cx="800" cy="1000" r="560" fill="none" stroke="{ochre}" stroke-width="70"/>',
        text(800, 980, 260, "ONE", cream, length=560),
        text(800, 1190, 175, "HUNDRED", cream, length=860),
        text(800, 2000, 220, "ESSAYS", cream, length=1100),
        text(800, 2400, 80, TAGLINE, ochre, length=900),
    ])


OPTIONS = [
    ("a-band", "A. Band", option_a),
    ("b-big-type", "B. Big type", option_b),
    ("c-stanza", "C. Stanza", option_c),
    ("d-ring", "D. Ring", option_d),
]


def standalone(inner: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
        "<title>An Open Anthology of Poetry in English</title>\n"
        f"{inner}\n</svg>\n"
    )


def preview() -> str:
    """One sheet: each option large in colour, then at library-thumbnail size in colour and grey."""
    big_w, big_h, gap, margin = 280, 448, 40, 60
    th_w, th_h = 100, 160
    sheet_w = margin * 2 + big_w * 4 + gap * 3
    sheet_h = 800
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sheet_w} {sheet_h}" width="{sheet_w}" height="{sheet_h}">',
        '<defs><filter id="grey"><feColorMatrix type="saturate" values="0"/></filter></defs>',
        f'<rect width="{sheet_w}" height="{sheet_h}" fill="#e9e9e6"/>',
    ]

    def nested(inner, x, y, w, h):
        return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {W} {H}">{inner}</svg>'

    for i, (_, label, fn) in enumerate(OPTIONS):
        inner = fn()
        x = margin + i * (big_w + gap)
        parts.append(f'<text x="{x}" y="42" font-family="Arial, sans-serif" font-size="20" fill="#222">{label}</text>')
        parts.append(nested(inner, x, 60, big_w, big_h))
        ty = 60 + big_h + 70
        parts.append(f'<text x="{x}" y="{ty - 14}" font-family="Arial, sans-serif" font-size="14" fill="#444">'
                     "thumbnail: colour, e-ink grey</text>")
        parts.append(nested(inner, x, ty, th_w, th_h))
        parts.append(f'<g filter="url(#grey)">{nested(inner, x + th_w + 30, ty, th_w, th_h)}</g>')
    parts.append("</svg>\n")
    return "\n".join(parts)


def main() -> None:
    out = Path(__file__).parent
    for slug, _, fn in OPTIONS:
        (out / f"cover-{slug}.svg").write_text(standalone(fn()), encoding="utf-8", newline="\n")
    (out / "preview.svg").write_text(preview(), encoding="utf-8", newline="\n")
    essays_svg = standalone(essays_ring()).replace("An Open Anthology of Poetry in English", "One Hundred Essays")
    (out / "cover-essays-ring.svg").write_text(essays_svg, encoding="utf-8", newline="\n")
    print("wrote", ", ".join(f"cover-{s}.svg" for s, _, _ in OPTIONS), "cover-essays-ring.svg and preview.svg")


if __name__ == "__main__":
    main()
