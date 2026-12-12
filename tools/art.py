"""Original artwork for the pack: writes SVG sources to art/, which tools/render_art.js renders
to the PNGs in images/. These are original drawings of what each item is, in a bold cartoon
style; they are not copies of the game's own art.

Usage: python3 -I tools/art.py   (then: node tools/render_art.js)
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate import MAP_W, MAP_H, code_of, planet_positions  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = "#15122b"
S = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
T = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'

DEFS = """
<linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6f8fc"/><stop offset=".5" stop-color="#b3bccb"/><stop offset="1" stop-color="#6b7488"/></linearGradient>
<linearGradient id="dark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6e7686"/><stop offset="1" stop-color="#262b37"/></linearGradient>
<linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8a7a"/><stop offset=".5" stop-color="#e03434"/><stop offset="1" stop-color="#8e1414"/></linearGradient>
<linearGradient id="blue" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9adcff"/><stop offset=".5" stop-color="#2f86e0"/><stop offset="1" stop-color="#1a4590"/></linearGradient>
<linearGradient id="green" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c4f77a"/><stop offset=".5" stop-color="#4cb83a"/><stop offset="1" stop-color="#1f6a1d"/></linearGradient>
<linearGradient id="yellow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff59a"/><stop offset=".5" stop-color="#f6c12c"/><stop offset="1" stop-color="#b8740a"/></linearGradient>
<linearGradient id="orange" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd585"/><stop offset=".5" stop-color="#ff8a2a"/><stop offset="1" stop-color="#b8420c"/></linearGradient>
<linearGradient id="purple" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ebc4ff"/><stop offset=".5" stop-color="#9b4ce0"/><stop offset="1" stop-color="#4f1a88"/></linearGradient>
<linearGradient id="cyan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d4fcff"/><stop offset=".5" stop-color="#3fd6e8"/><stop offset="1" stop-color="#147a90"/></linearGradient>
<linearGradient id="glove" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eef1f7"/><stop offset=".55" stop-color="#a6afc4"/><stop offset="1" stop-color="#5a6380"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7b0"/><stop offset=".45" stop-color="#ffcf3a"/><stop offset="1" stop-color="#a86a00"/></linearGradient>
<linearGradient id="board" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff5d3a"/><stop offset="1" stop-color="#ffb22e"/></linearGradient>
<radialGradient id="glass" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#ffffff" stop-opacity=".95"/><stop offset=".35" stop-color="#aee9ff" stop-opacity=".8"/><stop offset="1" stop-color="#2a6fb0" stop-opacity=".85"/></radialGradient>
<radialGradient id="flame" cx=".5" cy=".25" r=".8"><stop offset="0" stop-color="#fffbd0"/><stop offset=".35" stop-color="#ffc23a"/><stop offset=".8" stop-color="#ff5a1a"/><stop offset="1" stop-color="#d0200a"/></radialGradient>
<radialGradient id="bomb" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#8f97a8"/><stop offset=".5" stop-color="#3b4150"/><stop offset="1" stop-color="#14161e"/></radialGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffffff" stop-opacity=".9"/><stop offset=".4" stop-color="#7fe9ff" stop-opacity=".6"/><stop offset="1" stop-color="#7fe9ff" stop-opacity="0"/></radialGradient>
<filter id="goldify" color-interpolation-filters="sRGB">
  <feColorMatrix type="saturate" values="0"/>
  <feComponentTransfer>
    <feFuncR type="table" tableValues="0.10 0.62 0.98 1 1"/>
    <feFuncG type="table" tableValues="0.06 0.38 0.74 0.92 1"/>
    <feFuncB type="table" tableValues="0.04 0.06 0.12 0.45 0.85"/>
  </feComponentTransfer>
</filter>
"""


def svg(body, w=128, h=128):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"<defs>{DEFS}</defs>{body}</svg>")


def shine(x, y, w, h, r=4):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#fff" opacity=".55"/>'


def hexnut(cx, cy, r, fill="url(#gold)", sw=3):
    pts = " ".join(f"{cx + r * math.cos(math.radians(a)):.1f},{cy + r * math.sin(math.radians(a)):.1f}"
                   for a in range(30, 390, 60))
    return (f'<polygon points="{pts}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .42:.1f}" fill="{INK}" opacity=".75"/>')


def star(cx, cy, r, fill="#fffbe0", points=4, inner=.35):
    pts = []
    for i in range(points * 2):
        a = math.pi * i / points - math.pi / 2
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def burst(cx, cy, r, fill="url(#yellow)", points=10):
    pts = []
    for i in range(points * 2):
        a = math.pi * i / points
        rr = r if i % 2 == 0 else r * .62
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" {T}/>'


def glove(x=6, y=60, cuff="url(#red)"):
    """An open gloved hand, bottom-left, palm up-right, holding something above it."""
    return f"""<g transform="translate({x},{y}) rotate(-22 24 34)">
  <rect x="4" y="48" width="38" height="18" rx="6" fill="{cuff}" {S}/>
  <rect x="3" y="4" width="10" height="24" rx="5" fill="url(#glove)" {T}/>
  <rect x="13" y="0" width="10" height="26" rx="5" fill="url(#glove)" {T}/>
  <rect x="23" y="1" width="10" height="26" rx="5" fill="url(#glove)" {T}/>
  <rect x="33" y="6" width="10" height="22" rx="5" fill="url(#glove)" {T}/>
  <rect x="2" y="18" width="42" height="34" rx="11" fill="url(#glove)" {S}/>
  <ellipse cx="-2" cy="34" rx="7" ry="12" fill="url(#glove)" {S} transform="rotate(-25 -2 34)"/>
  <path d="M12 30 C18 36 28 36 34 30" fill="none" {T} opacity=".6"/>
  {shine(8, 22, 8, 16, 3)}
</g>"""

def boot(color, sole):
    return f"""
