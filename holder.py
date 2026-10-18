"""Cup holder for the Baratza Sette 270 (wide stance, rubber paddles off) and the Normcore 58 mm dosing cup.

Run:  .venv/bin/python holder.py
  stl/print/holder.stl, stl/print/fit_test.stl   the parts to print, in print orientation (bed at z = 0)
  stl/models/*.stl                               the grinder, the rods, the cup and the holder in place
  cad/holder.step, cad/fit_test.step
  checks.json                                    clearances, slide paths, overhangs and mass

Model frame (mm): X to the right of the grinder, Y to the front, Z up.
The origin is on the outlet axis, at the bottom edge of the plastic lip ring of the outlet.
"""
import json
import math
import os

from build123d import (Axis, Box, Cylinder, Line, Location, Polyline, Pos, Rot, Sphere, Spline, ThreePointArc, Vector, Wire,
                       export_step, export_stl, extrude, fillet, make_face, revolve)

HERE = os.path.dirname(os.path.abspath(__file__))
STL_PRINT = os.path.join(HERE, "stl", "print")
STL_MODELS = os.path.join(HERE, "stl", "models")
CAD = os.path.join(HERE, "cad")

# --------------------------------------------------------------------------
# Measured on the grinder (Sette 270Wi) and the cup, with calipers and a rule
# --------------------------------------------------------------------------
ROD_D = 8.0              # arm rod diameter
ROD_TOP = -30.0          # rod top, below the outlet lip
ROD_Z = ROD_TOP - ROD_D / 2
ROD_STRAIGHT = 45.0      # straight part of each rod, tip to bend
TIP_Y = 12.0             # the rod tips are 10 to 15 mm in front of the outlet axis
BEND_Y = TIP_Y - ROD_STRAIGHT
SPACE_TIP = 100.0        # rod center spacing at the tips
SPACE_BEND = 97.0        # rod center spacing at the bends
CUP_MOUTH_D = 57.0       # cup rim (outer)
CUP_MOUTH_H = 6.0        # rim above the flange top face
CUP_FLANGE_D = 68.0
CUP_FLANGE_T = 1.5       # estimated from photos (not measured)
CUP_BODY_D = 57.0        # body under the flange; it tapers to CUP_FOOT_D
CUP_FOOT_D = 55.0
CUP_H = 77.0             # tall version: rim to bottom

# --------------------------------------------------------------------------
# Design values
# --------------------------------------------------------------------------
GAP = 3.0                # cup rim below the outlet lip, cup seated
POCKET = 1.2             # depth of the flange pocket: the cup lifts this much to slide out
CLR = 0.15               # radial clearance of the bores on the rods
FLANGE_CLR = 0.4         # radial clearance of the flange in the pocket
WALL = 2.6               # sleeve wall beside the bore
COLLAR_R = 37.0          # outer radius of the collar top
TOP_ROUND = 1.0          # round on the outer top edge of the collar
CONE_DROP = 6.0          # the 45 deg cone under the collar starts this far below the pocket floor
SLEEVE_TOP_Z = -25.5     # top of the sleeves: 4 mm above the slot
SLEEVE_ROUND = 3.0       # round on the outer top edge of the sleeves
# The rear and the front faces are planes that lean out as they go up (print overhang 7 deg and 11 deg).
# No part of the holder is behind the rod bends.
BACK_Y = BEND_Y + 4.0    # rear face at the bed: at the rod top it is 0.9 mm in front of the rod bends
BACK_TOP_Y = BEND_Y      # rear face at the collar top: directly above the rod bends
FRONT_Y = TIP_Y + 2.0    # front face at the bed, 2 mm in front of the rod tips
HORN_Y = 20.0            # front face at the collar top: the pocket wall holds the flange there

RIM_Z = -GAP                                   # cup rim, seated
FLANGE_TOP_Z = RIM_Z - CUP_MOUTH_H
FLANGE_BOT_Z = FLANGE_TOP_Z - CUP_FLANGE_T     # the pocket floor
SEAT_TOP_Z = FLANGE_BOT_Z + POCKET             # the top face of the collar
BORE_R = ROD_D / 2 + CLR
BED_Z = ROD_Z - BORE_R - 3.0                   # the sleeve bottoms are the print bed
COLLAR_IN = CUP_BODY_D / 2 + 0.5               # collar bore and the front opening (half width)
POCKET_R = CUP_FLANGE_D / 2 + FLANGE_CLR

