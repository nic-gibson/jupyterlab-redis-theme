#!/usr/bin/env python3
"""Generate style/index.css for the Redis JupyterLab themes.

The CSS is an *override layer*: at runtime the extension first loads
JupyterLab's built-in Light/Dark theme (which defines every --jp-* variable)
and then this file on top. Only Redis-specific values are set here.

Run:  python scripts/generate_css.py        (writes style/index.css, checks contrast)

Token sources
  OFFICIAL  brand.redis.io via redis-brand-ui skill: colors.md
  EXT       dark-mode tokens from redis-brand-ui dark-mode.md ("product extension")
  DERIVED   mixes of official tokens computed below (neutral tints only; no red scale)
  SYNTAX    provisional code-highlight hues -- the brand guide defines none.
            Swap them in one place below once design signs off.
"""
from __future__ import annotations

import pathlib
import sys

# --------------------------------------------------------------------------- helpers

def _rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def mix(fg: str, bg: str, pct: float) -> str:
    """Return fg at pct (0-1) opacity over bg, as hex."""
    f, b = _rgb(fg), _rgb(bg)
    return "#%02X%02X%02X" % tuple(round(pct * f[i] + (1 - pct) * b[i]) for i in range(3))


def _lum(h: str) -> float:
    def c(v: int) -> float:
        s = v / 255
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = _rgb(h)
    return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b)


def ratio(a: str, b: str) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# --------------------------------------------------------------------------- tokens

HYPER = "#FF4438"        # OFFICIAL
DEEP_HYPER = "#EB352A"   # OFFICIAL
INK0 = "#091A23"         # OFFICIAL text primary
INK1 = "#163341"         # OFFICIAL text secondary
INK2 = "#2D4754"         # OFFICIAL text link / border secondary
MUTED = "#8A99A0"        # OFFICIAL muted (decorative/disabled only)
WHITE = "#FFFFFF"        # OFFICIAL
GREY = "#B9C2C6"         # OFFICIAL tertiary background

# EXT dark tokens
D_TEXT0, D_TEXT1, D_LINK, D_MUTED = "#F0F4F5", "#C8D1D5", "#8AB4C7", "#5A6A72"
D_BG0, D_BG1, D_BG2 = "#0A1A23", "#122A35", "#1C3A47"
D_BORDER0, D_BORDER1 = "#2D4754", "#3D5764"

LIGHT = dict(
    name="Redis Light",
    bg0=WHITE, bg1=WHITE, bg2=mix(GREY, WHITE, 0.25), bg3=GREY, bg4=INK2,
    editor_bg=mix(GREY, WHITE, 0.12), editor_active_bg=WHITE,
    text0=INK0, text1=INK1, text2=INK2, text3=MUTED,
    inv_text=WHITE,
    inv0=INK0, inv1=INK1, inv2=INK2, inv3=GREY, inv4=WHITE,
    border0=GREY, border1=GREY, border2=mix(GREY, WHITE, 0.5), border3=mix(GREY, WHITE, 0.3),
    link=INK2, link_visited=INK1,
    selected_bg=INK1, selected_fg=WHITE,              # file-browser selection
    sel_text_bg=mix(GREY, WHITE, 0.45), sel_text_focus_bg=mix(GREY, WHITE, 0.7),
    accept_bg=INK0, accept_fg=WHITE,
    in_prompt=INK2, out_prompt=INK1,
    syntax=dict(
        keyword="#6B3FA0", atom="#0B6E8A", number="#0B6E8A", **{"def": "#0F4C81"},
        variable=INK0, variable2=INK2, variable3="#0B6E8A", punctuation=INK1,
        property=INK2, operator=INK1, comment="#5C707A", string="#1B7A4B",
        string2="#1B7A4B", meta="#6B3FA0", qualifier="#0F4C81", builtin="#0F4C81",
        bracket=INK2, tag="#6B3FA0", attribute="#0B6E8A", header=INK0,
        quote="#1B7A4B", link="#0F4C81", error=DEEP_HYPER,
    ),
)

