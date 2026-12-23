"""Profile picture: a hidden common cause (top) behind two linked effects."""

from svgkit import ASSETS

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">
<rect width="1000" height="1000" fill="#f3eee4"/>
<g transform="translate(500 505) scale(1.2) translate(-500 -484)">
<path d="M330 668H670" stroke="#59636e" stroke-width="26" stroke-linecap="round" stroke-dasharray="1 56" fill="none"/>
<g stroke="#18202a" stroke-width="30" stroke-linecap="round" stroke-linejoin="round" fill="none">
<path d="M456 382L342 552M331 482L336 561L411 536"/><path d="M544 382L658 552M669 482L664 561L589 536"/></g>
<circle cx="500" cy="300" r="104" fill="#d9482b"/>
<circle cx="268" cy="668" r="84" fill="#008e9a"/><circle cx="732" cy="668" r="84" fill="#5b5fc7"/>
</g></svg>
"""

if __name__ == "__main__":
    (ASSETS / "avatar.svg").write_text(SVG, encoding="utf-8", newline="\n")
