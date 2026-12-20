# Rebuilding the project

Tested on x86-64 Linux, Ubuntu 26.04.1, CPython 3.11.17, Blender 4.5.3 LTS via the official bpy runtime, Cycles CPU and OrcaSlicer 2.5.4. See [pinned Python dependencies](../requirements.txt). Commands assume the repository root and Bash. Regenerate in a fresh copy because scripts overwrite generated files. Never load untrusted pickle caches. All temporary data stays under the ignored .work directory.

## Source and controls

Open [the scene](../src/broly_armor.blend) in Blender. One unit represents one millimetre. X is positive toward the wearer's left, front is −Y, and Z is up from the nominal hem. The STL coordinates already represent mm. Matrices in the manifest multiply homogeneous column vectors. Raw bed transforms shift the minimum to zero. Blender's layout collection additionally centers the bounding box on a 256 mm bed. Orca positions each STL separately.

Collection 20 shows the 21 worn pieces without straps. Disable it before enabling 10 (continuous per-side masters), 30 (individual prints in assembly space including overlapping test pieces), or 50 (isolate only one plate ID). Toggle 00 for sizing and 40 for anchor centers and guide lines. The worn, split and bed copies share mesh data. The masters are independent editable mesh surfaces. Editing one master by hand does not propagate to engineering pieces. Save a separate copy before sculpting.

For a synchronized change, edit [form.json](../config/form.json), then the loft and control points in [build.py](../scripts/build.py) as needed. The developed chart uses an angular arc coordinate and an upward meridian that rolls over the shoulder. The surface function controls pec, serratus and back shaping. Inner and outer skins, separate badges, their holes and splices are sampled from that same chart. The cap has its own arched chart. The normal correction at Z205 keeps split faces planar. Recheck all hole positions, straps and the fixed upper stations after substantial changes. Neither the measurement template nor a change to one circumference automatically fits the shell.

## Commands

Use the matching [OrcaSlicer release](https://github.com/OrcaSlicer/OrcaSlicer/releases/tag/v2.5.4) and its [BBL source profiles](https://github.com/OrcaSlicer/OrcaSlicer/tree/74449c731fb5ebcbb13dd950aa2016feef83a76c/resources/profiles/BBL). Set ORCA to an executable which handles the CLI and BBL to the extracted BBL directory containing machine, filament and process JSON. The tested Linux AppImage was extracted with its runtime libraries on the search path, including WebKitGTK 4.1 and JavaScriptCoreGTK 4.1. The repository contains no slicer binaries, third-party profiles or machine code.

```bash
set -e
uv venv --python 3.11
source .venv/bin/activate
uv pip install -r requirements.txt
mkdir -p .work exports/stl/coupons exports/qa src renders
export OPENBLAS_NUM_THREADS=1
export ORCA=/path/to/orca-slicer
export BBL=/path/to/OrcaSlicer/resources/profiles/BBL
python scripts/scale.py
python scripts/slice.py exports/stl/coupons/CP-20.stl
python scripts/build.py
python scripts/check.py
python scripts/fit.py
python scripts/scene.py
python scripts/reopen.py
python scripts/diagram.py
python scripts/study.py
python scripts/slice.py
python scripts/plates.py
python scripts/validate.py
```

The build script exports triangular binary STLs with trimesh. The scene script uses the same geometry and its face colors, including unsplit masters and separate printable solids. The scale check uses Blender's STL writer. The study renders are local only. The slicer script flattens profile inheritance and produces one independent run per file. The plate analyzer checks the effective machine and print settings, job warnings, extrusion bounds, hash and layer continuity before adding estimates to both manifests. Inspect the console and each .work/plates/ID/log if a slice fails. The unsliced build manifest is preliminary until the plate analyzer finishes. Avoid using a prior report for new geometry. Review the images, fit and claims manually on each revision. Exact render noise and slicer estimates may vary.

Without Orca, rebuild geometry through the study step and keep it marked UNSLICED. The delivered manifest, reports and path sheets are specific to this revision. The final validation script is also usable on a clean download after installing dependencies. It reads the stored QA evidence and independently checks the downloaded STL files.