PLA_DENSITY = 1.24
FILL = 0.55              # printed mass / solid mass at 4 walls, 20 % infill (estimate)


def rod_x(y, side):
    """Rod center X at Y on the straight part; side = -1 left, +1 right."""
    half = SPACE_BEND / 2 + (SPACE_TIP - SPACE_BEND) / 2 * (y - BEND_Y) / ROD_STRAIGHT
    return side * half


ROD_ANGLE = math.degrees(math.atan2((SPACE_TIP - SPACE_BEND) / 2, ROD_STRAIGHT))   # each rod, from the Y axis


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def prism_yz(pts, x0, x1):
    """A polygon in the YZ plane (points (y, z)), extruded from x0 to x1."""
    face = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


def prism_xz(pts, y0, y1):
    """A polygon in the XZ plane (points (x, z)), extruded from y0 to y1."""
    face = make_face(Polyline(*[(x, y0, z) for x, z in pts], close=True))
    return extrude(face, amount=y1 - y0, dir=(0, 1, 0))


def revolve_rz(pts):
    """A profile in (r, z), turned about the Z axis."""
    face = make_face(Polyline(*[(r, 0, z) for r, z in pts], close=True))
    return revolve(face, Axis.Z, 360)


def teardrop(r, n=48):
    """A circle of radius r with a 45 deg point on top, in (x, z): it prints without a bridge."""
    pts = [(0, r * math.sqrt(2))]
    for k in range(n + 1):
        a = math.radians(135 + 270 * k / n)      # from the upper left, down through the bottom, to the upper right
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def rounded_rect(x0, x1, z0, z1, r, n=10):
    """A rectangle in (x, z) with its two top corners rounded to r."""
    pts = [(x0, z0), (x1, z0)]
    for k in range(n + 1):
        a = math.radians(90 * k / n)
        pts.append((x1 - r + r * math.cos(a), z1 - r + r * math.sin(a)))
    for k in range(n + 1):
        a = math.radians(90 + 90 * k / n)
        pts.append((x0 + r + r * math.cos(a), z1 - r + r * math.sin(a)))
    return pts


def vol(s):
    try:
        return abs(s.volume)
    except Exception:
        return 0.0


def overlap(a, b):
    try:
        return vol(a & b)
    except Exception:
        return float("nan")


# --------------------------------------------------------------------------
# The holder
# --------------------------------------------------------------------------
def face_y(z):
    """Y of the rear face and of the front face at height z."""
    t = (z - BED_Z) / (SEAT_TOP_Z - BED_Z)
    return BACK_Y + (BACK_TOP_Y - BACK_Y) * t, FRONT_Y + (HORN_Y - FRONT_Y) * t


def slot_span():
    """X span of the right bore. The holder slides along the left rod (the left bore is round), so the right
    rod moves sideways in the right bore as the holder slides on: sample the rod in the holder frame."""
    ux, uy = -math.tan(math.radians(ROD_ANGLE)), 1.0          # slide direction (left rod, toward the front)
    y0, y1 = face_y(ROD_Z + BORE_R)[0], face_y(ROD_Z - BORE_R)[1]   # the longest line of the bore
    xs = []
    for i in range(0, 441):
        s = i * 0.1                                           # holder offset to the front, along Y
        for j in range(0, 101):
            yh = y0 + (y1 - y0) * j / 100                     # a point in the bore, holder frame
            y = yh + s                                        # the same point on the grinder
            if BEND_Y <= y <= TIP_Y:
                xs.append(rod_x(y, +1) - ux * s)
    return min(xs), max(xs)


def sleeve_geom():
    """The X span of the two sleeves: the bores and a wall on each side."""
    lo, hi = slot_span()
    return dict(lo=lo, hi=hi, in_x=lo - BORE_R - WALL, out_x=hi + BORE_R + WALL)


def sleeve(side, in_x, out_x, y0, y1, n=10):
    """One sleeve along Y: a rectangle in (x, z) with the outer top edge rounded."""
    pts = [(in_x, BED_Z), (out_x, BED_Z)]
    for k in range(n + 1):
        p = math.radians(90 * k / n)
        pts.append((out_x - SLEEVE_ROUND + SLEEVE_ROUND * math.cos(p), SLEEVE_TOP_Z - SLEEVE_ROUND + SLEEVE_ROUND * math.sin(p)))
    pts.append((in_x, SLEEVE_TOP_Z))
    return prism_xz([(side * x, z) for x, z in pts], y0, y1)


