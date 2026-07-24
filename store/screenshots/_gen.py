#!/usr/bin/env python3
"""Generate App Store screenshot HTML at exact device sizes.

Self-contained: images are inlined as data URIs; the font is referenced from
_atkinson.ttf in the same dir. Render each .html at its (W,H) with headless
Chrome at scale 1.
"""
from __future__ import annotations

import base64
import pathlib

HERE = pathlib.Path(__file__).parent


def datauri(name: str) -> str:
    b = (HERE / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(b).decode()


BOARD = datauri("../../design/screenshots/reed-ios-board-ink-clean.png")
WORDMARK = datauri("../../design/brand/reed-wordmark-light.png")
FONT = base64.b64encode(
    (HERE / "../../design/AtkinsonHyperlegibleNext-VF.ttf").read_bytes()
).decode()

# (platform, W, H)
DEVICES = [("iphone-6.7", 1284, 2778), ("ipad-13", 2048, 2732)]

PAPER_A, PAPER_B = "#F3EDE2", "#E7DECF"
INK, DIM, AMBER = "#1A140D", "#6F6A64", "#B26A3C"
SHOW_GROUND, SHOW_INK = "#FFFCF7", "#1A140D"


def head(w: int, h: int) -> str:
    # Size the phone-screen card so it fits BOTH width and the height left after
    # the caption — on the squarer iPad canvas this makes a centered phone
    # mockup with side margins instead of a cropped, overflowing board.
    cap_area = round(h * 0.062) + round(w * 0.058 * 2 * 1.12) + round(h * 0.05)
    avail_h = h - cap_area - round(h * 0.04)
    cw = round(w * 0.80)
    ch = round(cw * 2622 / 1206)
    if ch > avail_h:
        ch = avail_h
        cw = round(ch * 1206 / 2622)
    ph = round(cw * 0.19)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:'Atk';src:url(data:font/ttf;base64,{FONT});font-weight:200 800;}}
*{{margin:0;padding:0;box-sizing:border-box;-webkit-font-smoothing:antialiased;}}
body{{width:{w}px;height:{h}px;overflow:hidden;font-family:'Atk',sans-serif;
  background:linear-gradient(160deg,{PAPER_A},{PAPER_B});
  display:flex;flex-direction:column;align-items:center;}}
.cap{{color:{INK};font-weight:720;text-align:center;line-height:1.12;
  letter-spacing:-0.5px;font-size:{round(w*0.058)}px;
  margin-top:{round(h*0.062)}px;padding:0 {round(w*0.09)}px;}}
.card{{width:{cw}px;height:{ch}px;margin-top:{round(h*0.05)}px;
  border-radius:{round(w*0.06)}px;overflow:hidden;
  box-shadow:0 {round(w*0.03)}px {round(w*0.075)}px rgba(26,20,13,0.22);}}
.card img{{display:block;width:100%;height:100%;object-fit:cover;}}
.show{{width:{cw}px;height:{ch}px;margin-top:{round(h*0.05)}px;
  border-radius:{round(w*0.06)}px;background:{SHOW_GROUND};
  box-shadow:0 {round(w*0.03)}px {round(w*0.075)}px rgba(26,20,13,0.22);
  display:flex;flex-direction:column;padding:{round(w*0.05)}px;}}
.show .pw{{flex:1;display:flex;align-items:center;justify-content:center;}}
.show .phrase{{color:{SHOW_INK};font-weight:760;line-height:1.02;
  letter-spacing:-1.5px;font-size:{ph}px;text-align:center;}}
.show .stand{{color:{DIM};font-size:{round(w*0.030)}px;
  text-align:center;padding-bottom:{round(w*0.02)}px;}}
</style></head><body>"""


def device_img(w: int, h: int, cap: str) -> str:
    return head(w, h) + f'<div class="cap">{cap}</div><div class="card"><img src="{BOARD}"></div></body></html>'


def device_show(w: int, h: int, cap: str) -> str:
    return (
        head(w, h)
        + f'<div class="cap">{cap}</div>'
        + '<div class="show"><div class="pw"><div class="phrase">I need<br>a minute</div></div>'
        + '<div class="stand">shown full-screen · tap to go back</div></div></body></html>'
    )


def brand(w: int, h: int, cap: str) -> str:
    wm = round(w * 0.60)
    fs = round(w * 0.046)
    dot = round(w * 0.018)
    benefits = [
        "Made for adults — no cartoons, no gates",
        "Your words, your voice — edit any tile",
        "Private — no account, no ads, no analytics",
        "Works offline",
    ]
    rows = "".join(
        f'<div style="display:flex;align-items:center;gap:{round(w*0.03)}px;'
        f'margin:{round(w*0.022)}px 0;">'
        f'<div style="width:{dot}px;height:{dot}px;border-radius:50%;background:{AMBER};'
        f'flex:none;"></div>'
        f'<div style="color:{INK};font-size:{fs}px;font-weight:520;">{b}</div></div>'
        for b in benefits
    )
    return (
        head(w, h).replace("align-items:center;", "align-items:center;justify-content:center;")
        + f'<img src="{WORDMARK}" style="width:{wm}px;">'
        + f'<div class="cap" style="margin-top:{round(h*0.02)}px;">{cap}</div>'
        + f'<div style="margin-top:{round(h*0.045)}px;">{rows}</div></body></html>'
    )


SCREENS = [
    ("1", device_img, "Tap a tile.<br>Your phone speaks it aloud."),
    ("2", device_show, "Sound won’t work?<br>Hold your words up, large."),
    ("3", brand, "AAC that treats you<br>as an adult."),
]

for plat, w, h in DEVICES:
    for sid, fn, cap in SCREENS:
        html = fn(w, h, cap)
        out = HERE / f"{plat}-{sid}.html"
        out.write_text(html)
        print(f"wrote {out.name}  ({w}x{h})")