DARK = dict(
    name="Redis Dark",
    bg0=D_BG0, bg1=D_BG1, bg2=D_BG2, bg3=D_BORDER0, bg4=D_BORDER1,
    editor_bg=D_BG1, editor_active_bg=mix(D_BG0, D_BG1, 0.6),
    text0=D_TEXT0, text1=D_TEXT1, text2=MUTED, text3=D_MUTED,
    inv_text=INK0,
    inv0=D_TEXT0, inv1=D_TEXT0, inv2=D_TEXT1, inv3=MUTED, inv4=D_MUTED,
    border0=D_BORDER1, border1=D_BORDER0, border2=D_BG2, border3=D_BG1,
    link=D_LINK, link_visited=D_LINK,
    selected_bg=INK2, selected_fg=D_TEXT0,
    sel_text_bg=mix(D_BORDER1, D_BG1, 0.55), sel_text_focus_bg=mix(D_BORDER1, D_BG1, 0.9),
    accept_bg=D_TEXT0, accept_fg=INK0,
    in_prompt=D_LINK, out_prompt=D_TEXT1,
    syntax=dict(
        keyword="#D0B3FF", atom="#7FD4E8", number="#7FD4E8", **{"def": D_LINK},
        variable=D_TEXT0, variable2=D_TEXT1, variable3="#7FD4E8", punctuation=D_TEXT1,
        property=D_TEXT1, operator=D_TEXT1, comment=MUTED, string="#8FD9A8",
        string2="#8FD9A8", meta="#D0B3FF", qualifier=D_LINK, builtin=D_LINK,
        bracket=D_TEXT1, tag="#D0B3FF", attribute="#7FD4E8", header=D_TEXT0,
        quote="#8FD9A8", link=D_LINK, error=HYPER,
    ),
)

UI_FONT = "'Space Grotesk', system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
CODE_FONT = "'Space Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace"

# --------------------------------------------------------------------------- contrast checks

def checks(t: dict) -> list[tuple[str, str, str, float]]:
    """(label, fg, bg, minimum ratio)."""
    s = t["syntax"]
    out = [
        ("text0 on bg0", t["text0"], t["bg0"], 4.5),
        ("text1 on bg0", t["text1"], t["bg0"], 4.5),
        ("text2 on bg0", t["text2"], t["bg0"], 4.5),
        ("text1 on bg2", t["text1"], t["bg2"], 4.5),
        ("link on bg0", t["link"], t["bg0"], 4.5),
        ("text0 on editor bg", t["text0"], t["editor_bg"], 4.5),
        ("text0 on selection", t["text0"], t["sel_text_bg"], 4.5),
        ("text0 on focused selection", t["text0"], t["sel_text_focus_bg"], 4.5),
        ("file-browser selected", t["selected_fg"], t["selected_bg"], 4.5),
        ("accept button", t["accept_fg"], t["accept_bg"], 4.5),
        ("in-prompt on editor bg", t["in_prompt"], t["bg0"], 4.5),
        ("out-prompt on editor bg", t["out_prompt"], t["bg0"], 4.5),
        ("Hyper accent vs bg0 (non-text)", HYPER, t["bg0"], 3.0),
        ("Hyper accent vs bg1 (non-text)", HYPER, t["bg1"], 3.0),
    ]
    for k, v in s.items():
        if k == "error":
            out.append((f"syntax {k} (non-text underline)", v, t["editor_bg"], 3.0))
        else:
            out.append((f"syntax {k}", v, t["editor_bg"], 4.5))
    return out


def run_checks() -> bool:
    ok = True
    for t in (LIGHT, DARK):
        print(f"\n{t['name']}")
        for label, fg, bg, need in checks(t):
            r = ratio(fg, bg)
            flag = "PASS" if r >= need else "FAIL"
            ok &= r >= need
            print(f"  {flag}  {r:5.2f}:1 (need {need})  {label}  {fg} on {bg}")
    return ok