def outer_form(out_x, n=12):
    """The collar and the flare, turned about the cup axis. The flare is a concave curve (a quarter ellipse) from
    the collar edge down and out to the sleeve tops: vertical at the collar, horizontal at the sleeve tops."""
    land_r = out_x - SLEEVE_ROUND
    zc = SEAT_TOP_Z - TOP_ROUND
    a, b = land_r - COLLAR_R, zc - SLEEVE_TOP_Z
    curve = [(land_r - a * math.cos(math.radians(p)), 0, zc - b * math.sin(math.radians(p))) for p in
             (90 - 90 * k / n for k in range(n + 1))]
    t = TOP_ROUND * (1 - 1 / math.sqrt(2))
    edges = [Line((0, 0, BED_Z), (land_r, 0, BED_Z)),
             Line((land_r, 0, BED_Z), (land_r, 0, SLEEVE_TOP_Z)),
             Spline(*curve, tangents=[(-1, 0, 0), (0, 0, 1)]),
             ThreePointArc((COLLAR_R, 0, zc), (COLLAR_R - t, 0, SEAT_TOP_Z - t), (COLLAR_R - TOP_ROUND, 0, SEAT_TOP_Z)),
             Line((COLLAR_R - TOP_ROUND, 0, SEAT_TOP_Z), (0, 0, SEAT_TOP_Z)),
             Line((0, 0, SEAT_TOP_Z), (0, 0, BED_Z))]
    return revolve(make_face(Wire(edges)), Axis.Z, 360)


def holder():
    g = sleeve_geom()
    lo, hi, in_x, out_x = g["lo"], g["hi"], g["in_x"], g["out_x"]

    # Outer form: the collar on a concave flare, turned about the cup axis, and the two sleeves under it
    body = outer_form(out_x)
    for side in (-1, 1):
        body = body + sleeve(side, in_x, out_x, BACK_Y - 10, FRONT_Y + 10)

    # Inside: a 45 deg cone from the collar bore down and out, between the sleeves
    z_cone = FLANGE_BOT_Z - CONE_DROP
    deep = z_cone - BED_Z + 6
    cone = revolve_rz([(0, z_cone), (COLLAR_IN, z_cone), (COLLAR_IN + deep, z_cone - deep), (0, z_cone - deep)])
    body = body - (cone & Pos(0, 0, -50) * Box(2 * in_x, 300, 200))

    # Flange pocket
    body = body - Pos(0, 0, FLANGE_BOT_Z + 10) * Cylinder(POCKET_R, 20)

    # Keep: the leaning front and rear faces, and the bed
    keep = prism_yz([(BACK_Y, BED_Z), (FRONT_Y, BED_Z), (face_y(20)[1], 20), (face_y(20)[0], 20)], -out_x - 1, out_x + 1)
    body = body & keep

    # Front opening for the cup body, and the collar bore
    body = body - Pos(0, 50, 0) * Box(2 * COLLAR_IN, 100, 200)
    body = body - Cylinder(COLLAR_IN, 200)

    # Lead-in on the front ends of the collar top: the flange rides up onto the seat
    y_wall = math.sqrt(POCKET_R ** 2 - COLLAR_IN ** 2)    # the front end of the pocket wall
    body = body - prism_yz([(y_wall + 0.6, SEAT_TOP_Z + 0.01), (HORN_Y + 0.01, SEAT_TOP_Z - 0.9),
                            (HORN_Y + 1, SEAT_TOP_Z - 0.9), (HORN_Y + 1, SEAT_TOP_Z + 5), (y_wall + 0.6, SEAT_TOP_Z + 5)], -out_x, out_x)

    # Left bore: a teardrop on the left rod, along the rod
    tear = prism_xz(teardrop(BORE_R), -60, 60)
    y_mid = (BACK_Y + FRONT_Y) / 2
    left = Pos(rod_x(y_mid, -1), y_mid, ROD_Z) * Rot(0, 0, ROD_ANGLE) * tear
    body = body - left
    # Right bore: a slot, wide in X, with a flat top that sits on the rod
    slot_top = ROD_Z + BORE_R + 0.06               # the left rod sits in the 45 deg flanks, 0.06 mm above center
    right = prism_xz([(lo - BORE_R - 0.05, slot_top - 2 * BORE_R - 0.2), (hi + BORE_R + 0.05, slot_top - 2 * BORE_R - 0.2),
                      (hi + BORE_R + 0.05, slot_top), (lo - BORE_R - 0.05, slot_top)], BACK_Y - 15, FRONT_Y + 15)
    body = body - right
    return body, (lo, hi, slot_top)


