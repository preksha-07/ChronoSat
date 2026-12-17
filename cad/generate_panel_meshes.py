"""
Deterministic CAD Mesh Generator (Python + NumPy)
Generates binary STL meshes for the 3-component Aluminium Honeycomb Sandwich Panel
matching the exact coordinate system and dimensions in `cad/panel_dimensions.json`
and `cad/fusion360_honeycomb_panel.py`.

Outputs:
  - frontend/public/models/top_face_sheet.stl
  - frontend/public/models/honeycomb_core.stl
  - frontend/public/models/bottom_face_sheet.stl
  - cad/exports/top_face_sheet.stl
  - cad/exports/honeycomb_core.stl
  - cad/exports/bottom_face_sheet.stl
  - cad/exports/satellite_honeycomb_panel.stl
"""

import json
import math
import os
import struct
from pathlib import Path
from typing import List, Tuple

import numpy as np


Vec3 = Tuple[float, float, float]
Tri = Tuple[Vec3, Vec3, Vec3]


def _tri_normal(v0: Vec3, v1: Vec3, v2: Vec3) -> Vec3:
    a = np.array(v1, dtype=np.float64) - np.array(v0, dtype=np.float64)
    b = np.array(v2, dtype=np.float64) - np.array(v0, dtype=np.float64)
    n = np.cross(a, b)
    norm = float(np.linalg.norm(n))
    if norm < 1e-12:
        return (0.0, 0.0, 1.0)
    n = n / norm
    return (float(n[0]), float(n[1]), float(n[2]))


def write_binary_stl(path: Path, triangles: List[Tri], header_text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header = header_text.encode("ascii", errors="ignore")[:80].ljust(80, b" ")
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(triangles)))
        for v0, v1, v2 in triangles:
            n = _tri_normal(v0, v1, v2)
            f.write(struct.pack("<3f", *n))
            f.write(struct.pack("<3f", *v0))
            f.write(struct.pack("<3f", *v1))
            f.write(struct.pack("<3f", *v2))
            f.write(struct.pack("<H", 0))


def make_box_triangles(
    x_min: float, x_max: float,
    y_min: float, y_max: float,
    z_min: float, z_max: float,
) -> List[Tri]:
    p000 = (x_min, y_min, z_min)
    p100 = (x_max, y_min, z_min)
    p110 = (x_max, y_max, z_min)
    p010 = (x_min, y_max, z_min)
    p001 = (x_min, y_min, z_max)
    p101 = (x_max, y_min, z_max)
    p111 = (x_max, y_max, z_max)
    p011 = (x_min, y_max, z_max)

    return [
        # Bottom (-Z)
        (p000, p110, p100), (p000, p010, p110),
        # Top (+Z)
        (p001, p101, p111), (p001, p111, p011),
        # Front (-Y)
        (p000, p100, p101), (p000, p101, p001),
        # Back (+Y)
        (p010, p111, p110), (p010, p011, p111),
        # Left (-X)
        (p000, p001, p011), (p000, p011, p010),
        # Right (+X)
        (p100, p110, p111), (p100, p111, p101),
    ]


def make_quad_prism(
    o0: Tuple[float, float],
    o1: Tuple[float, float],
    i1: Tuple[float, float],
    i0: Tuple[float, float],
    z_min: float,
    z_max: float,
) -> List[Tri]:
    """
    Create a watertight hexahedral prism from a 2D quad (o0 -> o1 -> i1 -> i0 in CCW order)
    extruded from z_min to z_max.
    """
    b0 = (o0[0], o0[1], z_min)
    b1 = (o1[0], o1[1], z_min)
    b2 = (i1[0], i1[1], z_min)
    b3 = (i0[0], i0[1], z_min)

    t0 = (o0[0], o0[1], z_max)
    t1 = (o1[0], o1[1], z_max)
    t2 = (i1[0], i1[1], z_max)
    t3 = (i0[0], i0[1], z_max)

    return [
        # Bottom (-Z)
        (b0, b2, b1), (b0, b3, b2),
        # Top (+Z)
        (t0, t1, t2), (t0, t2, t3),
        # Outer face (o0 -> o1)
        (b0, b1, t1), (b0, t1, t0),
        # Inner face (i1 -> i0)
        (b2, b3, t3), (b2, t3, t2),
        # Side (o1 -> i1)
        (b1, b2, t2), (b1, t2, t1),
        # Side (i0 -> o0)
        (b3, b0, t0), (b3, t0, t3),
    ]


