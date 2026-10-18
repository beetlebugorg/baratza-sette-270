# Sette 270 cup holder

A printed holder for the Baratza Sette 270. It slides onto the arm rods in the
wide position and holds a Normcore 58 mm dosing cup directly under the outlet.
The cup rim is 3 mm below the outlet lip, on the outlet axis, so all the
grounds go into the cup.

**[Build guide (PDF)](sette_holder_guide.pdf)** ·
[Holder STL](stl/print/holder.stl) ·
[Fit test STL](stl/print/fit_test.stl) ·
[STEP](cad/holder.step)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="doc/iso/hero-dark.png">
  <img src="doc/iso/hero-light.png" alt="The holder and the dosing cup on the Sette 270" width="420">
</picture>

## The holder

- **On the bare rods.** Pull the two rubber paddles off. The holder slides
  onto the 8 mm rods from the front until it stops at the bends. No part of
  the holder is behind the bends. You need no tools.
- **Centered.** The left bore is round, with a 45 deg point on top. Its weight
  keeps it on the left rod. The right bore is a slot: the rods are 100 mm apart
  at the tips and 97 mm at the bends, and the slot lets the right rod move to
  the side as the holder slides on.
- **Locked cup.** The cup slides in from the front, under the outlet. Its
  flange drops 1.2 mm into a pocket in the collar. The cup does not move until
  you lift its front.
- **Any cup height.** The cup hangs from its flange. The 77 mm tall
  cup and the 70 mm cup both fit.
- **Slim form.** A thin collar holds the cup. Under the collar, a smooth
  concave flare goes down and out to the two sleeves on the rods.
- **No supports.** The holder prints upright on its two sleeves. All the
  outer faces point up. The inside is a 45 deg cone. The only bridge is the
  11 mm flat top of the right slot.
- **Checked in the model.** `holder.py` checks the holder against the rods, the
  cup and the grinder model, as the holder slides on and as the cup slides out.
  The results are in [`checks.json`](checks.json).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="doc/iso/close-dark.png">
  <img src="doc/iso/close-light.png" alt="The cup in the holder, under the outlet" width="360">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="doc/iso/holder-dark.png">
  <img src="doc/iso/holder-light.png" alt="The holder: the collar with the flange pocket, the round bore and the slot" width="400">
</picture>

## Print

| File | Material | On the bed | Mass |
|---|---|---|---|
| `stl/print/holder.stl` | PLA | upright, sleeves on the bed (as in the STL) | 24 g |
| `stl/print/fit_test.stl` (optional) | PLA | upright (as in the STL) | 7 g |

0.2 mm layers, 4 walls, 20 % infill, no supports. The masses are estimates
from the volume. The bores have 0.15 mm of clearance on the rods. If your
printer prints holes small, set a hole compensation in the slicer, or change
`CLR` in `holder.py`.

Print the fit test first if you want to check the bores and the cup position.
It is the two sleeves and a post. The top of the post marks the center of the
cup rim: it must be under the center of the outlet, 3 mm below the lip.

## Use

1. Remove the grounds bin. Pull the rubber paddles off the rods. Turn the arms
   to the wide position.
2. Slide the holder onto the rods, the open side of the collar to the front,
   until it stops at the bends.
3. Put the cup flange on the front ends of the collar and push the cup back
   until it drops into the pocket.
4. On the 270Wi, tare the scale with the holder and the empty cup. Grind.
5. Lift the front of the cup and pull it out to the front.

## Measured values

The model comes from these measurements, on a Sette 270Wi and a Normcore
58 mm dosing cup (tall version). They are at the top of `holder.py`.

| Value | mm | `holder.py` |
|---|---|---|
| Rod diameter | 8 | `ROD_D` |
| Rod top below the plastic lip ring of the outlet | 30 | `ROD_TOP` |
| Rod spacing, at the tips and at the bends | 100, 97 | `SPACE_TIP`, `SPACE_BEND` |
| Straight part of each rod | 45 | `ROD_STRAIGHT` |
| Rod tips in front of the outlet axis | 12 (measured 10 to 15) | `TIP_Y` |
| Cup flange diameter | 68 | `CUP_FLANGE_D` |
| Cup rim above the flange | 6 | `CUP_MOUTH_H` |
| Cup flange thickness | 1.5 (estimate) | `CUP_FLANGE_T` |
| Cup height | 77 | `CUP_H` |

The grinder body (base, spine, head, hopper) is an approximation from photos
and the maker sizes, 130 x 240 x 400 mm. It is only for the figures and for
the clearance checks near the holder.

## Build

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python holder.py      # STL, STEP and checks.json
.venv/bin/python guide.py       # line-art figures (doc/iso/) and the PDF guide
```

`guide.py` runs `iso_render.py`. It draws the figures with three.js in
headless Chromium (`npm install` in `iso/`, done on the first run) and the
line-art look of `web/lineart.js`.

| Path | Content |
|---|---|
| `holder.py` | build123d model of the holder, the fit test, the cup, the rods and the grinder; checks |
| `iso_render.py`, `iso/`, `web/lineart.js` | line-art renders, light and dark |
| `guide.py`, `guide/index.html`, `sette_holder_guide.pdf` | the build guide |
| `stl/print/` | the parts to print, in print orientation |
| `stl/models/` | every part in place, in the grinder frame (for the renders) |
| `cad/` | STEP files of the parts to print |

## License

Code MIT, designs and documents CC BY 4.0. See [LICENSE.md](LICENSE.md).
Baratza, Sette and Normcore are trademarks of their owners. This project is
not affiliated with them.
