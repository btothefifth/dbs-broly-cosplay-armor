# P1S print plan

**Provisional target.** Confirm the printer, nozzle, build surface and exact spool first. The [P1S Quick Start Guide, page 13](https://cdn1.bambulab.com/documentation/quick-start-2024-01-17/Quick-Start-P1S_en.pdf#page=13) lists 256 × 256 × 256 mm, a supplied 0.4 mm nozzle and 1.75 mm filament. The tested OrcaSlicer profile limits Z to 250 and reserves X0–18, Y0–28. The nominal cube alone would miss both details.

## Load and slice

1. Select **Bambu Lab P1S 0.4 nozzle**, Textured PEI Plate, **Bambu PETG HF** for that printer, and its default **0.20mm Standard @BBL X1C** process. The process name comes directly from the P1S machine profile. The configured machine remains P1S. Choose the actual manufacturer's matching filament preset if your spool differs and reslice before relying on estimates.
2. Import one [STL](../exports/stl) at a time in millimetres at 100%. Keep its supplied rotation, drop to bed and center it without auto-orienting. Compare dimensions and first-layer direction against the [manifest](../exports/part_manifest.csv) and path sheets below. Do not apply the manifest rotation again. No tested plate combines parts.
3. Use four walls, five top and five bottom layers, 15% sparse infill, prime tower off, arc fitting off. Use profile speeds, cooling, flow and temperatures. For supported rows use auto placement at 32° except for FR-R-U at 35°, allow support on the model and use a 5 mm outer brim. Keep the profile's other defaults. The thin walls can be mostly perimeter paths.
4. Use tree supports for FR-L-U, FR-R-U, BK-L-U and both SH parts. Use **normal supports for BK-R-U** and all other supported rows. Disable supports and brim only for CP-20, CP-PIN and CP-H2/H3/H4. The right upper front used 35° to clear a tree branch warning at 32°. A trial tree slice on BK-R-U reported a potentially lost branch, so its checked normal support is deliberately heavier.
5. Slice, check all warnings and preview the whole height including the plate exclusion, individual support feet, slots, peg tips, underside of the crown, underside of each pec-to-lat sweep and the cap groove. Check the first layer adheres before committing to any long print. Follow the actual plate and filament instructions for preparation, drying, release and ventilation. Reslice for any change in placement, brim, supports, nozzle, filament or version. No machine code is supplied.

The path drawings show actual bed, middle and upper layers. Navy is plastic, teal is support or brim, amber is overhang or bridge, and pink is the excluded region. [Sheet 1](../exports/qa/layers-1.png) · [2](../exports/qa/layers-2.png) · [3](../exports/qa/layers-3.png) · [4](../exports/qa/layers-4.png) · [5](../exports/qa/layers-5.png) · [6](../exports/qa/layers-6.png)

## Order and checkpoints

| Stage | Files and checks |
|---|---|
| 1. Scale | Print CP-20 and measure all axes against 20 mm. Check the printer and process if substantially off. |
| 2. Registration | CP-PIN has a tapered 9.4 mm root. Try CP-H2, CP-H3, CP-H4 with one, two and three edge scallops respectively. Their nominal developed clearances are 0.20, 0.30 and 0.40 mm per side. The current design uses 0.30. Repeat after finishing. These flat tests screen printer error. The curved shells still need a dry fit. |
| 3. Fit | Use CP-FIT on the left front chest. Prove circumference and motion with the [fit procedure](FIT.md). Test CP-WEB with a real strap and flex the rounded slot by hand. |
| 4. Seam | Bring CP-SEAM-A and B together along their flat bed edges with the sculpted surfaces aligned. Bed CP-SPLICE behind the seam. Test sanding, cure, bond and flex. Stop if the layers separate. |
| 5. Shell | Print one lower and corresponding upper first. The Z205 mating cut lies on the bed, so lower parts run upside down. Trim any first-layer flare. Finish the eight sections and their eight matching J strips only after checking that pair. The J pieces print along their long dimension on edge. |
| 6. Details | IN-F and IN-BD rise from their lower edges. IN-BU starts broad edge down. Clear contact support around the bosses. Both caps stand on their inboard open arch, growing outward. Check tie slot layer strength, remove accessible support from inside the arch and round contact edges. |

CP-FIT, CP-SPLICE, IN-BU and some curved splices begin on support at Z0.4. Several others have only a narrow first contact. Retain their support and brim. Tall caps and shields can wobble. Watch for lifting and stop on loose support. Keep seams toward the interior when practical, then recheck any changed settings. There is no closed support chamber, but real removal and finish still require trials.

## Slicer estimates

| One file per plate | Plates | PETG including support | Machine hours |
|---|---:|---:|---:|
| Wearable set | 21 | 3,213 g | 72.22 |
| Test set | 10 | 91 g | 4.82 |
| All | 31 | 3,303 g | 77.03 |

Totals sum [OrcaSlicer statistics](../exports/part_manifest.json) including each plate's preparation. Each total is rounded separately. About 353 g is support overall. BK-R-U alone uses about 168 g of support. These numbers exclude failures, finishing, purchased hardware and changes to the process. They are neither measured consumption nor finished garment weight.
