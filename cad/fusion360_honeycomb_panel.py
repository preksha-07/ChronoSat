"""
Autodesk Fusion 360 Python API Script
Project: Simulation-Based Digital Twin for a Lightweight Satellite Honeycomb Panel

How to run inside Autodesk Fusion 360:
1. Open Autodesk Fusion 360 -> Design workspace.
2. Press Shift+S (Utilities -> ADD-INS -> Scripts and Add-Ins).
3. Click '+' next to 'My Scripts' and select this file's folder (`cad/`).
4. Select `fusion360_honeycomb_panel` and click 'Run'.
5. The script builds all three components (Bottom Face Sheet, Honeycomb Core,
   Top Face Sheet) positioned in assembly coordinates, applies material appearances,
   and exports STEP + STL files into `cad/exports/`.
"""

import math
import os

try:
    import adsk.core
    import adsk.fusion
    import traceback
except ImportError as exc:
    raise RuntimeError(
        "This script must be executed inside Autodesk Fusion 360's Python environment "
        "(where `adsk.core` and `adsk.fusion` are available). For standalone web-ready "
        "mesh generation without Fusion 360, run `python cad/generate_panel_meshes.py`."
    ) from exc


# Panel dimensions in centimeters (Fusion 360 internal unit is cm!)
PANEL_LENGTH_CM = 30.0     # 300.0 mm
PANEL_WIDTH_CM = 20.0      # 200.0 mm
FACE_THICKNESS_CM = 0.10   # 1.0 mm
CORE_THICKNESS_CM = 1.30   # 13.0 mm
CELL_FLAT_CM = 1.60        # 16.0 mm macro-scale honeycomb pitch for clean CAD export
WALL_THICKNESS_CM = 0.16   # 1.6 mm wall thickness
EXPLODED_GAP_CM = 2.20     # 22.0 mm exploded separation


def _create_box_component(
    root_comp: "adsk.fusion.Component",
    name: str,
    length_cm: float,
    width_cm: float,
    thickness_cm: float,
    z_offset_cm: float,
) -> "adsk.fusion.Occurrence":
    transform = adsk.core.Matrix3D.create()
    transform.translation = adsk.core.Vector3D.create(0.0, 0.0, z_offset_cm)
    occ = root_comp.occurrences.addNewComponent(transform)
    comp = occ.component
    comp.name = name

    sketch = comp.sketches.add(comp.xYConstructionPlane)
    p1 = adsk.core.Point3D.create(-length_cm / 2.0, -width_cm / 2.0, 0.0)
    p2 = adsk.core.Point3D.create(length_cm / 2.0, width_cm / 2.0, 0.0)
    sketch.sketchCurves.sketchLines.addTwoPointRectangle(p1, p2)

    profile = sketch.profiles.item(0)
    extrudes = comp.features.extrudeFeatures
    ext_input = extrudes.createInput(
        profile, adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    )
    ext_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(thickness_cm))
    extrude = extrudes.add(ext_input)
    extrude.bodies.item(0).name = f"{name}_Body"
    return occ


