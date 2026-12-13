"""Drilling template for hanging Airling on the wall.

Generates two files next to this script:
  wall-template.pdf  A4, 1:1 scale. Print at 100 % ("actual size"), tape to the wall.
  wall-template.stl  3D-printable jig: device-sized disc with marking holes and a
                     shelf for a spirit level.

Dimensions were measured from ../case/lid.stl (origin = device centre, +y = up,
USB cable exits at the bottom):
  - two tapered slots at x = +-20.0 mm  ->  screws 40.0 mm apart
  - slots run from y = 0 (8 mm wide entry) to y = 32 (2 mm tip), surface width
    shrinks ~0.222 mm per mm, chamfered undercut ~2.4 mm deep
  - the screw wedges where the slot width equals the shank (or head) diameter:
    shank 4 mm -> y ~ 22, 3.5 mm -> ~24, 3 mm -> ~26.5
  - device outline diameter 103 mm

Usage:  python wall_template.py      (needs matplotlib, trimesh, manifold3d)
"""

from pathlib import Path

import numpy as np

HERE = Path(__file__).parent

# --- geometry (mm, device centre = origin, +y up) ---------------------------
DEVICE_D = 103.0
SCREW_SPACING = 40.0
SCREW_Y = 22.0  # where a 4 mm shank comes to rest in the slots
SLOT_Y0, SLOT_Y1 = 0.0, 32.0  # slot extent, for the dashed slot preview
SLOT_W0 = 8.0  # entry width at y ~ 4
SLOT_TAPER = 0.2224  # width lost per mm of travel


def slot_width(y):
    return SLOT_W0 - (y - 4.0) * SLOT_TAPER


def stop_y(shank_d):
    return 4.0 + (SLOT_W0 - shank_d) / SLOT_TAPER


