# Inspection camera bracket (MC-01, Rev A)

![Render](MC-01-CAD-Render-Rev-A.png)

A one-piece bench fixture that holds an inspection camera, designed from my own concept spec and built as editable CAD in FreeCAD.

**What's here**
| File | What it is |
|---|---|
| `MC-01-Bracket-Rev-A.FCStd` | Editable FreeCAD model |
| `MC-01-Bracket-Rev-A.step` | Neutral STEP export |
| `MC-01-Technical-Drawing-Rev-A.pdf` | Dimensioned drawing |
| `MC-01-Verification-Rev-A.csv` | 55 dimension checks, model and STEP against the drawing |
| `MC-01-First-Article-Inspection-Rev-A.pdf` | Inspection sheet for the first printed part |

**Result**
- All 55 callouts match the drawing in the native model and in the re-imported STEP, within ±0.005 mm.
- Print setup is defined on the inspection sheet: PLA, 0.20 mm layers, rear face down with supports. The physical part band is ±0.30 mm.

**Not done yet**
- The part hasn't been printed and measured, so the inspection sheet is still blank. The camera fit is simulated.

**Design notes**
- Ø30 mm camera port with a Ø38.4 mm pilot seat, four M3 mounting holes, two M6 adjustment slots, cable relief and side gussets.
- The STEP was re-imported and re-measured to confirm nothing changed on export.

**Tools:** FreeCAD 26.3, Blender for the render. AI agents helped script the model and the checks. I set the design intent and reviewed the results.
