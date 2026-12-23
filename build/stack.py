"""The tools panel. Logos are from Simple Icons (CC0)."""

import re

from svgkit import HERE, THEMES, save, svg, text

W, H = 1200, 330
GROUPS = [
    ("Agents and models", "red", [("langgraph", "LangGraph"), ("langchain", "LangChain"), ("modelcontextprotocol", "MCP"),
                                  ("pytorch", "PyTorch"), ("huggingface", "Transformers"), ("scikitlearn", "scikit-learn")]),
    ("Back end and data", "teal", [("python", "Python"), ("fastapi", "FastAPI"), ("postgresql", "Postgres"),
                                   ("supabase", "Supabase"), ("pandas", "pandas"), ("numpy", "NumPy")]),
    ("Front end and delivery", "violet", [("typescript", "TypeScript"), ("react", "React"), ("streamlit", "Streamlit"),
                                          ("flask", "Flask"), ("redis", "Redis"), ("docker", "Docker")]),
]
CSS = """
.i{animation:rise .7s cubic-bezier(.2,.8,.2,1) both}
.u{animation:wide .9s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:left}
@keyframes rise{from{opacity:0;transform:translateY(12px)}}
@keyframes wide{from{transform:scaleX(0)}}
"""


def icon(name, x, y, size, fill):
    path = re.search(r'<path d="([^"]+)"', (HERE / "icons" / f"{name}.svg").read_text(encoding="utf-8")).group(1)
    return f'<path transform="translate({x} {y}) scale({size / 24:.4f})" fill="{fill}" d="{path}"/>'


def main():
    for theme, c in THEMES.items():
        body = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{c["bg"]}" stroke="{c["edge"]}"/>']
        for g, (title, colour, tools) in enumerate(GROUPS):
            left = 48 + g * 378
            body += [text(left, 64, title, 24, c["ink"], "serif"),
                     f'<rect class="u" x="{left}" y="84" width="340" height="3" rx="1.5" fill="{c[colour]}"/>']
            for i, (name, label) in enumerate(tools):
                x, y = left + (i % 2) * 186, 122 + (i // 2) * 62
                body.append(f'<g class="i" style="animation-delay:{0.12 * i + 0.1 * g:.2f}s">{icon(name, x, y, 30, c[colour])}'
                            f'{text(x + 44, y + 22, label, 19, c["ink"])}</g>')
        names = ", ".join(label for *_, tools in GROUPS for _, label in tools)
        save("stack", theme, svg(W, H, "".join(body), "Tools I use", names, CSS))
    print("stack ok")


if __name__ == "__main__":
    main()