<path d="M30 18 L64 18 L66 62 L100 68 C112 70 114 86 106 92 L26 92 Z" fill="{color}" {S}/>
<rect x="28" y="14" width="40" height="12" rx="5" fill="url(#metal)" {S}/>
<path d="M66 62 C62 72 70 78 80 76" fill="none" {T}/>
<path d="M36 40 L60 40 M36 52 L60 52" {T} opacity=".6"/>
{shine(34, 30, 6, 22, 3)}
{sole}"""


# ---------------------------------------------------------------- items
ICONS = {}

ICONS["Heli-Pack"] = f"""
<rect x="36" y="50" width="56" height="64" rx="14" fill="url(#yellow)" {S}/>
<rect x="47" y="64" width="34" height="32" rx="7" fill="url(#dark)" {T}/>
<circle cx="64" cy="80" r="7" fill="#7fe9ff" {T}/>
<rect x="59" y="28" width="10" height="24" rx="3" fill="url(#metal)" {S}/>
<ellipse cx="64" cy="26" rx="58" ry="8" fill="url(#metal)" {S} transform="rotate(-6 64 26)"/>
<ellipse cx="64" cy="26" rx="40" ry="5" fill="#dfe6f2" opacity=".55" transform="rotate(16 64 26)"/>
<circle cx="64" cy="26" r="9" fill="url(#red)" {S}/>
<path d="M14 40 Q24 46 34 44 M94 44 Q104 46 114 40" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".8"/>
{shine(42, 56, 8, 30)}"""

ICONS["Thruster-Pack"] = f"""
<path d="M42 84 L36 100 C40 112 46 120 49 124 C52 120 58 112 60 100 L56 84 Z" fill="url(#flame)"/>
<path d="M72 84 L68 100 C70 112 76 120 79 124 C82 120 88 112 92 100 L86 84 Z" fill="url(#flame)"/>
<rect x="34" y="16" width="60" height="64" rx="14" fill="url(#red)" {S}/>
<rect x="46" y="28" width="36" height="30" rx="7" fill="url(#dark)" {T}/>
<path d="M54 36 L74 36 M54 44 L74 44 M54 52 L66 52" stroke="#ffcf3a" stroke-width="3" stroke-linecap="round"/>
<path d="M40 78 L58 78 L54 92 L44 92 Z" fill="url(#metal)" {S}/>
<path d="M70 78 L88 78 L84 92 L74 92 Z" fill="url(#metal)" {S}/>
{shine(40, 22, 8, 30)}"""

ICONS["Hydro-Pack"] = f"""
<circle cx="102" cy="28" r="7" fill="#bff0ff" {T}/><circle cx="112" cy="48" r="4" fill="#bff0ff" {T}/>
<circle cx="22" cy="40" r="5" fill="#bff0ff" {T}/>
<rect x="34" y="12" width="60" height="62" rx="14" fill="url(#blue)" {S}/>
<path d="M44 30 C54 24 74 24 84 30" fill="none" stroke="#bff0ff" stroke-width="4" stroke-linecap="round"/>
<circle cx="64" cy="94" r="24" fill="url(#dark)" {S}/>
<g transform="rotate(20 64 94)">
<ellipse cx="64" cy="80" rx="6" ry="13" fill="url(#metal)" {T}/>
<ellipse cx="64" cy="80" rx="6" ry="13" fill="url(#metal)" {T} transform="rotate(120 64 94)"/>
<ellipse cx="64" cy="80" rx="6" ry="13" fill="url(#metal)" {T} transform="rotate(240 64 94)"/></g>
<circle cx="64" cy="94" r="6" fill="url(#yellow)" {T}/>
{shine(40, 18, 8, 28)}"""

ICONS["Sonic Summoner"] = f"""
<path d="M74 52 A30 30 0 0 1 86 92" fill="none" stroke="#3fd6e8" stroke-width="7" stroke-linecap="round"/>
<path d="M86 34 A50 50 0 0 1 104 100" fill="none" stroke="#3fd6e8" stroke-width="7" stroke-linecap="round" opacity=".75"/>
<path d="M98 18 A70 70 0 0 1 120 106" fill="none" stroke="#3fd6e8" stroke-width="7" stroke-linecap="round" opacity=".5"/>
<rect x="10" y="62" width="64" height="48" rx="16" fill="url(#metal)" {S}/>
<rect x="10" y="74" width="64" height="10" fill="url(#dark)" opacity=".5"/>
<circle cx="44" cy="86" r="17" fill="url(#dark)" {S}/>
<circle cx="44" cy="86" r="9" fill="url(#orange)" {T}/>
<circle cx="44" cy="86" r="3" fill="{INK}"/>
{shine(16, 66, 30, 5, 3)}"""

ICONS["O2 Mask"] = f"""
<path d="M100 96 C116 96 118 74 108 66" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>
<path d="M100 96 C116 96 118 74 108 66" fill="none" stroke="#9aa3b8" stroke-width="5" stroke-linecap="round"/>
<rect x="98" y="40" width="20" height="34" rx="9" fill="url(#green)" {S}/>
<circle cx="60" cy="56" r="42" fill="url(#glass)" {S}/>
<path d="M32 40 A32 32 0 0 1 56 22" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".9"/>
<rect x="18" y="90" width="84" height="22" rx="11" fill="url(#metal)" {S}/>
<circle cx="34" cy="101" r="4" fill="{INK}"/><circle cx="86" cy="101" r="4" fill="{INK}"/>"""

ICONS["Pilot's Helmet"] = f"""
<path d="M64 12 L76 36 L52 36 Z" fill="url(#red)" {S}/>
<path d="M18 84 C18 30 110 30 110 84 L110 96 C110 106 18 106 18 96 Z" fill="url(#blue)" {S}/>
<rect x="26" y="58" width="76" height="28" rx="14" fill="url(#dark)" {S}/>
<circle cx="47" cy="72" r="11" fill="url(#glass)" {T}/><circle cx="81" cy="72" r="11" fill="url(#glass)" {T}/>
<circle cx="18" cy="88" r="9" fill="url(#metal)" {S}/><circle cx="110" cy="88" r="9" fill="url(#metal)" {S}/>
<path d="M36 42 C46 36 60 34 72 35" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>"""

ICONS["Swingshot"] = f"""
<path d="M46 80 C58 70 60 60 72 56 C82 52 84 46 90 40" fill="none" stroke="{INK}" stroke-width="5" stroke-dasharray="6 4" stroke-linecap="round"/>
<g transform="rotate(-40 98 32)">
<rect x="92" y="6" width="9" height="20" rx="4" fill="url(#green)" {T}/>
<rect x="80" y="10" width="9" height="20" rx="4" fill="url(#green)" {T} transform="rotate(-25 84 30)"/>
<rect x="105" y="10" width="9" height="20" rx="4" fill="url(#green)" {T} transform="rotate(25 109 30)"/></g>
<circle cx="96" cy="36" r="13" fill="url(#green)" {S}/>
<circle cx="96" cy="36" r="5" fill="#eaffc8"/>
<path d="M14 96 L40 70 L58 86 L34 112 Z" fill="url(#dark)" {S}/>
<path d="M40 70 L52 58 L66 72 L58 86 Z" fill="url(#metal)" {S}/>
<rect x="20" y="96" width="18" height="24" rx="6" fill="url(#orange)" {S} transform="rotate(45 29 108)"/>
<circle cx="52" cy="72" r="5" fill="#3fd6e8" {T}/>"""

ICONS["Hydrodisplacer"] = f"""
<path d="M98 8 C106 20 112 28 112 36 A14 14 0 0 1 84 36 C84 28 90 20 98 8 Z" fill="url(#blue)" {S}/>
<path d="M92 34 A6 6 0 0 0 98 40" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
<rect x="84" y="62" width="30" height="16" rx="5" fill="url(#dark)" {S}/>
<rect x="22" y="38" width="64" height="76" rx="14" fill="url(#metal)" {S}/>
<rect x="32" y="56" width="44" height="40" rx="6" fill="#0f3d6e" {T}/>
<path d="M33 76 Q44 68 54 76 T75 76 L75 95 L33 95 Z" fill="url(#cyan)"/>
<rect x="34" y="28" width="40" height="14" rx="5" fill="url(#yellow)" {S}/>
{shine(27, 44, 6, 60, 3)}"""

ICONS["Trespasser"] = f"""
<rect x="52" y="96" width="24" height="26" rx="6" fill="url(#dark)" {S}/>
<circle cx="64" cy="58" r="50" fill="url(#dark)" {S}/>
<circle cx="64" cy="58" r="40" fill="none" stroke="#3fd6e8" stroke-width="7" stroke-dasharray="52 12"/>
<circle cx="64" cy="58" r="28" fill="none" stroke="#7fe9ff" stroke-width="7" stroke-dasharray="30 14" transform="rotate(40 64 58)"/>
<circle cx="64" cy="58" r="16" fill="none" stroke="#c8fbff" stroke-width="6" stroke-dasharray="20 10" transform="rotate(80 64 58)"/>
<path d="M64 58 L112 20" stroke="#ff3b3b" stroke-width="5" stroke-linecap="round"/>
<circle cx="64" cy="58" r="8" fill="url(#red)" {T}/>"""

ICONS["Metal Detector"] = f"""
<path d="M72 62 A18 18 0 0 1 108 62 M64 50 A28 28 0 0 1 116 50" fill="none" stroke="#ffcf3a" stroke-width="5" stroke-linecap="round"/>
<line x1="30" y1="20" x2="82" y2="98" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>
<line x1="30" y1="20" x2="82" y2="98" stroke="#c4ccda" stroke-width="5" stroke-linecap="round"/>
<rect x="16" y="10" width="30" height="16" rx="7" fill="url(#orange)" {S} transform="rotate(56 31 18)"/>
<rect x="44" y="50" width="16" height="14" rx="4" fill="url(#dark)" {S} transform="rotate(56 52 57)"/>
<ellipse cx="90" cy="104" rx="30" ry="13" fill="url(#green)" {S}/>
<ellipse cx="90" cy="102" rx="16" ry="6" fill="url(#dark)" {T}/>"""

ICONS["Magneboots"] = boot("url(#blue)", f"""
<rect x="22" y="90" width="90" height="14" rx="5" fill="url(#red)" {S}/>
<rect x="22" y="90" width="16" height="14" rx="4" fill="url(#metal)" {S}/>
<rect x="96" y="90" width="16" height="14" rx="4" fill="url(#metal)" {S}/>
<path d="M30 112 Q46 124 62 112 M70 112 Q86 124 102 112" fill="none" stroke="#3fd6e8" stroke-width="4" stroke-linecap="round"/>""")

ICONS["Grindboots"] = boot("url(#orange)", f"""
<rect x="22" y="90" width="90" height="12" rx="5" fill="url(#dark)" {S}/>
<rect x="34" y="98" width="66" height="8" rx="3" fill="url(#metal)" {T}/>
<rect x="4" y="110" width="120" height="8" rx="4" fill="url(#metal)" {S}/>
{star(16, 100, 9, "#ffe066")}{star(8, 88, 6, "#fff3b0")}{star(26, 92, 5, "#ffb03a")}""")

ICONS["Hologuise"] = f"""
<path d="M40 104 L22 22 L106 22 L88 104 Z" fill="#7fe9ff" opacity=".22"/>
<g fill="#7fe9ff" fill-opacity=".55" stroke="#2fc4dc" stroke-width="3">
<circle cx="64" cy="36" r="13"/>
<path d="M44 92 L46 62 C46 54 54 52 64 52 C74 52 82 54 82 62 L84 92 Z"/></g>
<path d="M46 62 L82 62 M45 72 L83 72 M45 82 L83 82" stroke="#d4fcff" stroke-width="2" opacity=".8"/>
<rect x="66" y="30" width="10" height="6" rx="2" fill="#d4fcff"/>
<ellipse cx="64" cy="108" rx="38" ry="12" fill="url(#dark)" {S}/>
<ellipse cx="64" cy="104" rx="20" ry="5" fill="#7fe9ff" {T}/>"""

ICONS["PDA"] = f"""
<line x1="84" y1="16" x2="96" y2="2" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
<circle cx="97" cy="4" r="4" fill="url(#red)" {T}/>
<rect x="30" y="14" width="68" height="104" rx="14" fill="url(#purple)" {S}/>
<rect x="38" y="24" width="52" height="48" rx="5" fill="#0d2a1e" {T}/>
<path d="M42 62 L52 50 L60 56 L72 38 L86 46" fill="none" stroke="#6bff9e" stroke-width="3" stroke-linecap="round"/>
<path d="M42 32 L62 32" stroke="#6bff9e" stroke-width="3" stroke-linecap="round" opacity=".7"/>
<path d="M44 84 h16 M52 76 v16" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<circle cx="76" cy="80" r="5" fill="url(#yellow)" {T}/><circle cx="84" cy="92" r="5" fill="url(#green)" {T}/>
<rect x="46" y="102" width="36" height="6" rx="3" fill="url(#dark)"/>"""

ICONS["Hoverboard"] = f"""
<ellipse cx="66" cy="96" rx="50" ry="9" fill="#7fe9ff" opacity=".45"/>
<path d="M10 82 L2 80 L4 92 L12 90 Z" fill="url(#flame)"/>
<path d="M12 72 C10 58 118 50 120 64 C122 76 16 92 12 72 Z" fill="url(#board)" {S}/>
<path d="M22 72 C50 64 90 60 112 62" fill="none" stroke="#fff3b0" stroke-width="4" stroke-linecap="round"/>
<rect x="40" y="60" width="16" height="7" rx="3" fill="url(#dark)" transform="rotate(-6 48 63)"/>
<rect x="78" y="56" width="16" height="7" rx="3" fill="url(#dark)" transform="rotate(-6 86 59)"/>
<rect x="20" y="78" width="18" height="12" rx="4" fill="url(#metal)" {T}/>
<rect x="92" y="70" width="18" height="12" rx="4" fill="url(#metal)" {T}/>"""

ICONS["Map-o-Matic"] = f"""
<path d="M10 34 L44 22 L84 34 L118 22 L118 102 L84 114 L44 102 L10 114 Z" fill="#f3e2b0" {S}/>
<path d="M44 22 L44 102 M84 34 L84 114" {T}/>
<path d="M44 22 L84 34 L84 114 L44 102 Z" fill="#000" opacity=".1"/>
<path d="M18 52 C22 46 32 44 36 50 M56 64 C64 56 74 60 78 66 M94 48 C100 44 108 48 108 56" fill="none" stroke="#5aa86a" stroke-width="5" stroke-linecap="round"/>
<path d="M22 94 C40 80 56 92 70 78 S96 62 98 58" fill="none" stroke="#e03434" stroke-width="4" stroke-dasharray="6 5" stroke-linecap="round"/>
<path d="M98 58 C88 44 88 36 98 30 C108 36 108 44 98 58 Z" fill="url(#red)" {T}/>
<circle cx="98" cy="38" r="4" fill="#fff"/>"""

ICONS["Bolt Grabber"] = f"""
<path d="M18 30 L18 70 A26 26 0 0 0 70 70 L70 30" fill="none" stroke="{INK}" stroke-width="26" stroke-linejoin="round"/>
<path d="M18 30 L18 70 A26 26 0 0 0 70 70 L70 30" fill="none" stroke="#e03434" stroke-width="18"/>
<rect x="5" y="16" width="26" height="22" rx="4" fill="url(#metal)" {S}/>
<rect x="57" y="16" width="26" height="22" rx="4" fill="url(#metal)" {S}/>
<path d="M86 64 L100 64 M90 84 L108 84 M88 104 L102 104" stroke="#7fe9ff" stroke-width="4" stroke-linecap="round"/>
{hexnut(112, 62, 10)}{hexnut(120, 88, 8)}{hexnut(108, 108, 9)}"""

ICONS["Persuader"] = f"""
<path d="M80 34 A20 20 0 0 1 100 54 M84 18 A36 36 0 0 1 116 50" fill="none" stroke="#ffcf3a" stroke-width="5" stroke-linecap="round"/>
<line x1="70" y1="42" x2="80" y2="22" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
<circle cx="81" cy="20" r="5" fill="url(#red)" {T}/>
<rect x="26" y="38" width="48" height="80" rx="12" fill="url(#yellow)" {S} transform="rotate(-18 50 78)"/>
<g transform="rotate(-18 50 78)">
<rect x="34" y="48" width="32" height="18" rx="4" fill="url(#dark)" {T}/>
<circle cx="42" cy="80" r="6" fill="url(#red)" {T}/><circle cx="58" cy="80" r="6" fill="url(#green)" {T}/>
<circle cx="42" cy="98" r="6" fill="url(#blue)" {T}/><circle cx="58" cy="98" r="6" fill="url(#dark)" {T}/></g>"""

ICONS["Platinum Zoomerator"] = f"""
<path d="M6 54 L36 54 M2 70 L30 70 M10 86 L38 86" stroke="#7fe9ff" stroke-width="5" stroke-linecap="round"/>
<path d="M56 40 L40 16 L76 40 Z" fill="url(#metal)" {S}/>
<path d="M56 96 L40 120 L76 96 Z" fill="url(#metal)" {S}/>
<path d="M36 52 L92 50 C112 52 122 62 122 68 C122 74 112 84 92 86 L36 84 Z" fill="url(#metal)" {S}/>
<path d="M26 56 L38 54 L38 82 L26 80 Z" fill="url(#flame)" {T}/>
<ellipse cx="98" cy="64" rx="12" ry="7" fill="url(#glass)" {T}/>
<path d="M44 72 L94 74" stroke="#2f86e0" stroke-width="5" stroke-linecap="round"/>
{shine(44, 56, 40, 5, 3)}"""

ICONS["Raritanium"] = f"""
<path d="M14 112 C16 96 30 88 64 88 C98 88 112 96 114 112 Z" fill="url(#dark)" {S}/>
<path d="M30 96 L24 56 L38 40 L48 58 L44 98 Z" fill="url(#purple)" {S}/>
<path d="M50 98 L48 34 L64 10 L80 34 L78 98 Z" fill="url(#purple)" {S}/>
<path d="M82 98 L84 50 L98 36 L106 58 L98 100 Z" fill="url(#purple)" {S}/>
<path d="M64 10 L64 98 M38 40 L36 96 M98 36 L92 98" stroke="#f3dcff" stroke-width="3" opacity=".7"/>
<path d="M50 40 L60 22 L62 60 Z" fill="#fff" opacity=".45"/>
{star(104, 22, 9)}{star(22, 34, 6)}"""

ICONS["CodeBot"] = f"""
<line x1="64" y1="18" x2="64" y2="6" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
<circle cx="64" cy="6" r="5" fill="url(#red)" {T}/>
<rect x="30" y="18" width="68" height="50" rx="16" fill="url(#metal)" {S}/>
<rect x="38" y="28" width="52" height="28" rx="10" fill="#10202e" {T}/>
<circle cx="52" cy="42" r="6" fill="#3fd6e8"/><circle cx="76" cy="42" r="6" fill="#3fd6e8"/>
<rect x="38" y="70" width="52" height="44" rx="12" fill="url(#blue)" {S}/>
<path d="M54 82 L46 92 L54 102 M74 82 L82 92 L74 102 M68 80 L60 104" fill="none" stroke="#c4f77a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="18" y="78" width="16" height="28" rx="7" fill="url(#metal)" {S}/>
<rect x="94" y="78" width="16" height="28" rx="7" fill="url(#metal)" {S}/>"""


def nanotech(liquid, plus):
    return f"""
<rect x="40" y="10" width="48" height="16" rx="5" fill="url(#metal)" {S}/>
<rect x="30" y="22" width="68" height="96" rx="20" fill="url(#glass)" {S}/>
<path d="M34 64 Q48 56 64 64 T94 64 L94 98 A16 16 0 0 1 78 114 L50 114 A16 16 0 0 1 34 98 Z" fill="{liquid}" opacity=".95"/>
<rect x="30" y="22" width="68" height="96" rx="20" fill="none" {S}/>
{plus}
<path d="M40 36 L40 56" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".85"/>"""


def plus_sign(cx, cy, r):
    return (f'<path d="M{cx - r} {cy} H{cx + r} M{cx} {cy - r} V{cy + r}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M{cx - r} {cy} H{cx + r} M{cx} {cy - r} V{cy + r}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>')


ICONS["Premium Nanotech"] = nanotech("url(#green)", plus_sign(64, 88, 12))
ICONS["Ultra Nanotech"] = nanotech("url(#red)", plus_sign(52, 88, 9) + plus_sign(78, 88, 9)) + star(104, 18, 10)

# ---------------------------------------------------------------- weapons
ICONS["Suck Cannon"] = f"""<g transform="rotate(-30 64 64)">
<path d="M66 44 L106 22 L106 104 L66 82 Z" fill="url(#metal)" {S}/>
<ellipse cx="106" cy="63" rx="10" ry="41" fill="#1a1d28" {S}/>
<path d="M104 46 C96 52 96 72 104 80 M100 56 C96 60 96 66 100 70" fill="none" stroke="#7fe9ff" stroke-width="3" stroke-linecap="round"/>
<rect x="10" y="48" width="60" height="30" rx="10" fill="url(#green)" {S}/>
<rect x="24" y="76" width="16" height="30" rx="6" fill="url(#dark)" {S}/>
<rect x="18" y="38" width="30" height="12" rx="5" fill="url(#dark)" {S}/>
<path d="M18 56 L62 56" stroke="#eaffc8" stroke-width="4" stroke-linecap="round" opacity=".8"/>
<path d="M118 30 L110 36 M122 62 L114 62 M118 94 L110 88" stroke="#fff" stroke-width="3" stroke-linecap="round"/></g>"""

ICONS["Bomb Glove"] = glove() + f"""
<path d="M98 26 C104 16 112 14 118 8" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
{star(118, 8, 9, "#ffe066", 6, .45)}
<rect x="88" y="22" width="16" height="12" rx="3" fill="url(#metal)" {S} transform="rotate(30 96 28)"/>
<circle cx="82" cy="50" r="26" fill="url(#bomb)" {S}/>
<path d="M68 40 A16 16 0 0 1 80 32" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>"""

ICONS["Devastator"] = f"""<g transform="rotate(-30 64 64)">
<circle cx="8" cy="62" r="10" fill="#cfd4dd" opacity=".85"/><circle cx="-2" cy="50" r="7" fill="#cfd4dd" opacity=".7"/>
<path d="M96 54 L118 54 L128 64 L118 74 L96 74 Z" fill="url(#red)" {S}/>
<path d="M104 54 L98 44 L94 54 M104 74 L98 84 L94 74" fill="url(#red)" {T}/>
<rect x="12" y="48" width="88" height="30" rx="12" fill="url(#green)" {S}/>
<rect x="88" y="44" width="14" height="38" rx="5" fill="url(#dark)" {S}/>
<rect x="36" y="32" width="30" height="14" rx="6" fill="url(#dark)" {S}/>
<circle cx="66" cy="39" r="5" fill="url(#glass)" {T}/>
<rect x="46" y="76" width="16" height="28" rx="6" fill="url(#dark)" {S}/>
<path d="M20 56 L84 56" stroke="#eaffc8" stroke-width="4" stroke-linecap="round" opacity=".8"/></g>"""

ICONS["Visibomb Gun"] = f"""<g transform="rotate(-30 64 64)">
<path d="M94 54 L114 54 C124 54 128 60 128 64 C128 68 124 74 114 74 L94 74 Z" fill="url(#metal)" {S}/>
<circle cx="116" cy="64" r="5" fill="#ff3b3b" stroke="{INK}" stroke-width="2"/>
<rect x="8" y="48" width="88" height="30" rx="12" fill="url(#purple)" {S}/>
<rect x="84" y="44" width="14" height="38" rx="5" fill="url(#dark)" {S}/>
<circle cx="48" cy="40" r="18" fill="url(#dark)" {S}/>
<circle cx="48" cy="40" r="11" fill="url(#glass)" {T}/>
<circle cx="51" cy="38" r="4" fill="{INK}"/>
<rect x="30" y="76" width="16" height="28" rx="6" fill="url(#dark)" {S}/>
<path d="M16 66 L80 66" stroke="#f3dcff" stroke-width="4" stroke-linecap="round" opacity=".8"/></g>"""

ICONS["Taunter"] = f"""
<path d="M20 60 L60 44 L60 92 L20 76 Z" fill="url(#orange)" {S}/>
<path d="M60 36 C82 30 92 26 102 18 L102 118 C92 110 82 106 60 100 Z" fill="url(#yellow)" {S}/>
<ellipse cx="102" cy="68" rx="10" ry="50" fill="url(#dark)" {S}/>
<rect x="10" y="58" width="14" height="20" rx="4" fill="url(#dark)" {S}/>
<path d="M108 30 l0 -18 l12 -4 l0 18" fill="none" {T}/>
<circle cx="104" cy="30" r="5" fill="{INK}"/><circle cx="116" cy="26" r="5" fill="{INK}"/>"""

ICONS["Blaster"] = f"""
<path d="M86 50 L124 44 L124 56 L86 60 Z" fill="#ff5a3a" opacity=".9"/>
<path d="M92 52 L124 48 L124 52 L92 56 Z" fill="#fff3b0"/>
<rect x="18" y="38" width="64" height="26" rx="8" fill="url(#red)" {S}/>
<rect x="74" y="44" width="18" height="14" rx="4" fill="url(#metal)" {S}/>
<path d="M28 62 L50 62 L44 104 C43 110 26 110 24 104 Z" fill="url(#dark)" {S}/>
<path d="M50 62 C56 72 60 76 66 74" fill="none" {S}/>
<circle cx="40" cy="50" r="7" fill="#7fe9ff" {T}/>
{shine(24, 42, 40, 5, 3)}"""

ICONS["Pyrocitor"] = f"""
<path d="M74 48 C94 30 120 34 124 52 C126 66 110 82 88 76 C100 70 104 62 96 56 C92 64 84 64 74 64 Z" fill="url(#flame)"/>
<path d="M78 52 C92 44 108 46 110 56 C104 62 92 62 80 60 Z" fill="#fffbd0" opacity=".9"/>
<rect x="14" y="44" width="64" height="24" rx="8" fill="url(#orange)" {S}/>
<rect x="26" y="20" width="36" height="20" rx="9" fill="url(#red)" {S}/>
<line x1="44" y1="40" x2="44" y2="46" {S}/>
<rect x="70" y="48" width="12" height="16" rx="3" fill="url(#metal)" {S}/>
<path d="M28 66 L46 66 L40 104 C38 110 24 110 22 104 Z" fill="url(#dark)" {S}/>"""

MINE = f"""<g>{''.join(f'<polygon points="80,14 73,32 87,32" fill="url(#metal)" {T} transform="rotate({a} 80 50)"/>' for a in range(0, 360, 45))}
<circle cx="80" cy="50" r="22" fill="url(#bomb)" {S}/>
<circle cx="80" cy="50" r="7" fill="#ff3b3b" {T}/><circle cx="80" cy="50" r="13" fill="url(#glow)" opacity=".4"/></g>"""
ICONS["Mine Glove"] = glove(cuff="url(#green)") + MINE

ICONS["Walloper"] = burst(86, 46, 38) + f"""
<g transform="rotate(-30 60 70)">
<rect x="16" y="78" width="40" height="30" rx="8" fill="url(#metal)" {S}/>
<path d="M40 50 C40 26 62 18 84 22 C108 26 114 46 110 66 C106 86 88 96 64 94 C48 92 40 80 40 50 Z" fill="url(#red)" {S}/>
<path d="M64 26 C60 40 60 52 66 60 M86 26 C82 40 82 52 88 62" fill="none" {T} opacity=".6"/>
<path d="M44 58 C52 68 64 68 70 60" fill="none" {S}/>
<path d="M52 30 C60 26 70 26 76 28" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".6"/></g>"""

ICONS["Tesla Claw"] = f"""<g transform="rotate(-24 64 64)">
<rect x="20" y="70" width="16" height="30" rx="6" fill="url(#dark)" {S}/>
<path d="M56 54 C70 30 92 26 104 36 C90 38 80 44 72 58 Z" fill="url(#metal)" {S}/>
<path d="M56 74 C70 98 92 102 104 92 C90 90 80 84 72 70 Z" fill="url(#metal)" {S}/>
<rect x="6" y="48" width="58" height="32" rx="12" fill="url(#blue)" {S}/>
<circle cx="66" cy="64" r="9" fill="url(#cyan)" {S}/>
<circle cx="94" cy="64" r="26" fill="url(#glow)"/>
<path d="M70 64 L84 56 L88 68 L102 58 L104 70 L124 62" fill="none" stroke="#3fd6e8" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/>
<path d="M70 64 L84 56 L88 68 L102 58 L104 70 L124 62" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>
<path d="M98 36 L108 26 M100 92 L112 100" stroke="#7fe9ff" stroke-width="3" stroke-linecap="round"/>
<path d="M14 56 L56 56" stroke="#d4fcff" stroke-width="4" stroke-linecap="round" opacity=".8"/></g>"""

def minibot(cx, cy, s=1.0):
    return f"""<g transform="translate({cx},{cy}) scale({s})">
<path d="M-12 14 L-16 24 M12 14 L16 24" {S}/>
<circle cx="0" cy="0" r="18" fill="url(#red)" {S}/>
<path d="M-10 -6 L-3 -2 M10 -6 L3 -2" {T}/>
<circle cx="-6" cy="2" r="3.5" fill="#ffe066" stroke="{INK}" stroke-width="2"/><circle cx="6" cy="2" r="3.5" fill="#ffe066" stroke="{INK}" stroke-width="2"/>
<path d="M-6 11 Q0 7 6 11" fill="none" {T}/>
<line x1="0" y1="-18" x2="0" y2="-26" {T}/><circle cx="0" cy="-27" r="3" fill="url(#yellow)" {T}/></g>"""


ICONS["Glove of Doom"] = glove(cuff="url(#purple)") + minibot(88, 46) + minibot(110, 88, .7)

ICONS["Morph-o-Ray"] = f"""
<path d="M70 52 C80 44 86 60 96 52 S108 44 112 50" fill="none" stroke="#ff7ad6" stroke-width="6" stroke-linecap="round" opacity=".9"/>
<path d="M70 52 C80 44 86 60 96 52 S108 44 112 50" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
<g transform="translate(98,82)">
<path d="M-4 18 L-6 28 M6 18 L8 28" stroke="#ff9a2a" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="0" cy="8" rx="18" ry="13" fill="#fff" {T}/>
<circle cx="12" cy="-8" r="8" fill="#fff" {T}/>
<path d="M8 -16 L10 -22 L14 -17 L17 -21 L17 -14" fill="#e03434" {T}/>
<path d="M19 -9 L26 -6 L19 -4 Z" fill="#ff9a2a" stroke="{INK}" stroke-width="2"/>
<circle cx="13" cy="-9" r="2" fill="{INK}"/></g>
<rect x="14" y="40" width="54" height="24" rx="10" fill="url(#purple)" {S}/>
<ellipse cx="40" cy="52" rx="5" ry="16" fill="url(#metal)" {T}/>
<ellipse cx="54" cy="52" rx="5" ry="15" fill="url(#metal)" {T}/>
<circle cx="70" cy="52" r="8" fill="url(#glow)"/>
<rect x="64" y="46" width="8" height="12" rx="3" fill="url(#yellow)" {T}/>
<path d="M22 62 L40 62 L34 98 C32 104 18 104 16 98 Z" fill="url(#dark)" {S}/>"""

ICONS["R.Y.N.O."] = f"""
<rect x="16" y="98" width="20" height="22" rx="6" fill="url(#dark)" {S}/>
<rect x="92" y="98" width="20" height="22" rx="6" fill="url(#dark)" {S}/>
<polygon points="64,8 112,34 112,90 64,116 16,90 16,34" fill="url(#red)" {S}/>
<polygon points="64,22 98,40 98,84 64,102 30,84 30,40" fill="url(#dark)" {T}/>
{''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="#11131a" {T}/><circle cx="{x}" cy="{y}" r="4.5" fill="url(#orange)"/>' for x, y in [(64, 62), (64, 38), (64, 86), (44, 50), (84, 50), (44, 74), (84, 74)])}
<path d="M26 34 L64 14" stroke="#ffc0b8" stroke-width="4" stroke-linecap="round" opacity=".8"/>"""


def drone(cx, cy):
    return f"""<g transform="translate({cx},{cy})">
<ellipse cx="0" cy="-15" rx="16" ry="4" fill="url(#metal)" {T}/>
<line x1="0" y1="-15" x2="0" y2="-8" {T}/>
<circle cx="0" cy="0" r="11" fill="url(#metal)" {S}/>
<circle cx="0" cy="1" r="4.5" fill="#ff3b3b" stroke="{INK}" stroke-width="2"/></g>"""


ICONS["Drone Device"] = f"""
<ellipse cx="64" cy="72" rx="52" ry="22" fill="none" stroke="#7fe9ff" stroke-width="3" stroke-dasharray="7 6"/>
<rect x="44" y="70" width="40" height="42" rx="10" fill="url(#blue)" {S}/>
<circle cx="64" cy="88" r="9" fill="url(#glow)"/><circle cx="64" cy="88" r="5" fill="#d4fcff" {T}/>
{drone(22, 60)}{drone(64, 34)}{drone(108, 62)}"""

ICONS["Decoy Glove"] = glove(cuff="url(#blue)") + f"""
<path d="M80 84 C78 92 84 98 76 106" fill="none" {T}/>
<path d="M62 74 C60 66 66 62 66 54 C58 50 56 40 62 34 C60 20 70 10 82 12 C94 10 104 20 102 34 C108 40 106 50 98 54 C98 62 104 66 102 74 C96 84 68 84 62 74 Z" fill="#ff8ad0" {S}/>
<circle cx="74" cy="30" r="5" fill="#fff" {T}/><circle cx="90" cy="30" r="5" fill="#fff" {T}/>
<circle cx="75" cy="31" r="2" fill="{INK}"/><circle cx="91" cy="31" r="2" fill="{INK}"/>
<path d="M74 42 Q82 48 90 42" fill="none" {T}/>
<path d="M70 18 C74 14 80 13 84 14" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".7"/>"""

ICONS["Gold Bolt"] = f"""
<rect x="52" y="46" width="24" height="72" rx="6" fill="url(#gold)" {S}/>
{''.join(f'<path d="M53 {y} L75 {y - 6}" {T}/>' for y in range(62, 118, 9))}
<polygon points="64,8 98,22 98,46 64,58 30,46 30,22" fill="url(#gold)" {S}/>
<path d="M30 22 L64 34 L98 22 M64 34 L64 58" {T} opacity=".55" fill="none"/>
<path d="M38 24 L60 16" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"/>
{star(104, 72, 12)}{star(22, 86, 8)}"""

ICONS["victory"] = f"""
<path d="M34 28 C10 28 12 62 40 62 M94 28 C118 28 116 62 88 62" fill="none" stroke="{INK}" stroke-width="10"/>
<path d="M34 28 C10 28 12 62 40 62 M94 28 C118 28 116 62 88 62" fill="none" stroke="#ffcf3a" stroke-width="5"/>
<rect x="38" y="104" width="52" height="16" rx="4" fill="url(#dark)" {S}/>
<rect x="54" y="78" width="20" height="28" fill="url(#gold)" {S}/>
<path d="M30 16 L98 16 C98 56 84 80 64 80 C44 80 30 56 30 16 Z" fill="url(#gold)" {S}/>
{star(64, 44, 15, "#fff7d0", 5, .45)}
<path d="M40 24 C40 40 44 52 50 60" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>"""

WEAPONS = ["Suck Cannon", "Bomb Glove", "Devastator", "Visibomb Gun", "Taunter", "Blaster", "Pyrocitor",
           "Mine Glove", "Walloper", "Tesla Claw", "Glove of Doom", "Morph-o-Ray", "R.Y.N.O.",
           "Drone Device", "Decoy Glove"]
GOLD_BASES = ["Bomb Glove", "Pyrocitor", "Blaster", "Glove of Doom", "Mine Glove", "Devastator",
              "Decoy Glove", "Tesla Claw", "Suck Cannon", "Morph-o-Ray"]
for b in GOLD_BASES:
    ICONS["Gold " + b] = (f'<g filter="url(#goldify)">{ICONS[b]}</g>'
                          + star(108, 106, 13) + star(18, 20, 9) + star(118, 16, 7))

# ---------------------------------------------------------------- planets
# (base light, base dark, feature style, feature colour)
PLANETS = {
    "Veldin": ("#ffb36b", "#a8481a", "dunes", "#d9742e"),
    "Novalis": ("#7fd0ff", "#1d5fa8", "continents", "#5fc24a"),
    "Aridia": ("#ffe39a", "#b8862a", "cracks", "#a8741e"),
    "Kerwan": ("#6f8fd8", "#1b2a66", "city", "#ffe066"),
    "Eudora": ("#8fe07a", "#1f5c2a", "forest", "#2f7d34"),
    "Rilgar": ("#8ff0ff", "#1a7f9a", "bands", "#e8fdff"),
    "Blarg": ("#e2e7f0", "#5a6276", "station", "#3fd6e8"),
    "Umbris": ("#a58fc8", "#3a2a5a", "swamp", "#5f8a4a"),
    "Batalia": ("#e0876b", "#6a2416", "craters", "#4a1a10"),
    "Gaspar": ("#6a5a5a", "#1e1414", "lava", "#ff7a1a"),
    "Orxon": ("#c8f27a", "#4a6a10", "bands", "#8fbf2a"),
    "Pokitaru": ("#7ff6e0", "#128a8a", "islands", "#ffe39a"),
    "Hoven": ("#b8ecff", "#3a7fb0", "ice", "#ffffff"),
    "Gemlik": ("#d8d8e0", "#5a5a68", "craters", "#8a8a98"),
    "Oltanis": ("#c8b8ff", "#4a3a9a", "ring", "#e8e0ff"),
    "Quartu": ("#c8a090", "#4a2a2a", "industrial", "#ff5a3a"),
    "Kalebo III": ("#ff9ad8", "#8a1a6a", "ring", "#ffd8f0"),
    "Drek's Fleet": ("#ff7a5a", "#5a1010", "fleet", "#2a2a3a"),
    "Veldin (return)": ("#ff9a6b", "#8a2010", "dunes_fire", "#c43a1a"),
}


def planet(name, cx=64, cy=64, r=44, uid=""):
    light, dark, style, feat = PLANETS[name]
    pid = code_of(name) + uid
    rnd = random.Random(pid)
    clip = f"clip{pid}"
    f = []
    if style in ("dunes", "dunes_fire"):
        for i in range(5):
            y = cy - r + 14 + i * 17
            f.append(f'<path d="M{cx - r} {y} Q{cx - r / 2} {y - 8} {cx} {y} T{cx + r} {y}" fill="none" stroke="{feat}" stroke-width="6" opacity=".7"/>')
        if style == "dunes_fire":
            f.append(f'<circle cx="{cx + 14}" cy="{cy - 10}" r="12" fill="#ffcf3a" opacity=".8"/><circle cx="{cx - 18}" cy="{cy + 16}" r="8" fill="#ffcf3a" opacity=".7"/>')
    elif style == "continents":
        for (dx, dy, s) in [(-18, -14, 18), (14, 10, 22), (-8, 26, 12), (24, -22, 10)]:
            f.append(f'<path d="M{cx + dx - s} {cy + dy} C{cx + dx - s} {cy + dy - s} {cx + dx + s} {cy + dy - s * .7} {cx + dx + s} {cy + dy} S{cx + dx - s * .4} {cy + dy + s} {cx + dx - s} {cy + dy} Z" fill="{feat}"/>')
        f.append(f'<path d="M{cx - r} {cy - 4} Q{cx} {cy - 18} {cx + r} {cy - 6}" fill="none" stroke="#fff" stroke-width="5" opacity=".6"/>')
    elif style == "cracks":
        for _ in range(6):
            x, y = cx + rnd.uniform(-r, r) * .7, cy + rnd.uniform(-r, r) * .7
            f.append(f'<path d="M{x:.0f} {y:.0f} l{rnd.uniform(-14, 14):.0f} {rnd.uniform(-14, 14):.0f} l{rnd.uniform(-12, 12):.0f} {rnd.uniform(-12, 12):.0f}" fill="none" stroke="{feat}" stroke-width="3"/>')
    elif style == "city":
        for _ in range(40):
            x, y = cx + rnd.uniform(-r, r), cy + rnd.uniform(-r, r)
            f.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="3" height="3" fill="{feat}"/>')
        f.append(f'<path d="M{cx - r} {cy + 8} L{cx + r} {cy - 4} M{cx - 10} {cy - r} L{cx + 6} {cy + r}" stroke="#9fb8ff" stroke-width="2" opacity=".7"/>')
    elif style == "forest":
        for _ in range(12):
            x, y = cx + rnd.uniform(-r, r) * .8, cy + rnd.uniform(-r, r) * .8
            f.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(5, 11):.0f}" fill="{feat}" opacity=".8"/>')
    elif style == "bands":
        for i in range(-2, 3):
            f.append(f'<ellipse cx="{cx}" cy="{cy + i * 16}" rx="{r + 6}" ry="4" fill="{feat}" opacity=".55"/>')
    elif style == "station":
        f.append(f'<path d="M{cx - r} {cy} H{cx + r} M{cx} {cy - r} V{cy + r}" stroke="{INK}" stroke-width="2" opacity=".5"/>')
        f.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .6:.0f}" fill="none" stroke="{INK}" stroke-width="2" opacity=".4"/>')
        f.append(f'<circle cx="{cx - 14}" cy="{cy - 14}" r="9" fill="{feat}" stroke="{INK}" stroke-width="2"/>')
        for _ in range(10):
            x, y = cx + rnd.uniform(-r, r) * .8, cy + rnd.uniform(-r, r) * .8
            f.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="5" height="3" fill="{feat}" opacity=".8"/>')
    elif style == "swamp":
        for _ in range(10):
            x, y = cx + rnd.uniform(-r, r) * .8, cy + rnd.uniform(-r, r) * .8
            f.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rnd.uniform(6, 14):.0f}" ry="{rnd.uniform(3, 7):.0f}" fill="{feat}" opacity=".75"/>')
    elif style == "craters":
        for _ in range(8):
            x, y = cx + rnd.uniform(-r, r) * .75, cy + rnd.uniform(-r, r) * .75
            rr = rnd.uniform(4, 10)
            f.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="{feat}" opacity=".6"/>'
                     f'<circle cx="{x - rr * .25:.0f}" cy="{y - rr * .25:.0f}" r="{rr * .7:.0f}" fill="#fff" opacity=".12"/>')
    elif style == "lava":
        for _ in range(7):
            x, y = cx + rnd.uniform(-r, r) * .7, cy + rnd.uniform(-r, r) * .7
            f.append(f'<path d="M{x:.0f} {y:.0f} l{rnd.uniform(-16, 16):.0f} {rnd.uniform(-10, 10):.0f} l{rnd.uniform(-12, 12):.0f} {rnd.uniform(-12, 12):.0f}" fill="none" stroke="{feat}" stroke-width="4" stroke-linecap="round"/>')
        f.append(f'<circle cx="{cx + 10}" cy="{cy - 12}" r="7" fill="{feat}"/>')
    elif style == "islands":
        for _ in range(6):
            x, y = cx + rnd.uniform(-r, r) * .7, cy + rnd.uniform(-r, r) * .7
            f.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rnd.uniform(5, 10):.0f}" ry="{rnd.uniform(3, 6):.0f}" fill="{feat}"/>'
                     f'<circle cx="{x:.0f}" cy="{y - 2:.0f}" r="2.5" fill="#3a9a3a"/>')
    elif style == "ice":
        f.append(f'<ellipse cx="{cx}" cy="{cy - r}" rx="{r * .8:.0f}" ry="16" fill="{feat}"/>')
        f.append(f'<ellipse cx="{cx}" cy="{cy + r}" rx="{r * .7:.0f}" ry="13" fill="{feat}"/>')
        f.append(f'<path d="M{cx - r} {cy} Q{cx} {cy - 10} {cx + r} {cy + 4}" fill="none" stroke="{feat}" stroke-width="4" opacity=".6"/>')
    elif style == "industrial":
        for i in range(-2, 3):
            f.append(f'<rect x="{cx - r}" y="{cy + i * 16 - 3}" width="{2 * r}" height="6" fill="{INK}" opacity=".35"/>')
        for _ in range(8):
            x, y = cx + rnd.uniform(-r, r) * .8, cy + rnd.uniform(-r, r) * .8
            f.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="4" height="4" fill="{feat}"/>')
    elif style == "fleet":
        pass
    body = f"""<clipPath id="{clip}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
<radialGradient id="pg{pid}" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></radialGradient>
<radialGradient id="sh{pid}" cx=".3" cy=".25" r=".95"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
<circle cx="{cx}" cy="{cy}" r="{r + 5}" fill="{light}" opacity=".25"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#pg{pid})"/>
<g clip-path="url(#{clip})">{''.join(f)}<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#sh{pid})"/></g>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" {S}/>
<path d="M{cx - r * .62:.0f} {cy - r * .3:.0f} A{r * .7:.0f} {r * .7:.0f} 0 0 1 {cx - r * .1:.0f} {cy - r * .7:.0f}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".55"/>"""
    if style == "ring":
        back = f'<path d="M{cx - r - 16} {cy + 4} A{r + 16} 12 0 0 1 {cx + r + 16} {cy - 4}" fill="none" stroke="{feat}" stroke-width="7" opacity=".9" transform="rotate(-14 {cx} {cy})"/>'
        front = (f'<path d="M{cx - r - 16} {cy + 4} A{r + 16} 12 0 0 0 {cx + r + 16} {cy - 4}" fill="none" stroke="{INK}" stroke-width="11" transform="rotate(-14 {cx} {cy})"/>'
                 f'<path d="M{cx - r - 16} {cy + 4} A{r + 16} 12 0 0 0 {cx + r + 16} {cy - 4}" fill="none" stroke="{feat}" stroke-width="6" transform="rotate(-14 {cx} {cy})"/>')
        body = back + body + front
    if style == "fleet":
        k = r / 44
        body += f"""<g transform="translate({cx},{cy + 6 * k}) scale({k})">
<path d="M-50 8 L30 -14 L56 0 L30 12 L-50 20 Z" fill="#3a3d4e" {S}/>
<path d="M-20 -2 L6 -22 L22 -10 L6 4 Z" fill="#555a70" {S}/>
<path d="M-50 10 L-58 6 L-58 22 L-50 18 Z" fill="url(#flame)"/>
<path d="M-30 12 L40 2" stroke="#ff5a3a" stroke-width="3"/>
<circle cx="8" cy="-10" r="3" fill="#ffcf3a"/></g>"""
    return body


def reticle(cx=102, cy=102):
    return f"""<circle cx="{cx}" cy="{cy}" r="17" fill="#15122b" opacity=".85"/>
<circle cx="{cx}" cy="{cy}" r="12" fill="none" stroke="#ffe066" stroke-width="3.5"/>
<path d="M{cx} {cy - 17} V{cy - 7} M{cx} {cy + 7} V{cy + 17} M{cx - 17} {cy} H{cx - 7} M{cx + 7} {cy} H{cx + 17}" stroke="#ffe066" stroke-width="3.5" stroke-linecap="round"/>
<circle cx="{cx}" cy="{cy}" r="3" fill="#ff5a3a"/>"""


# ---------------------------------------------------------------- map
def galaxy(planets, draw_planets=True):
    pos = planet_positions(len(planets))
    rnd = random.Random(7)
    stars = "".join(
        f'<circle cx="{rnd.uniform(0, MAP_W):.0f}" cy="{rnd.uniform(0, MAP_H):.0f}" r="{rnd.choice([.8, 1, 1.2, 1.6, 2.2]):.1f}" fill="#fff" opacity="{rnd.uniform(.3, .95):.2f}"/>'
        for _ in range(700))
    nebulae = "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#neb{i})"/>'
        for i, (x, y, rx, ry) in enumerate([(300, 250, 520, 300), (1250, 700, 600, 340), (900, 150, 420, 220)]))
    neb_defs = "".join(
        f'<radialGradient id="neb{i}"><stop offset="0" stop-color="{c}" stop-opacity=".45"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
        for i, c in enumerate(["#6a3ac8", "#1a7fc8", "#c83a8a"]))
    route = " ".join(f"{'M' if i == 0 else 'L'}{x} {y}" for i, (x, y) in enumerate(pos))
    labels, bodies = [], []
    for name, (x, y) in zip(planets, pos):
        if draw_planets:
            bodies.append(planet(name, x, y, 62, uid="m"))
        labels.append(f'<text x="{x}" y="{y + 100}" font-family="DejaVu Sans, sans-serif" font-weight="bold" font-size="28" fill="#fff" text-anchor="middle" stroke="{INK}" stroke-width="6" paint-order="stroke">{name.replace("&", "&amp;").replace("\'", "&#39;")}</text>')
    body = f"""<defs>{neb_defs}</defs>
<rect width="{MAP_W}" height="{MAP_H}" fill="#070818"/>{nebulae}{stars}
<path d="{route}" fill="none" stroke="#7fe9ff" stroke-width="10" opacity=".18" stroke-linejoin="round"/>
<path d="{route}" fill="none" stroke="#7fe9ff" stroke-width="3" stroke-dasharray="14 10" opacity=".7" stroke-linejoin="round"/>
{''.join(bodies)}{''.join(labels)}"""
    return svg(body, MAP_W, MAP_H)


def main():
    planets = list(PLANETS)  # game order, as in the apworld's PLANETS
    out = os.path.join(ROOT, "art")
    for sub in ("items", "planets", "maps"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    n = 0
    from import_sheet import TILES  # items whose icon comes from art/sheet/icons.png
    from import_sheet import IMAGES
    from_sheet = set(TILES.values()) | set(IMAGES.values())
    for name, body in ICONS.items():
        code = name if name == "victory" else code_of(name)
        if code in from_sheet:
            continue  # the drawn version of these is kept in art/drawn/ for reference
        open(os.path.join(out, "items", f"{code}.svg"), "w").write(svg(body))
        n += 1
    # With art/sheet/planets.png, tools/import_planets.py supplies the planet images (coordinates
    # icons, planet icons, and the planets pasted onto the map); the drawn ones are moved aside.
    sheet_planets = os.path.exists(os.path.join(out, "sheet", "planets.png"))
    for p in planets:
        if sheet_planets:
            break
        if p != "Veldin":  # Veldin has no coordinates item: the game starts there
            open(os.path.join(out, "items", f"{code_of(p + ' Coordinates')}.svg"), "w").write(svg(planet(p) + reticle()))
        open(os.path.join(out, "planets", f"{code_of(p)}.svg"), "w").write(svg(planet(p, r=48)))
        n += 2
    open(os.path.join(out, "maps", "galaxy.svg"), "w").write(galaxy(planets, draw_planets=not sheet_planets))
    print(f"wrote {n + 1} SVGs to art/")


if __name__ == "__main__":
    main()