def fit_test():
    """The two sleeves of the holder and a cross bar, with a post that ends at the cup rim, on the outlet axis.
    Slide it onto the rods to check the bores and the place of the cup before you print the holder."""
    g = sleeve_geom()
    lo, hi, in_x, out_x = g["lo"], g["hi"], g["in_x"], g["out_x"]
    body = None
    for side in (-1, 1):
        s = sleeve(side, in_x, out_x, BACK_Y, BACK_Y + 16)
        body = s if body is None else body + s
    body = body + Pos(0, BACK_Y + 5, BED_Z + 2) * Box(2 * in_x + 2, 10, 4)
    # An arm from the bar to the outlet axis, and a post up to the cup rim height
    body = body + Pos(0, (BACK_Y + 0) / 2 + 2.5, BED_Z + 2) * Box(6, -BACK_Y + 5, 4)
    body = body + Pos(0, 0, (BED_Z + RIM_Z) / 2) * Box(5, 5, RIM_Z - BED_Z)
    tear = prism_xz(teardrop(BORE_R), -60, 60)
    y_mid = BACK_Y + 8
    body = body - Pos(rod_x(y_mid, -1), y_mid, ROD_Z) * Rot(0, 0, ROD_ANGLE) * tear
    slot_top = ROD_Z + BORE_R + 0.06
    body = body - prism_xz([(lo - BORE_R - 0.05, slot_top - 2 * BORE_R - 0.2), (hi + BORE_R + 0.05, slot_top - 2 * BORE_R - 0.2),
                            (hi + BORE_R + 0.05, slot_top), (lo - BORE_R - 0.05, slot_top)], BACK_Y - 5, BACK_Y + 25)
    return body


# --------------------------------------------------------------------------
# The cup, the rods and the grinder (shapes from photos; the rods, the outlet and the cup are measured)
# --------------------------------------------------------------------------
def cup(z_rim=RIM_Z):
    r0, rb, rf, rm = CUP_MOUTH_D / 2, CUP_BODY_D / 2, CUP_FLANGE_D / 2, CUP_FOOT_D / 2
    zt, zf, zb = z_rim, z_rim - CUP_MOUTH_H, z_rim - CUP_H
    fillet = [(rm - 9 + 9 * math.sin(math.radians(a)), zb + 9 - 9 * math.cos(math.radians(a))) for a in range(0, 91, 10)]
    out = [(0, zb)] + fillet + [(rb, zf - CUP_FLANGE_T), (rf, zf - CUP_FLANGE_T), (rf, zf), (r0, zf), (r0, zt),
                                (r0 - 1.2, zt), (r0 - 1.2, zf - 2), (rb - 1.2, zf - 3), (rm - 1.2, zb + 9)]
    inner = [(rm - 10.2 + 9 * math.sin(math.radians(a)), zb + 10.2 - 9 * math.cos(math.radians(a))) for a in range(90, -1, -10)]
    return revolve_rz(out + inner + [(0, zb + 1.2)])


def rod(side):
    """One arm rod: the straight part, the bend, and the part back into the scale panel."""
    tip = Vector(rod_x(TIP_Y, side), TIP_Y, ROD_Z)
    bend = Vector(rod_x(BEND_Y, side), BEND_Y, ROD_Z)
    panel = Vector(side * 33.0, BEND_Y - 14.0, ROD_Z)
    parts = []
    for a, b in ((tip, bend), (bend, panel), (panel, panel + Vector(0, -12, 0))):
        d = b - a
        c = Cylinder(ROD_D / 2, d.length, align=None)
        ang_z = math.degrees(math.atan2(d.Y, d.X))
        parts.append(Location(a) * Rot(0, 0, ang_z) * Rot(0, 90, 0) * c)
    parts += [Pos(bend) * Sphere(ROD_D / 2), Pos(panel) * Sphere(ROD_D / 2)]
    s = parts[0]
    for p in parts[1:]:
        s = s + p
    return s


BASE_Z = -188.0          # the counter, below the outlet lip (photos)
HEAD_Z = 39.0            # the bottom of the head


def soft(shape, r, axis=None):
    """Round the edges of a shape (the edges parallel to axis only, if given). The shape stays as is if OCC fails."""
    try:
        edges = shape.edges() if axis is None else shape.edges().filter_by(axis)
        return fillet(edges, r)
    except Exception:
        return shape


