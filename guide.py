"""The build guide: an A4 HTML page set with the line-art figures, printed to PDF with Chromium.

Run after holder.py:  .venv/bin/python guide.py [--no-render]
  doc/iso/*.png              the figures (iso_render.py; --no-render uses the ones there)
  guide/index.html           the guide
  sette_holder_guide.pdf     the guide, printed by Chromium (headless)
"""
import html
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import holder as H   # noqa: E402

VERSION = "1.0"
DATE = "2026-10-18"
GDIR = os.path.join(HERE, "guide")
CHECKS = json.load(open(os.path.join(HERE, "checks.json")))
E = html.escape

STEPS = [
    dict(title="Check the fit", img="step1", lines=[
        "Pull the two rubber paddles off the arm rods.",
        "Turn the arms to the wide position, the position for the grounds bin.",
        "Slide the fit test onto the rods from the front until it stops at the bends.",
        f"Look at the post. Its top must be below the center of the outlet, {H.GAP:g} mm under the plastic lip ring."],
        check="The fit test slides on with a light push and does not rattle. This print is optional: it uses "
              f"{CHECKS['fit_test_volume_cm3'] * H.PLA_DENSITY * H.FILL:.0f} g and shows the fit before you print the holder.",
        note="If the post is not below the outlet center, change TIP_Y in holder.py and print again."),
    dict(title="Slide the holder on", img="step2", lines=[
        "Remove the grounds bin. If the portafilter hook is in front, turn it to the side.",
        "Hold the holder level, with the open side of the collar to the front.",
        "Put the round bore on the left rod and the wide bore on the right rod.",
        "Slide the holder back until it stops at the bends."],
        check="The holder sits on the rods by its weight. The round bore keeps it in the center."),
    dict(title="Put the cup in", img="step3", lines=[
        "Put the flange of the cup on the front ends of the collar.",
        f"Push the cup straight back. At the center, the flange drops {H.POCKET:g} mm into the pocket."],
        check=f"The cup does not move to the front until you lift it. The rim of the cup is {H.GAP:g} mm below the "
              "outlet lip, on the outlet axis."),
    dict(title="Grind and remove the cup", img="step4", lines=[
        "On the 270Wi, tare the scale with the holder and the empty cup on the arms. Then grind.",
        f"Lift the front of the cup by {H.POCKET:g} mm and pull it out to the front.",
        "Keep the holder on the rods. To remove it, slide it off to the front."]),
]

