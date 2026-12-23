"""Project cards. Every number comes from that project's own README."""

from svgkit import THEMES, save, svg, text, width, wrap

W, H = 480, 300
L, R = 28, W - 28

CSS = """
.b{transform-box:fill-box;transform-origin:left;animation:grow 1.1s cubic-bezier(.2,.8,.2,1) both}
.f{stroke-dasharray:7 93;animation:flow 3.2s linear infinite}
.n{transform-box:fill-box;transform-origin:center;animation:pulse 3.2s ease-in-out infinite}
@keyframes grow{from{transform:scaleX(0)}}
@keyframes flow{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
@keyframes pulse{50%{transform:scale(1.18)}}
"""


def bars(c, colour, caption, rows, limit, top=150):
    """Horizontal bars from zero. rows: (label, value, shown value, is ours)."""
    out = [text(L, top - 14, caption, 14, c["mute"])]
    start = L + max(width(r[0], 15) for r in rows) + 14
    room = R - start - 72
    for i, (label, value, shown, ours) in enumerate(rows):
        y = top + i * 38
        w = room * value / limit
        out.append(text(L, y + 17, label, 15, c["ink"]))
        out.append(f'<path class="b" style="animation-delay:{0.15 * i:.2f}s" fill="{colour if ours else c["mute"]}" '
                   f'd="M{start:.1f} {y}h{w - 4:.1f}a4 4 0 0 1 4 4v14a4 4 0 0 1 -4 4h{4 - w:.1f}z"/>')
        out.append(text(start + w + 9, y + 17, shown, 15, c["ink"], "bold"))
    return "".join(out)


def box(c, x, y, w, label, colour=None):
    """A labelled node, centred on (x, y)."""
    return (f'<rect x="{x - w / 2:.1f}" y="{y - 16}" width="{w}" height="32" rx="7" fill="{c["bg"]}" '
            f'stroke="{colour or c["edge"]}" stroke-width="1.5"/>{text(x, y + 5, label, 14, c["ink"], anchor="middle")}')


def wire(c, colour, path, delay=0.0):
    """A line with a dot of light travelling along it."""
    return (f'<path d="{path}" fill="none" stroke="{c["edge"]}" stroke-width="1.5"/>'
            f'<path class="f" style="animation-delay:{delay}s" pathLength="100" d="{path}" fill="none" '
            f'stroke="{colour}" stroke-width="3" stroke-linecap="round"/>')


def firstpower(c):
    return bars(c, c["red"], "Average project cost, 50 simulated test worlds ($M)", [
        ("FirstPower", 16.48, "16.48", True), ("Best simple rule", 18.24, "18.24", False),
        ("Do nothing", 20.76, "20.76", False)], 20.76)


def arthaneeti(c):
    out, names = [], ("Market data", "News", "Annual reports")
    for i, y in enumerate((150, 200, 250)):
        out.append(wire(c, c["teal"], f"M104 200C130 200 130 {y} 160 {y}", i * 0.3))
        out.append(wire(c, c["teal"], f"M290 {y}C322 {y} 322 200 350 200", 1.2 + i * 0.3))
        out.append(box(c, 225, y, 130, names[i]))
    return "".join(out) + box(c, 66, 200, 76, "Planner", c["teal"]) + box(c, 401, 200, 102, "Cited report", c["teal"])


def lines(c):
    return bars(c, c["violet"], "Test accuracy (%)", [
        ("BERT, 440 MB", 94.4, "94.4", True), ("LSTM, 10 MB", 90.3, "90.3", True),
        ("Logistic, 0.15 MB", 82.5, "82.5", True)], 100)


def entity(c):
    return bars(c, c["gold"], "Macro F0.5 (1.0 is perfect)", [
        ("Held-out data", 0.985, "0.985", True), ("Public leaderboard", 0.976, "0.976", True)], 1.0, top=162)


def maritime(c):
    return bars(c, c["teal"], "Oil-spill segmentation, mean IoU (1.0 is perfect)", [
        ("MiT-B2 transformer", 0.771, "0.771", True), ("ResNet34 U-Net", 0.709, "0.709", False)], 1.0, top=162)


def sahakarya(c):
    people = {"College": (84, 200), "Items": (240, 150), "Skills": (240, 200), "Handmade": (240, 250), "Neighbours": (394, 200)}
    out = []
    for i, name in enumerate(("Items", "Skills", "Handmade")):
        x, y = people[name]
        there, back = f"M130 200C160 200 160 {y} 190 {y}", f"M290 {y}C318 {y} 318 200 344 200"
        out += [wire(c, c["red"], there, i * 0.35), wire(c, c["red"], back, 1.2 + i * 0.35), box(c, x, y, 100, name)]
    return "".join(out) + box(c, 84, 200, 92, "College", c["red"]) + box(c, 394, 200, 100, "Neighbours", c["red"])


CARDS = {
    "firstpower": ("FirstPower", "Six agents that predict whether a data center gets power on time, and what to do if not.", firstpower),
    "artha-neeti": ("ArthaNeeti", "Agents research an Indian stock and return one report with a source for every claim.", arthaneeti),
    "read-between-the-lines": ("Read Between the Lines", "Spotting AI-written text, and how much accuracy a tiny model gives up.", lines),
    "entity-resolution": ("Business Entity Resolution", "Finding records that describe the same business. Built for the Amazon ML Challenge.", entity),
    "maritime": ("Maritime Domain Awareness", "Oil spills from satellite radar, and unusual ship behaviour from tracking data.", maritime),
    "sahakarya": ("Sahakarya", "A Bengali and English exchange where a college and its neighbours share things.", sahakarya),
}


def main():
    for name, (title, line, draw) in CARDS.items():
        for theme, c in THEMES.items():
            body = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{c["bg"]}" stroke="{c["edge"]}"/>',
                    text(L, 48, title, 26, c["ink"], "serif")]
            wrapped = wrap(line, 16, R - L)
            assert len(wrapped) <= 2, name
            body += [text(L, 78 + 22 * i, part, 16, c["mute"]) for i, part in enumerate(wrapped)]
            save(name, theme, svg(W, H, "".join(body) + draw(c), title, line, CSS))
    print("cards:", len(CARDS))


if __name__ == "__main__":
    main()