def grinder():
    """The Sette 270Wi without its rods: base, spine, front plate, scale panel, head, display, rings, outlet and
    hopper. Outer sizes 130 x 240 x 400 mm (maker data). The outlet ring is measured; the rest is from photos."""
    parts = {}
    # Base: a plinth with a rubber mat in front
    base = soft(Pos(0, -62, BASE_Z + 10) * Box(130, 250, 20), 14, Axis.Z)
    parts["base"] = base
    parts["mat"] = soft(Pos(0, 8, BASE_Z + 21) * Box(92, 100, 2), 8, Axis.Z)
    # Spine: the C at the rear, from the base up to the head. Its front face leans back as it goes up
    front = [(-98, BASE_Z + 20), (-70, ROD_Z - 30), (-60, HEAD_Z)]
    spine = prism_yz([(-187, BASE_Z + 20)] + front + [(-190, HEAD_Z)], -61, 61)
    parts["spine"] = spine
    # Front plate: silver, on the front face of the spine, with the dark arch below the scale panel
    plate = prism_yz([(-98, BASE_Z + 20), (-96, BASE_Z + 20), (-68, ROD_Z - 30), (-58, HEAD_Z), (-60, HEAD_Z), (-70, ROD_Z - 30)],
                     -56, 56)
    parts["plate"] = plate
    arch_pts = []
    for k in range(25):
        t = -1 + 2 * k / 24
        zz = BASE_Z + 20 + 110 * (1 - t * t)
        arch_pts.append((40 * t, zz))
    z_lo = BASE_Z + 20
    face = make_face(Polyline(*[(x, -96 + (z - z_lo) * 28 / (ROD_Z - 30 - z_lo) + 0.6, z) for x, z in arch_pts], close=True))
    parts["arch"] = extrude(face, amount=1.2, dir=(0, 1, 0.21))
    # Scale panel: the block that the rods go into
    parts["panel"] = soft(Pos(0, -60, ROD_Z + 2) * Box(84, 18, 42), 4, Axis.Y)
    # Head: the top block, with the display in its front face
    head = soft(Pos(0, -65, HEAD_Z + 33) * Box(126, 250, 66), 16, Axis.Z)
    parts["head"] = soft(head, 3, None)
    parts["display"] = soft(Pos(0, 60.5, HEAD_Z + 34) * Box(88, 2, 44), 4, Axis.Y)
    # Rings under the head: the grind ring, the burr carrier and the outlet with its plastic lip ring
    parts["collar"] = revolve_rz([(0, 24), (44, 24), (44, 30), (42, 31), (42, HEAD_Z), (0, HEAD_Z)])
    parts["burr_ring"] = revolve_rz([(0, 5), (34, 5), (36, 7), (36, 24), (0, 24)])
    parts["outlet"] = revolve_rz([(11, 0), (16, 0), (17, 1), (17, 6.2), (11, 6.2)])
    # Hopper and lid
    parts["hopper"] = revolve_rz([(0, HEAD_Z + 66), (46, HEAD_Z + 66), (50, HEAD_Z + 80), (76, HEAD_Z + 168), (76, HEAD_Z + 180),
                                  (0, HEAD_Z + 180)])
    parts["lid"] = revolve_rz([(0, HEAD_Z + 180), (77, HEAD_Z + 180), (77, HEAD_Z + 184), (60, HEAD_Z + 190), (0, HEAD_Z + 192)])
    return parts


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------
def overhang_area(shape, bed_z, limit_deg=47.0):
    """Area of the faces that point down more than limit_deg from vertical, except the faces on the bed.
    47 deg: the 45 deg faces of the cone tessellate to 44 to 46 deg."""
    import numpy as np
    m = mesh_of(shape)
    n = m.face_normals
    a = m.area_faces
    zc = m.triangles_center[:, 2]
    down = n[:, 2] < -math.sin(math.radians(limit_deg))      # limit_deg from vertical
    off_bed = zc > bed_z + 0.05
    return float(np.sum(a[down & off_bed]))


def mesh_of(shape):
    import tempfile
    import trimesh
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f:
        path = f.name
    export_stl(shape, path, tolerance=0.02, angular_tolerance=0.15)
    m = trimesh.load(path)
    os.remove(path)
    return m


