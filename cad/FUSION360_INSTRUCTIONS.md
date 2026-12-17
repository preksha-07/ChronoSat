# Fusion 360 CAD Execution & Export Instructions

Because **Autodesk Fusion 360** is a standalone desktop CAD application, the project includes:
1. **`cad/fusion360_honeycomb_panel.py`** — Complete Fusion 360 Python API automation script.
2. **`cad/generate_panel_meshes.py`** — Pure-Python geometric generator that already produced the matching web-ready `.stl` files in `frontend/public/models/` and `.step`/`.stl` exports in `cad/exports/` so the 3D viewer works immediately out of the box.

---

## How to Run the Script Inside Autodesk Fusion 360

1. Launch **Autodesk Fusion 360** and open a new blank **Design** document.
2. Press **`Shift + S`** (or go to **Utilities → ADD-INS → Scripts and Add-Ins**).
3. In the **Scripts** tab, click the **`+` (Create / Link)** icon next to **My Scripts** and select the `cad/` directory of this repository (or create a script and paste `cad/fusion360_honeycomb_panel.py`).
4. Select `fusion360_honeycomb_panel` and click **Run**.
5. Fusion 360 will automatically:
   - Create three separate named components:
     - `Top_Face_Sheet_6061_T6` (`300 × 200 × 1 mm`)
     - `Honeycomb_Core_5052` (`300 × 200 × 13 mm` with hexagonal cells)
     - `Bottom_Face_Sheet_6061_T6` (`300 × 200 × 1 mm`)
   - Assign satin/anodized/polished aluminium appearances.
   - Export `satellite_honeycomb_panel.step`, `satellite_honeycomb_panel.stl`, `top_face_sheet.stl`, `honeycomb_core.stl`, and `bottom_face_sheet.stl` into `cad/exports/`.

---

## Using Fusion 360 Exports in the Web Application

To load your freshly exported Fusion 360 meshes into the React 3D viewer:
1. Copy `top_face_sheet.stl`, `honeycomb_core.stl`, and `bottom_face_sheet.stl` from `cad/exports/` into `frontend/public/models/`.
2. Refresh the browser on **Module 3 (CAD Model Viewer)** or **Module 6 (Digital Twin)**.
3. Note: Three.js cannot natively parse `.step` (ISO-10303-21) directly in the browser without a heavy WASM OpenCASCADE kernel; therefore `.step` is exported for CAD interoperability and `.stl` is used for fast interactive browser rendering.

## Creating an Exploded View Inside Fusion 360 (Optional)
1. Switch workspace from **Design** to **Animation** inside Fusion 360.
2. Select `Top_Face_Sheet_6061_T6` → **Transform Components** → move `+22 mm` along `+Z`.
3. Select `Bottom_Face_Sheet_6061_T6` → **Transform Components** → move `-22 mm` along `-Z`.
4. (Note: The web application's Module 3 CAD Viewer already includes an interactive **Exploded View** toggle and slider!)