CSS = r"""
@page { size: A4; margin: 0; }
:root { --grid: linear-gradient(#ecece6 1px, transparent 1px), linear-gradient(90deg, #ecece6 1px, transparent 1px); }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: "Noto Sans", sans-serif; color: #16181a; font-size: 9.6pt; line-height: 1.45; background: #e9e9ec; }
.page { width: 210mm; height: 297mm; padding: 16mm 17mm 18mm; position: relative; background: #fff; overflow: hidden;
        page-break-after: always; margin: 0 auto 8mm; }
@media print { body { background: #fff; } .page { margin: 0; } }
.folio { position: absolute; bottom: 9mm; left: 17mm; right: 17mm; display: flex; justify-content: space-between;
         font: 7pt/1.4 "JetBrainsMono Nerd Font", "Noto Sans Mono", monospace; color: #80868d; border-top: .4pt solid #e2e2dc; padding-top: 2.5mm; }
h1 { font-size: 30pt; font-weight: 800; letter-spacing: -.02em; line-height: 1.05; margin: 0 0 3mm; }
h2 { font-size: 17pt; font-weight: 700; letter-spacing: -.01em; margin: 0 0 4mm; }
h3 { font-size: 10.5pt; font-weight: 700; margin: 5mm 0 1.5mm; }
.kicker { font: 600 7.5pt/1.3 "JetBrainsMono Nerd Font", "Noto Sans Mono", monospace; letter-spacing: .08em; text-transform: uppercase; color: #0a7f63; margin-bottom: 2mm; }
.lead { font-size: 11pt; line-height: 1.5; color: #4a4f55; font-weight: 300; }
.muted { color: #80868d; }
.cover { padding: 0; }
.cover .art { position: absolute; inset: 0 0 92mm 0; padding: 12mm 20mm 4mm; background-color: #fbfbf9; background-image: var(--grid); background-size: 24px 24px; }
.cover .art img { width: 100%; height: 100%; object-fit: contain; }
.cover .title { position: absolute; left: 17mm; right: 17mm; bottom: 26mm; }
.cover .title h1 { font-size: 40pt; }
.cover .meta { display: flex; gap: 10mm; margin-top: 6mm; font-size: 8.5pt; color: #80868d; }
.cover .meta b { display: block; color: #16181a; font-size: 9.5pt; }
.bar { position: absolute; left: 0; right: 0; bottom: 0; height: 3mm; background: #0a7f63; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }
table { width: 100%; border-collapse: collapse; font-size: 8.6pt; }
th { text-align: left; font: 600 7pt/1.3 "JetBrainsMono Nerd Font", "Noto Sans Mono", monospace; letter-spacing: .06em; text-transform: uppercase; color: #80868d;
     border-bottom: .8pt solid #16181a; padding: 1.6mm 2mm 1.6mm 0; }
td { border-bottom: .4pt solid #e2e2dc; padding: 1.8mm 2mm 1.8mm 0; vertical-align: top; }
td.n { white-space: nowrap; font-variant-numeric: tabular-nums; }
code { font: 8pt "JetBrainsMono Nerd Font", "Noto Sans Mono", monospace; }
.step { display: grid; grid-template-columns: 1fr; gap: 3mm; margin-bottom: 6mm; break-inside: avoid; }
.step .shot { background-color: #fbfbf9; background-image: var(--grid); background-size: 24px 24px; border: .5pt solid #e2e2dc;
              border-radius: 3mm; overflow: hidden; height: 64mm; padding: 4mm 6mm; display: flex; align-items: center; justify-content: center; }
.step .shot img { width: 100%; height: 100%; object-fit: contain; }
.step .head { display: flex; align-items: baseline; gap: 3mm; }
.num { font: 600 20pt/1 "JetBrainsMono Nerd Font", "Noto Sans Mono", monospace; color: #0a7f63; min-width: 12mm; }
.step h3 { margin: 0; font-size: 13pt; }
.step ol { margin: 1mm 0 0 15mm; padding: 0; }
.step li { margin: 0 0 1mm; }
.check { margin: 1.5mm 0 0 15mm; font-size: 8.4pt; padding: 1.6mm 3mm; border-left: 2pt solid #0a7f63; background: #e3f3ee; }
.note { margin: 1.5mm 0 0 15mm; font-size: 8.4pt; padding: 1.6mm 3mm; border-left: 2pt solid #80868d; background: #f2f2ee; }
.full { background-color: #fbfbf9; background-image: var(--grid); background-size: 24px 24px; border: .5pt solid #e2e2dc; border-radius: 3mm; padding: 4mm; }
.full img { width: 100%; object-fit: contain; }
.callout { font-size: 8.4pt; padding: 2.5mm 3.5mm; background: #f2f2ee; border-radius: 2.5mm; }
ul { padding-left: 5mm; margin: 1mm 0; }
li { margin-bottom: 1mm; }
"""


def img(name):
    return f"../doc/iso/{name}-light.png"


def page(body, n, cls=""):
    return (f'<section class="page {cls}">{body}<div class="folio"><span>Sette 270 cup holder v{VERSION} · Build guide</span>'
            f'<span>{n}</span></div></section>')


def cover():
    return (f'<section class="page cover"><div class="art"><img src="{img("hero")}"></div><div class="title">'
            f'<div class="kicker">Build guide</div><h1>Sette 270<br>cup holder</h1>'
            f'<div class="lead">A printed holder that slides onto the arm rods of the Baratza Sette 270. It holds a Normcore '
            f'58 mm dosing cup directly under the outlet, {H.GAP:g} mm below the lip, so all the grounds go into the cup.</div>'
            f'<div class="meta"><div><b>Holder v{VERSION}</b>{DATE}</div><div><b>{CHECKS["holder_mass_g_est"]:.0f} g of PLA</b>estimate</div>'
            f'<div><b>No supports</b>prints on the sleeves</div><div><b>No tools</b>paddles off, slide on</div></div>'
            f'</div><div class="bar"></div></section>')