def checks(h, slot, rods, cup_s, gr):
    lo, hi, slot_top = slot
    res = {}
    res["rods"] = dict(rod_d=ROD_D, rod_top_below_lip=-ROD_TOP, spacing_tip=SPACE_TIP, spacing_bend=SPACE_BEND,
                       straight=ROD_STRAIGHT, tip_in_front_of_outlet=TIP_Y, rod_angle_deg=round(ROD_ANGLE, 2),
                       right_bore_x=[round(lo - BORE_R, 2), round(hi + BORE_R, 2)])
    # Contact: the parts at home
    res["holder_rods_mm3"] = round(sum(overlap(h, r) for r in rods), 3)
    res["holder_cup_mm3"] = round(overlap(h, cup_s), 3)
    res["holder_grinder_mm3"] = round(sum(overlap(h, g) for g in gr.values()), 3)
    res["cup_grinder_mm3"] = round(sum(overlap(cup_s, g) for g in gr.values()), 3)
    res["cup_rim_below_lip"] = GAP
    # Slide on: the holder moves along the left rod from in front of the tips to home
    ux = -math.tan(math.radians(ROD_ANGLE))
    worst = 0.0
    for s in (40, 30, 20, 10, 5, 2, 1, 0.5):
        moved = Pos(ux * s, s, 0) * h
        worst = max(worst, sum(overlap(moved, r) for r in rods))
    res["slide_on_rods_mm3"] = round(worst, 3)
    # Cup in and out: lifted by the pocket depth it slides out to the front; not lifted it cannot
    lifted = []
    for t in (2, 10, 20, 30, 40, 55, 70):
        c = Pos(0, t, POCKET + 0.05) * cup_s
        lifted.append(overlap(c, h) + sum(overlap(c, g) for g in gr.values()) + sum(overlap(c, r) for r in rods))
    res["cup_slide_out_lifted_mm3"] = round(max(lifted), 3)
    res["cup_slide_out_lifted_rim_below_lip"] = round(GAP - POCKET - 0.05, 2)
    res["cup_forward_1mm_not_lifted_mm3"] = round(overlap(Pos(0, 1.0, 0) * cup_s, h), 3)
    res["pocket_depth"] = POCKET
    # Print
    v = vol(h) / 1000
    res["holder_volume_cm3"] = round(v, 2)
    res["holder_mass_g_est"] = round(v * PLA_DENSITY * FILL, 1)
    res["holder_overhang_mm2"] = round(overhang_area(h, BED_Z), 1)
    bb = h.bounding_box()
    res["holder_size_mm"] = [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]
    return res


# --------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------
def main():
    for d in (STL_PRINT, STL_MODELS, CAD):
        os.makedirs(d, exist_ok=True)
    for f in os.listdir(STL_MODELS):
        os.remove(os.path.join(STL_MODELS, f))
    h, slot = holder()
    ft = fit_test()
    rods = [rod(-1), rod(1)]
    cup_s = cup()
    gr = grinder()

    # In place (model frame)
    export_stl(h, os.path.join(STL_MODELS, "holder.stl"), tolerance=0.01, angular_tolerance=0.05)
    export_stl(ft, os.path.join(STL_MODELS, "fit_test.stl"), tolerance=0.02, angular_tolerance=0.15)
    export_stl(cup_s, os.path.join(STL_MODELS, "cup.stl"), tolerance=0.05, angular_tolerance=0.2)
    export_stl(rods[0] + rods[1], os.path.join(STL_MODELS, "rods.stl"), tolerance=0.05, angular_tolerance=0.2)
    for k, g in gr.items():
        export_stl(g, os.path.join(STL_MODELS, f"grinder_{k}.stl"), tolerance=0.1, angular_tolerance=0.3)
    # Print orientation: as in place, the bed at z = 0
    hp = Pos(0, 0, -BED_Z) * h
    fp = Pos(0, 0, -BED_Z) * ft
    export_stl(hp, os.path.join(STL_PRINT, "holder.stl"), tolerance=0.01, angular_tolerance=0.1)
    export_stl(fp, os.path.join(STL_PRINT, "fit_test.stl"), tolerance=0.01, angular_tolerance=0.1)
    export_step(hp, os.path.join(CAD, "holder.step"))
    export_step(fp, os.path.join(CAD, "fit_test.step"))

    res = checks(h, slot, rods, cup_s, gr)
    res["fit_test_volume_cm3"] = round(vol(ft) / 1000, 2)
    res["fit_test_overhang_mm2"] = round(overhang_area(ft, BED_Z), 1)
    with open(os.path.join(HERE, "checks.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