def make_honeycomb_core_triangles(
    length_x: float,
    width_y: float,
    z_min: float,
    z_max: float,
    cell_flat: float,
    wall_thickness: float,
) -> List[Tri]:
    triangles: List[Tri] = []
    half_x = length_x / 2.0
    half_y = width_y / 2.0
    rim = 4.0  # Perimeter closure frame thickness (mm)

    # Outer structural perimeter frame (4 non-overlapping edge bars)
    triangles.extend(make_box_triangles(-half_x, half_x, -half_y, -half_y + rim, z_min, z_max))
    triangles.extend(make_box_triangles(-half_x, half_x, half_y - rim, half_y, z_min, z_max))
    triangles.extend(make_box_triangles(-half_x, -half_x + rim, -half_y + rim, half_y - rim, z_min, z_max))
    triangles.extend(make_box_triangles(half_x - rim, half_x, -half_y + rim, half_y - rim, z_min, z_max))

    # Hexagonal cell lattice inside the perimeter frame
    r_outer = cell_flat / math.sqrt(3.0)
    r_inner = (cell_flat - wall_thickness) / math.sqrt(3.0)
    dx = 1.5 * r_outer
    dy = cell_flat

    cols = int(length_x / dx) + 2
    rows = int(width_y / dy) + 2

    max_x = half_x - rim + 0.5
    max_y = half_y - rim + 0.5

    for col in range(-cols // 2, cols // 2 + 1):
        cx = col * dx
        y_shift = (dy / 2.0) if (col % 2 != 0) else 0.0
        for row in range(-rows // 2, rows // 2 + 1):
            cy = row * dy + y_shift
            if abs(cx) + r_outer > max_x or abs(cy) + (cell_flat / 2.0) > max_y:
                continue

            outer_pts = []
            inner_pts = []
            for k in range(6):
                ang = math.radians(60.0 * k)
                ca, sa = math.cos(ang), math.sin(ang)
                outer_pts.append((cx + r_outer * ca, cy + r_outer * sa))
                inner_pts.append((cx + r_inner * ca, cy + r_inner * sa))

            for k in range(6):
                k_next = (k + 1) % 6
                triangles.extend(
                    make_quad_prism(
                        outer_pts[k],
                        outer_pts[k_next],
                        inner_pts[k_next],
                        inner_pts[k],
                        z_min,
                        z_max,
                    )
                )

    return triangles


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    dims_path = repo_root / "cad" / "panel_dimensions.json"
    with open(dims_path, "r", encoding="utf-8") as f:
        dims = json.load(f)

    L = float(dims["length_x_mm"])
    W = float(dims["width_y_mm"])
    t_f = float(dims["face_sheet_thickness_mm"])
    h_c = float(dims["core_thickness_mm"])
    cell_flat = float(dims["cad_visualization_cell_flat_to_flat_mm"])
    wall = float(dims["cad_visualization_wall_thickness_mm"])

    hx, hy = L / 2.0, W / 2.0
    z_core_min = -h_c / 2.0
    z_core_max = h_c / 2.0

    bottom_tris = make_box_triangles(-hx, hx, -hy, hy, z_core_min - t_f, z_core_min)
    core_tris = make_honeycomb_core_triangles(L, W, z_core_min, z_core_max, cell_flat, wall)
    top_tris = make_box_triangles(-hx, hx, -hy, hy, z_core_max, z_core_max + t_f)
    assembled_tris = bottom_tris + core_tris + top_tris

    target_dirs = [
        repo_root / "frontend" / "public" / "models",
        repo_root / "cad" / "exports",
    ]
    for out_dir in target_dirs:
        write_binary_stl(out_dir / "bottom_face_sheet.stl", bottom_tris, "Bottom_Face_Sheet_6061_T6 (mm)")
        write_binary_stl(out_dir / "honeycomb_core.stl", core_tris, "Honeycomb_Core_5052 (mm)")
        write_binary_stl(out_dir / "top_face_sheet.stl", top_tris, "Top_Face_Sheet_6061_T6 (mm)")

    write_binary_stl(
        repo_root / "cad" / "exports" / "satellite_honeycomb_panel.stl",
        assembled_tris,
        "Satellite_Honeycomb_Sandwich_Panel_Assembly (mm)",
    )

    print(
        f"Generated STL meshes: bottom={len(bottom_tris)} tris, "
        f"core={len(core_tris)} tris, top={len(top_tris)} tris, "
        f"total={len(assembled_tris)} tris."
    )


if __name__ == "__main__":
    main()
