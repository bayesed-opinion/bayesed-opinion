"""The banner: a Simpson's paradox demo.

Every point is simulated. Together they slope upwards; inside each hidden group
they slope downwards. The correlations printed on the banner are calculated
from the points that are drawn.
"""

import numpy as np

from svgkit import THEMES, save, svg, text

W, H = 1200, 440
LOOP = 16  # seconds
PLOT = (690, 62, 1146, 356)  # left, top, right, bottom


def simulate():
    rng = np.random.default_rng(7)
    groups = []
    for cx, cy in ((2.2, 2.4), (5.0, 5.0), (7.8, 7.6)):
        dx = rng.uniform(-1.55, 1.55, 24)
        groups.append(np.c_[cx + dx, cy - 0.62 * dx + rng.normal(0, 0.42, 24)])
    return groups


def fit(points):
    slope, intercept = np.polyfit(points[:, 0], points[:, 1], 1)
    return slope, intercept, np.corrcoef(points.T)[0, 1]


def main():
    groups = simulate()
    everything = np.vstack(groups)
    left, top, right, bottom = PLOT

    def px(x, y):
        return left + x / 10 * (right - left), bottom - y / 10 * (bottom - top)

    slope, intercept, r_all = fit(everything)
    inner = [fit(g) for g in groups]
    assert r_all > 0.5 and all(r < -0.5 for *_, r in inner), "the paradox must really hold"

    for theme, c in THEMES.items():
        colours = [c["red"], c["teal"], c["violet"]]
        css = f"""
.p{{animation:drop {LOOP}s cubic-bezier(.2,.8,.2,1) infinite both}}
.a{{opacity:0;animation:first {LOOP}s ease infinite both}}
.g{{animation:second {LOOP}s ease infinite both}}
.m{{opacity:0;animation:grey {LOOP}s ease infinite both}}
.l{{stroke-dasharray:520;animation:draw {LOOP}s ease infinite both}}
.s{{stroke-dasharray:260;animation:draw2 {LOOP}s ease infinite both}}
@keyframes drop{{0%{{opacity:0;transform:translateY(-26px)}}5%,97%{{opacity:1;transform:none}}100%{{opacity:0}}}}
@keyframes first{{0%,8%{{opacity:0}}13%,40%{{opacity:1}}46%,100%{{opacity:0}}}}
@keyframes grey{{0%{{opacity:0}}5%,42%{{opacity:1}}49%,100%{{opacity:0}}}}
@keyframes second{{0%,44%{{opacity:0}}52%,97%{{opacity:1}}100%{{opacity:0}}}}
@keyframes draw{{0%,8%{{stroke-dashoffset:520}}20%,100%{{stroke-dashoffset:0}}}}
@keyframes draw2{{0%,48%{{stroke-dashoffset:260}}60%,100%{{stroke-dashoffset:0}}}}
"""
        body = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{c["bg"]}" stroke="{c["edge"]}"/>']

        # Left: who this is.
        body += [
            text(56, 178, "Antareep Ghosh", 66, c["ink"], "serif", track=-0.012),
            text(58, 228, "I build multi-agent AI and machine learning", 23, c["ink"]),
            text(58, 260, "systems, then check whether they're right.", 23, c["ink"]),
            text(58, 322, "Data Science, IIT Madras", 17, c["mute"]),
            text(58, 348, "Sudha Gopalakrishnan Brain Centre, Chennai", 17, c["mute"]),
        ]

        # Right: the plot.
        body.append(f'<path d="M{left} {top}V{bottom}H{right}" fill="none" stroke="{c["edge"]}"/>')
        body.append(text(right, bottom + 24, "X", 15, c["mute"], anchor="end"))
        body.append(text(left - 12, top + 12, "Y", 15, c["mute"], anchor="end"))

        order = np.argsort(np.argsort(everything[:, 0]))
        index = 0
        for group, colour in zip(groups, colours):
            for x, y in group:
                cx, cy = px(x, y)
                delay = order[index] * 0.012
                dot = f'cx="{cx:.1f}" cy="{cy:.1f}" r="5" stroke="{c["bg"]}" stroke-width="1.5"'
                body.append(f'<g class="p" style="animation-delay:{delay:.2f}s">'
                            f'<circle class="g" {dot} fill="{colour}"/><circle class="m" {dot} fill="{c["mute"]}"/></g>')
                index += 1

        x1, x2 = 0.5, 9.6
        (ax, ay), (bx, by) = px(x1, slope * x1 + intercept), px(x2, slope * x2 + intercept)
        body.append(f'<g class="a"><path class="l" d="M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}" stroke="{c["ink"]}" '
                    f'stroke-width="2.5" stroke-linecap="round"/></g>')
        for (m, b, _), group, colour in zip(inner, groups, colours):
            x1, x2 = group[:, 0].min() - 0.15, group[:, 0].max() + 0.15
            (ax, ay), (bx, by) = px(x1, m * x1 + b), px(x2, m * x2 + b)
            body.append(f'<g class="g"><path class="s" d="M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}" stroke="{colour}" '
                        f'stroke-width="3" stroke-linecap="round"/></g>')

        lows = sorted(r for *_, r in inner)
        body.append(f'<g class="a">{text(left + 18, top + 16, f"All points: r = +{r_all:.2f}", 18, c["ink"], "bold")}'
                    f'{text(left + 18, top + 40, "More X, more Y. Case closed?", 16, c["mute"])}</g>')
        body.append(f'<g class="g">{text(left + 18, top + 16, f"Within groups: r = {lows[0]:.2f} to {lows[-1]:.2f}".replace("-", "−"), 18, c["ink"], "bold")}'
                    f'{text(left + 18, top + 40, "Same points. Opposite answer.", 16, c["mute"])}</g>')
        body.append(text(right, H - 26, "Simulated data: Simpson's paradox", 13, c["mute"], anchor="end"))

        desc = (f"A scatter plot of simulated points. Together they correlate at {r_all:.2f}, but inside each of three "
                f"groups the correlation is negative, from {lows[0]:.2f} to {lows[-1]:.2f}.")
        save("hero", theme, svg(W, H, "".join(body), "Antareep Ghosh: correlation is not causation", desc, css))
    print(f"hero: r_all={r_all:.2f}, within={[round(r, 2) for *_, r in inner]}")


if __name__ == "__main__":
    main()