# --------------------------------------------------------------------------- CSS

def block(t: dict) -> str:
    s = t["syntax"]
    sel = f"body[data-jp-theme-name='{t['name']}']"
    v = []

    def var(name: str, value: str) -> None:
        v.append(f"  --{name}: {value};")

    # fonts + shape
    var("jp-ui-font-family", UI_FONT)
    var("jp-content-font-family", UI_FONT)
    var("jp-code-font-family-default", CODE_FONT)
    var("jp-code-font-family", "var(--jp-code-font-family-default)")
    var("jp-border-radius", "5px")
    # borders
    for i in range(4):
        var(f"jp-border-color{i}", t[f"border{i}"])
    # text
    for i in range(4):
        var(f"jp-ui-font-color{i}", t[f"text{i}"])
        var(f"jp-content-font-color{i}", t[f"text{i}"])
    for i in range(4):
        var(f"jp-ui-inverse-font-color{i}", t["inv_text"])
    var("jp-content-link-color", t["link"])
    var("jp-content-link-visited-color", t["link_visited"])
    # layout
    for i in range(5):
        var(f"jp-layout-color{i}", t[f"bg{i}"])
        var(f"jp-inverse-layout-color{i}", t[f"inv{i}"])
    # brand = Hyper (accent only; text on it is handled by the rules below)
    var("jp-brand-color0", DEEP_HYPER)
    var("jp-brand-color1", HYPER)
    var("jp-brand-color2", HYPER)
    var("jp-brand-color3", t["border0"])
    var("jp-brand-color4", t["bg2"])
    # error uses brand red
    var("jp-error-color0", DEEP_HYPER)
    var("jp-error-color1", DEEP_HYPER)
    var("jp-error-color2", HYPER)
    var("jp-error-color3", HYPER)
    var("jp-rendermime-error-background", t["bg2"])
    # inputs / focus
    var("jp-input-active-border-color", HYPER)
    var("jp-input-active-box-shadow-color", HYPER)
    var("jp-input-border-color", t["border0"])
    # cells + editor
    var("jp-cell-editor-background", t["editor_bg"])
    var("jp-cell-editor-active-background", t["editor_active_bg"])
    var("jp-cell-editor-border-color", t["border0"])
    var("jp-cell-editor-active-border-color", HYPER)
    var("jp-cell-inprompt-font-color", t["in_prompt"])
    var("jp-cell-outprompt-font-color", t["out_prompt"])
    var("jp-editor-selected-background", t["sel_text_bg"])
    var("jp-editor-selected-focused-background", t["sel_text_focus_bg"])
    var("jp-editor-cursor-color", HYPER)
    # syntax
    names = {
        "keyword": "keyword", "atom": "atom", "number": "number", "def": "def",
        "variable": "variable", "variable2": "variable-2", "variable3": "variable-3",
        "punctuation": "punctuation", "property": "property", "operator": "operator",
        "comment": "comment", "string": "string", "string2": "string-2", "meta": "meta",
        "qualifier": "qualifier", "builtin": "builtin", "bracket": "bracket", "tag": "tag",
        "attribute": "attribute", "header": "header", "quote": "quote", "link": "link",
        "error": "error",
    }
    for k, css in names.items():
        var(f"jp-mirror-editor-{css}-color", s[k])

    # Redis helper tokens used by the rules below
    var("redis-hyper", HYPER)
    var("redis-selected-bg", t["selected_bg"])
    var("redis-selected-fg", t["selected_fg"])
    var("redis-accept-bg", t["accept_bg"])
    var("redis-accept-fg", t["accept_fg"])
    var("redis-secondary-border", t["border0"] if t is DARK else INK1)

    rules = f"""
/* White text on Hyper/Deep Hyper fails WCAG AA, so selected rows and primary
   buttons use dark/neutral fills with a Hyper edge instead of a red fill. */
{sel} .jp-DirListing-item.jp-mod-selected,
{sel} .jp-DirListing-item.jp-mod-selected:hover,
{sel} .jp-DirListing-item.jp-mod-selected.jp-mod-running {{
  background: var(--redis-selected-bg);
  color: var(--redis-selected-fg);
  box-shadow: inset 3px 0 0 var(--redis-hyper);
}}

{sel} .jp-Dialog-button.jp-mod-accept,
{sel} .jp-Button.jp-mod-styled.jp-mod-accept,
{sel} .jp-mod-styled.jp-mod-accept {{
  background: var(--redis-accept-bg);
  color: var(--redis-accept-fg);
  border: 0;
  border-left: 4px solid var(--redis-hyper);
  border-radius: var(--jp-border-radius);
}}
{sel} .jp-Dialog-button.jp-mod-reject,
{sel} .jp-mod-styled.jp-mod-reject {{
  background: transparent;
  color: var(--jp-ui-font-color0);
  border: 1px solid var(--redis-secondary-border);
  border-radius: var(--jp-border-radius);
}}
{sel} .jp-Dialog-button {{
  min-height: 44px; /* brand guide touch target; dialogs only, toolbars stay compact */
  transition: color 0.15s, background-color 0.15s, border-color 0.15s, box-shadow 0.15s;
}}
{sel} .jp-Dialog-button:focus-visible {{
  outline: 2px solid var(--redis-hyper);
  outline-offset: 2px;
}}

/* Red means "Redis", not "error" -- mark stderr with a Hyper edge. */
{sel} .jp-RenderedText[data-mime-type='application/vnd.jupyter.stderr'] {{
  border-left: 3px solid var(--redis-hyper);
}}

/*
 * Logo: the brand guide forbids recreating the logo. To show the official
 * mark, download Redis_Mark_*_RGB.svg from https://brand.redis.io/document/18,
 * save it as style/redis-mark.svg and uncomment:
 *
 * {sel} #jp-MainLogo svg {{ display: none; }}
 * {sel} #jp-MainLogo {{ background: url('./redis-mark.svg') center / contain no-repeat; }}
 */
"""
    return f"{sel} {{\n" + "\n".join(v) + "\n}\n" + rules