def overview(n):
    body = (f'<div class="kicker">Overview</div><h2>How it works</h2>'
            f'<div class="grid2"><div><p class="lead">The holder hangs on the two arm rods in the wide position. '
            f'The cup slides in from the front and its flange locks in a pocket in the collar.</p>'
            f'<h3>On the rods</h3><ul>'
            f'<li>Pull the rubber paddles off. The holder slides onto the bare {H.ROD_D:g} mm rods until it stops at the bends.</li>'
            f'<li>The left bore is round, with a 45 deg point on top. It sits on the left rod and keeps the holder in the center.</li>'
            f'<li>The right bore is a slot, {CHECKS["rods"]["right_bore_x"][1] - CHECKS["rods"]["right_bore_x"][0]:.1f} mm wide. '
            f'The rods are {H.SPACE_TIP:g} mm apart at the tips and {H.SPACE_BEND:g} mm at the bends. The slot lets the right rod '
            f'move to the side as the holder slides on.</li></ul>'
            f'<h3>The cup</h3><ul>'
            f'<li>The cup rim is {H.GAP:g} mm below the plastic lip ring of the outlet, on the outlet axis.</li>'
            f'<li>The flange sits {H.POCKET:g} mm deep in a pocket. To slide the cup out, lift its front by {H.POCKET:g} mm.</li>'
            f'<li>The cup hangs from its flange, so the {H.CUP_H:g} mm tall cup and the 70 mm cup both fit.</li></ul>'
            f'<h3>Directions in this guide</h3><p>Front is the side of the grinder with the display. Left and right are as you '
            f'stand in front of the grinder.</p></div>'
            f'<div><div class="full"><img src="{img("close")}"></div>'
            f'<div class="full" style="margin-top:4mm"><img src="{img("side")}"></div></div></div>')
    return page(body, n)


def print_page(n):
    rows = [("holder", "Holder", "PLA", "upright, sleeves on the bed (as in the STL)", f'{CHECKS["holder_mass_g_est"]:.0f} g'),
            ("fit_test", "Fit test (optional)", "PLA", "upright (as in the STL)",
             f'{CHECKS["fit_test_volume_cm3"] * H.PLA_DENSITY * H.FILL:.0f} g')]
    tr = "".join(f"<tr><td><b>{t}</b><br><span class='muted'>stl/print/{f}.stl</span></td><td>{m}</td><td>{o}</td>"
                 f"<td class='n'>{g}</td></tr>" for f, t, m, o, g in rows)
    body = (f'<div class="kicker">1</div><h2>Parts to print</h2>'
            f'<p class="lead">Print both parts without supports, in the orientation of the STL files.</p>'
            f'<table><tr><th>Part</th><th>Material</th><th>On the bed</th><th>Mass</th></tr>{tr}</table>'
            f'<h3>Settings</h3><div class="grid2"><p>0.2 mm layers, 4 walls, 20 % infill. The holder stands on the flat '
            f'bottoms of its two sleeves. Add a brim if the bed adhesion of your printer is low.</p>'
            f'<p>Every face that points down is at 45 deg or steeper, except the flat top of the right slot: an '
            f'{CHECKS["rods"]["right_bore_x"][1] - CHECKS["rods"]["right_bore_x"][0]:.1f} mm bridge. The left bore has a '
            f'45 deg point on top, so it prints without a bridge.</p></div>'
            f'<h3>Fit</h3><p>The bores have {H.CLR:g} mm of clearance on the rods, and the pocket {H.FLANGE_CLR:g} mm on the '
            f'flange. If your printer prints holes small, set a hole compensation in the slicer, or change CLR in holder.py.</p>'
            f'<div class="grid2" style="margin-top:4mm"><div class="full"><img src="{img("holder")}"></div>'
            f'<div class="full"><img src="{img("holder_under")}"></div></div>')
    return page(body, n)


def step_html(i, s):
    lines = "".join(f"<li>{E(t)}</li>" for t in s["lines"])
    chk = f'<div class="check">{E(s["check"])}</div>' if s.get("check") else ""
    note = f'<div class="note">{E(s["note"])}</div>' if s.get("note") else ""
    return (f'<div class="step"><div class="shot"><img src="{img(s["img"])}"></div><div><div class="head"><div class="num">{i}</div>'
            f'<h3>{E(s["title"])}</h3></div><ol>{lines}</ol>{chk}{note}</div></div>')