def _create_honeycomb_core_component(
    root_comp: "adsk.fusion.Component",
    name: str,
    length_cm: float,
    width_cm: float,
    thickness_cm: float,
    cell_flat_cm: float,
    wall_cm: float,
    z_offset_cm: float,
) -> "adsk.fusion.Occurrence":
    transform = adsk.core.Matrix3D.create()
    transform.translation = adsk.core.Vector3D.create(0.0, 0.0, z_offset_cm)
    occ = root_comp.occurrences.addNewComponent(transform)
    comp = occ.component
    comp.name = name

    # Step 1: Solid core block
    sketch = comp.sketches.add(comp.xYConstructionPlane)
    p1 = adsk.core.Point3D.create(-length_cm / 2.0, -width_cm / 2.0, 0.0)
    p2 = adsk.core.Point3D.create(length_cm / 2.0, width_cm / 2.0, 0.0)
    sketch.sketchCurves.sketchLines.addTwoPointRectangle(p1, p2)
    block_ext = comp.features.extrudeFeatures.addSimple(
        sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(thickness_cm),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
    )
    block_ext.bodies.item(0).name = "Honeycomb_Core_Body"

    # Step 2: Cut hexagonal cells (flat-top hex grid) leaving perimeter rim
    hex_sketch = comp.sketches.add(comp.xYConstructionPlane)
    apothem = (cell_flat_cm - wall_cm) / 2.0
    radius = apothem / (math.sqrt(3.0) / 2.0)

    dx = 1.5 * (cell_flat_cm / math.sqrt(3.0))
    dy = cell_flat_cm
    margin = 0.6

    cols = int(length_cm / dx) + 2
    rows = int(width_cm / dy) + 2

    lines = hex_sketch.sketchCurves.sketchLines
    for col in range(-cols // 2, cols // 2 + 1):
        cx = col * dx
        y_shift = (dy / 2.0) if (col % 2 != 0) else 0.0
        for row in range(-rows // 2, rows // 2 + 1):
            cy = row * dy + y_shift
            if (
                abs(cx) + radius > length_cm / 2.0 - margin
                or abs(cy) + apothem > width_cm / 2.0 - margin
            ):
                continue
            pts = []
            for k in range(6):
                ang = math.radians(60.0 * k)
                pts.append(
                    adsk.core.Point3D.create(
                        cx + radius * math.cos(ang),
                        cy + radius * math.sin(ang),
                        0.0,
                    )
                )
            for k in range(6):
                lines.addByTwoPoints(pts[k], pts[(k + 1) % 6])

    if hex_sketch.profiles.count > 0:
        cut_profiles = adsk.core.ObjectCollection.create()
        for i in range(hex_sketch.profiles.count):
            cut_profiles.add(hex_sketch.profiles.item(i))
        cut_input = comp.features.extrudeFeatures.createInput(
            cut_profiles, adsk.fusion.FeatureOperations.CutFeatureOperation
        )
        cut_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(thickness_cm))
        comp.features.extrudeFeatures.add(cut_input)

    return occ


def _assign_appearance(app: "adsk.core.Application", occ: "adsk.fusion.Occurrence", keyword: str) -> None:
    try:
        lib = app.materialLibraries.itemByName("Fusion 360 Appearance Library")
        if not lib:
            return
        for idx in range(lib.appearances.count):
            appr = lib.appearances.item(idx)
            if keyword.lower() in appr.name.lower():
                occ.component.bRepBodies.item(0).appearance = appr
                return
    except Exception:
        pass


def _export_outputs(design: "adsk.fusion.Design", occurrences: list, export_dir: str) -> None:
    os.makedirs(export_dir, exist_ok=True)
    export_mgr = design.exportManager
    root = design.rootComponent

    # Full assembly STEP
    step_opts = export_mgr.createSTEPExportOptions(
        os.path.join(export_dir, "satellite_honeycomb_panel.step"), root
    )
    export_mgr.execute(step_opts)

    # Full assembly STL
    stl_all_opts = export_mgr.createSTLExportOptions(
        root, os.path.join(export_dir, "satellite_honeycomb_panel.stl")
    )
    stl_all_opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementMedium
    export_mgr.execute(stl_all_opts)

    # Individual component STLs for interactive Three.js viewer
    file_map = {
        "Bottom_Face_Sheet_6061_T6": "bottom_face_sheet.stl",
        "Honeycomb_Core_5052": "honeycomb_core.stl",
        "Top_Face_Sheet_6061_T6": "top_face_sheet.stl",
    }
    for occ in occurrences:
        fname = file_map.get(occ.component.name)
        if fname:
            comp_stl = export_mgr.createSTLExportOptions(
                occ, os.path.join(export_dir, fname)
            )
            comp_stl.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementMedium
            export_mgr.execute(comp_stl)


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox("Please open a Fusion 360 Design document before running.")
            return

        root = design.rootComponent
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType

        # Z coordinates centered around Z = 0
        z_bottom = -(CORE_THICKNESS_CM / 2.0 + FACE_THICKNESS_CM)
        z_core = -(CORE_THICKNESS_CM / 2.0)
        z_top = CORE_THICKNESS_CM / 2.0

        bottom_occ = _create_box_component(
            root, "Bottom_Face_Sheet_6061_T6",
            PANEL_LENGTH_CM, PANEL_WIDTH_CM, FACE_THICKNESS_CM, z_bottom
        )
        core_occ = _create_honeycomb_core_component(
            root, "Honeycomb_Core_5052",
            PANEL_LENGTH_CM, PANEL_WIDTH_CM, CORE_THICKNESS_CM,
            CELL_FLAT_CM, WALL_THICKNESS_CM, z_core
        )
        top_occ = _create_box_component(
            root, "Top_Face_Sheet_6061_T6",
            PANEL_LENGTH_CM, PANEL_WIDTH_CM, FACE_THICKNESS_CM, z_top
        )

        _assign_appearance(app, bottom_occ, "Aluminum - Satin")
        _assign_appearance(app, core_occ, "Aluminum - Anodized")
        _assign_appearance(app, top_occ, "Aluminum - Polished")

        # Export assembled STEP & STL files into ./exports beside this script
        export_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")
        _export_outputs(design, [bottom_occ, core_occ, top_occ], export_dir)

        # Optional: Create an Exploded view capture (demonstrates separation)
        # Comment/uncomment or toggle visibility in Fusion 360 Timeline/Named Views
        ui.messageBox(
            "Satellite Honeycomb Sandwich Panel created and exported!\n\n"
            f"Exports written to:\n{export_dir}\n\n"
            "Components:\n"
            "- Top_Face_Sheet_6061_T6 (300 x 200 x 1 mm)\n"
            "- Honeycomb_Core_5052 (300 x 200 x 13 mm)\n"
            "- Bottom_Face_Sheet_6061_T6 (300 x 200 x 1 mm)"
        )
    except Exception:
        if ui:
            ui.messageBox("Fusion 360 script failed:\n" + traceback.format_exc())