FONT_FACES = """\
@font-face {
  font-family: 'Space Grotesk';
  font-style: normal;
  font-weight: 300 700;
  font-display: swap;
  src: url('./fonts/SpaceGrotesk-VariableFont_wght.woff2') format('woff2');
}
@font-face {
  font-family: 'Space Mono';
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url('./fonts/SpaceMono-Regular.woff2') format('woff2');
}
@font-face {
  font-family: 'Space Mono';
  font-style: italic;
  font-weight: 400;
  font-display: swap;
  src: url('./fonts/SpaceMono-Italic.woff2') format('woff2');
}
@font-face {
  font-family: 'Space Mono';
  font-style: normal;
  font-weight: 700;
  font-display: swap;
  src: url('./fonts/SpaceMono-Bold.woff2') format('woff2');
}
@font-face {
  font-family: 'Space Mono';
  font-style: italic;
  font-weight: 700;
  font-display: swap;
  src: url('./fonts/SpaceMono-BoldItalic.woff2') format('woff2');
}
"""

HEADER = """/* AUTO-GENERATED by scripts/generate_css.py -- edit the script, not this file.
 *
 * Override layer for the Redis Light / Redis Dark JupyterLab themes. The
 * extension loads JupyterLab's built-in Light/Dark theme first (all --jp-*
 * variables), then this file.
 *
 * Fonts: Space Grotesk (UI) and Space Mono (code) are bundled from
 * style/fonts under the SIL Open Font License 1.1, so the theme works offline.
 */
""" + FONT_FACES + "\n"


def main() -> int:
    ok = run_checks()
    out = pathlib.Path(__file__).resolve().parent.parent / "style" / "index.css"
    out.parent.mkdir(exist_ok=True)
    out.write_text(HEADER + block(LIGHT) + "\n" + block(DARK))
    print(f"\nwrote {out}")
    if not ok:
        print("contrast checks FAILED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