# --- PDF ---------------------------------------------------------------------
def make_pdf(path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, FancyArrowPatch

    W, H = 210.0, 297.0
    MM = 1 / 25.4
    fig = plt.figure(figsize=(W * MM, H * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")

    ink, grey, accent = "#111111", "#8a8a8a", "#b0201a"
    cx, cy = W / 2, 170.0  # device centre on the page
    sy = cy + SCREW_Y

    def P(x, y):
        return cx + x, cy + y

    # title + print instruction
    ax.text(W / 2, H - 14, "Airling wall template", ha="center", va="center",
            fontsize=18, weight="bold", color=ink)
    ax.text(W / 2, H - 22, "Print at 100 % / \"actual size\" (no \"fit to page\"). "
            "Check both scale bars with a ruler before drilling.",
            ha="center", va="center", fontsize=8.5, color=ink)

    # level line across the whole page through both screws
    ax.plot([8, W - 8], [sy, sy], color=accent, lw=0.5, ls=(0, (6, 3)))
    ax.text(10, sy + 1.5, "level line: hold a spirit level here", fontsize=7,
            color=accent, va="bottom")

    # vertical centre line
    ax.plot([cx, cx], [cy - DEVICE_D / 2 - 10, cy + DEVICE_D / 2 + 10],
            color=grey, lw=0.4, ls=(0, (8, 2, 1, 2)))

    # device outline
    ax.add_patch(Circle((cx, cy), DEVICE_D / 2, fill=False, ec=ink, lw=0.8))
    ax.text(cx + DEVICE_D / 2 * np.cos(np.radians(-38)) + 2,
            cy + DEVICE_D / 2 * np.sin(np.radians(-38)) - 2,
            "device outline\nØ 103 mm", fontsize=7, color=grey, va="top")

    # slot previews (dashed), as seen from the front
    ys = np.linspace(SLOT_Y0 + 4, SLOT_Y1 - 1, 40)
    for sx in (-SCREW_SPACING / 2, SCREW_SPACING / 2):
        right = [P(sx + slot_width(y) / 2, y) for y in ys]
        left = [P(sx - slot_width(y) / 2, y) for y in ys[::-1]]
        arc = [P(sx + 4 * np.cos(a), 4 + 4 * np.sin(a))
               for a in np.linspace(np.pi, 2 * np.pi, 20)]  # rounded entry, bottom
        ax.add_patch(Polygon(arc + right + left, closed=True, fill=False, ec=grey,
                             lw=0.4, ls=(0, (2, 1.5))))

    # screw marks
    for sx in (-SCREW_SPACING / 2, SCREW_SPACING / 2):
        x, y = P(sx, SCREW_Y)
        ax.add_patch(Circle((x, y), 3.0, fill=False, ec=accent, lw=0.9))
        ax.plot([x - 6, x + 6], [y, y], color=accent, lw=0.6)
        ax.plot([x, x], [y - 6, y + 6], color=accent, lw=0.6)
        ax.add_patch(Circle((x, y), 0.35, color=accent))

    # 40 mm dimension
    dy = sy + 12
    for sx in (-SCREW_SPACING / 2, SCREW_SPACING / 2):
        ax.plot([cx + sx, cx + sx], [sy + 7, dy + 2], color=ink, lw=0.35)
    ax.add_patch(FancyArrowPatch((cx - SCREW_SPACING / 2, dy), (cx + SCREW_SPACING / 2, dy),
                                 arrowstyle="<|-|>,head_length=2.2,head_width=0.9",
                                 mutation_scale=1, lw=0.5, color=ink))
    bg = dict(facecolor="white", edgecolor="none", pad=0.6)
    ax.text(cx, dy + 1.2, "40.0 mm", ha="center", va="bottom", fontsize=9,
            weight="bold", color=ink, bbox=bg)
    ax.text(cx + SCREW_SPACING / 2 + 8, sy, "drill here", fontsize=8, color=accent,
            va="center", weight="bold", bbox=bg)
    ax.text(cx - SCREW_SPACING / 2 - 8, sy, "drill here", fontsize=8, color=accent,
            va="center", ha="right", weight="bold", bbox=bg)

    # 22 mm dimension (screw line to centre)
    vx = cx - 32
    ax.plot([vx - 2, cx - 4], [cy, cy], color=ink, lw=0.35)
    ax.add_patch(FancyArrowPatch((vx, cy), (vx, sy),
                                 arrowstyle="<|-|>,head_length=2.2,head_width=0.9",
                                 mutation_scale=1, lw=0.5, color=ink))
    ax.text(vx - 1.5, (cy + sy) / 2, "22", ha="right", va="center", fontsize=7.5, color=ink)

    # centre / pivot
    ax.add_patch(Circle((cx, cy), 4.1, fill=False, ec=ink, lw=0.5))
    ax.plot([cx - 3, cx + 3], [cy, cy], color=ink, lw=0.5)
    ax.plot([cx, cx], [cy - 3, cy + 3], color=ink, lw=0.5)
    ax.text(cx + 6, cy - 1, "centre = figure pivot", fontsize=7, color=ink, va="top")

    # UP arrow + cable hint
    top = cy + DEVICE_D / 2
    ax.add_patch(FancyArrowPatch((cx, top + 13), (cx, top + 25),
                                 arrowstyle="-|>,head_length=3,head_width=1.6",
                                 mutation_scale=1, lw=1.2, color=ink))
    ax.text(cx + 2.5, top + 18, "UP", fontsize=9, weight="bold", color=ink, va="center")
    ax.text(cx, cy - DEVICE_D / 2 - 3, "↓ USB cable exits at the bottom",
            ha="center", va="top", fontsize=7.5, color=ink)

    # scale bars (both axes: some printers scale x and y differently)
    def hbar(x0, y0, length):
        ax.plot([x0, x0 + length], [y0, y0], color=ink, lw=0.8)
        for t in range(0, int(length) + 1, 10):
            h = 2.5 if t % 50 == 0 else 1.5
            ax.plot([x0 + t, x0 + t], [y0, y0 + h], color=ink, lw=0.5)
        ax.text(x0 + length / 2, y0 - 1.5, f"must measure {length:.0f} mm",
                ha="center", va="top", fontsize=7, color=ink)

    def vbar(x0, y0, length):
        ax.plot([x0, x0], [y0, y0 + length], color=ink, lw=0.8)
        for t in range(0, int(length) + 1, 10):
            h = 2.5 if t % 50 == 0 else 1.5
            ax.plot([x0, x0 + h], [y0 + t, y0 + t], color=ink, lw=0.5)
        ax.text(x0 - 1.5, y0 + length / 2, f"must measure {length:.0f} mm",
                ha="right", va="center", fontsize=7, color=ink, rotation=90)

    hbar(55, 88, 100)
    vbar(190, 100, 100)

    # notes
    notes = [
        "1. Tape the sheet to the wall, level the red line, mark both crosses with an awl or pencil.",
        "2. Screws: shank Ø 3–4 mm, head Ø ≤ 7.5 mm (countersunk heads seat best).",
        "   Leave the heads about 2 mm proud of the wall.",
        "3. Hang the monitor: heads into the wide (lower) end of the slots, then let it slide down.",
        "   It wedges at the narrow end. The outline is drawn for a 4 mm shank; with 3 mm screws",
        "   the monitor hangs about 4.5 mm lower. The 40.0 mm spacing is what matters.",
        "4. The figure swings a half circle around the centre: keep that area free.",
    ]
    for i, line in enumerate(notes):
        ax.text(14, 72 - i * 5.2, line, fontsize=7.5, color=ink, va="top", family="DejaVu Sans")

    ax.text(W / 2, 8, "Airling · github.com/om-hb/airling-air-quality-monitor · CC BY-SA 4.0",
            ha="center", va="center", fontsize=6.5, color=grey)

    fig.savefig(path, format="pdf")
    plt.close(fig)


# --- STL ---------------------------------------------------------------------
PLATE_T = 2.0  # disc thickness
HOLE_D = 3.0  # marking hole (awl, pencil tip, 3 mm pilot drill)
CSK_D = 7.0  # countersink on the front so a pencil tip centres itself
SHELF_Y = 38.0  # bottom of the level shelf (above the marking holes)
SHELF_T = 3.0  # shelf thickness in y
SHELF_H = 10.0  # how far the shelf stands off the plate


def make_stl(path):
    import trimesh
    from trimesh.creation import box, cylinder, cone

    r = DEVICE_D / 2
    plate = cylinder(radius=r, height=PLATE_T, sections=256)
    plate.apply_translation([0, 0, PLATE_T / 2])

    # shelf: straight rib across the disc, a spirit level rests on its top face
    half = np.sqrt(r**2 - (SHELF_Y + SHELF_T) ** 2) - 1.0
    shelf = box(extents=[2 * half, SHELF_T, SHELF_H])
    shelf.apply_translation([0, SHELF_Y + SHELF_T / 2, PLATE_T + SHELF_H / 2 - 0.01])

    # UP arrow, raised 0.8 mm, below the centre so it doesn't hide the holes
    arrow_pts = np.array([[-1.5, -30], [1.5, -30], [1.5, -18], [4.5, -18],
                          [0, -11], [-4.5, -18], [-1.5, -18]])
    arrow = trimesh.creation.extrude_polygon(
        __import__("shapely.geometry", fromlist=["Polygon"]).Polygon(arrow_pts), 0.8)
    arrow.apply_translation([0, 0, PLATE_T - 0.01])

    solid = trimesh.boolean.union([plate, shelf, arrow], engine="manifold")

    cutters = []
    for x, y in [(-SCREW_SPACING / 2, SCREW_Y), (SCREW_SPACING / 2, SCREW_Y), (0, 0)]:
        c = cylinder(radius=HOLE_D / 2, height=PLATE_T * 4, sections=48)
        c.apply_translation([x, y, PLATE_T / 2])
        cutters.append(c)
        # countersink cone on the front (z = PLATE_T), apex pointing into the plate
        k = cone(radius=CSK_D / 2, height=CSK_D / 2, sections=48)
        k.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        k.apply_translation([x, y, PLATE_T + CSK_D / 2 - 1.2])
        cutters.append(k)
    solid = trimesh.boolean.difference([solid] + cutters, engine="manifold")

    assert solid.is_watertight
    solid.export(path)
    return solid


if __name__ == "__main__":
    for d in (3.0, 3.5, 4.0):
        print(f"shank {d} mm -> rests {stop_y(d):.1f} mm above centre")
    make_pdf(HERE / "wall-template.pdf")
    m = make_stl(HERE / "wall-template.stl")
    print("STL bounds", np.round(m.bounds, 2), "volume", round(m.volume, 1))