def numbers_page(n):
    C = CHECKS
    meas = [("Rod diameter", f"{H.ROD_D:g} mm", "ROD_D"),
            ("Rod top below the outlet lip", f"{-H.ROD_TOP:g} mm", "ROD_TOP"),
            ("Rod spacing at the tips / at the bends", f"{H.SPACE_TIP:g} / {H.SPACE_BEND:g} mm", "SPACE_TIP, SPACE_BEND"),
            ("Straight part of each rod", f"{H.ROD_STRAIGHT:g} mm", "ROD_STRAIGHT"),
            ("Rod tips in front of the outlet axis", f"{H.TIP_Y:g} mm (10 to 15 measured)", "TIP_Y"),
            ("Cup flange diameter", f"{H.CUP_FLANGE_D:g} mm", "CUP_FLANGE_D"),
            ("Cup rim above the flange", f"{H.CUP_MOUTH_H:g} mm", "CUP_MOUTH_H"),
            ("Cup flange thickness", f"{H.CUP_FLANGE_T:g} mm (estimate)", "CUP_FLANGE_T"),
            ("Cup height", f"{H.CUP_H:g} mm", "CUP_H")]
    tr = "".join(f"<tr><td>{a}</td><td class='n'>{b}</td><td><code>{c}</code></td></tr>" for a, b, c in meas)
    chk = [("Holder and rods, in place", f"{C['holder_rods_mm3']:g} mm³ overlap"),
           ("Holder and rods, as it slides on (40 mm to 0)", f"{C['slide_on_rods_mm3']:g} mm³ overlap"),
           ("Holder and cup, holder and grinder, cup and grinder", f"{C['holder_cup_mm3'] + C['holder_grinder_mm3'] + C['cup_grinder_mm3']:g} mm³ overlap"),
           ("Cup lifted 1.25 mm, out to the front", f"{C['cup_slide_out_lifted_mm3']:g} mm³ overlap; rim {C['cup_slide_out_lifted_rim_below_lip']:g} mm below the lip"),
           ("Cup 1 mm to the front, not lifted", f"{C['cup_forward_1mm_not_lifted_mm3']:g} mm³ overlap: the pocket stops it"),
           ("Holder size", " x ".join(f"{v:g}" for v in C["holder_size_mm"]) + " mm"),
           ("Holder overhang below 47 deg", f"{C['holder_overhang_mm2']:g} mm² (the slot bridge)")]
    tc = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in chk)
    body = (f'<div class="kicker">3</div><h2>Measured values and checks</h2>'
            f'<p class="lead">The holder comes from these numbers. Measure your grinder and cup, change the values at the '
            f'top of holder.py, and run it again.</p>'
            f'<table><tr><th>Value</th><th>In the model</th><th>holder.py</th></tr>{tr}</table>'
            f'<p class="muted" style="margin-top:2mm">Measured on a Sette 270Wi and a Normcore 58 mm dosing cup (tall). The '
            f'shape of the grinder body comes from photos and the maker sizes (130 x 240 x 400 mm). It is only for the figures.</p>'
            f'<h3>What the model checks (checks.json)</h3><table><tr><th>Check</th><th>Result</th></tr>{tc}</table>'
            f'<h3>Rebuild</h3><p><code>.venv/bin/python holder.py</code> makes the STL, STEP and checks.json. '
            f'<code>.venv/bin/python guide.py</code> renders the figures and prints this guide.</p>')
    return page(body, n)


def build_html():
    pages = [cover(), overview(2), print_page(3)]
    n = 4
    for k in range(0, len(STEPS), 2):
        head = '<div class="kicker">2</div><h2>Assembly and use</h2>' if k == 0 else ""
        chunk = "".join(step_html(i + 1, STEPS[i]) for i in range(k, min(k + 2, len(STEPS))))
        pages.append(page(head + chunk, n))
        n += 1
    pages.append(numbers_page(n))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>Sette 270 cup holder build guide</title><style>{CSS}</style></head><body>{"".join(pages)}</body></html>')


def main(render_images=True):
    if render_images:
        import iso_render
        iso_render.main()
    os.makedirs(GDIR, exist_ok=True)
    path = os.path.join(GDIR, "index.html")
    with open(path, "w") as f:
        f.write(build_html())
    pdf = os.path.join(HERE, "sette_holder_guide.pdf")
    chrome = shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")
    r = subprocess.run([chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                        f"--print-to-pdf={pdf}", "file://" + path], capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:])
    print("guide ready:", pdf)


if __name__ == "__main__":
    main("--no-render" not in sys.argv)
