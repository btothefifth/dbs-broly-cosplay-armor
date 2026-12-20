# Verification record

Provisional geometry, 20 December 2026. The test target was selected for planning. No physical printer, material spool, wearer or finished assembly was available for testing.

| Gate | Result | Evidence and boundary |
|---|---|---|
| Visual | PASS for design inspection | Compared the six same-scale orthographic views with all supplied sheets and photo angles. Distinct tapered upper and broad lower greens, high center chest, flared shoulder rims, pale arch and rear taper are present. Compared the revised front, three-quarter and side views with figure photos 07 and 09. The pec transitions into one broad lat contour above a smooth waist. No approval of this last revision is assumed. |
| Assembly | PASS for digital alignment | 21 solids, with eight conformal inner strips, three registered shields and two removable caps. FCL found contacts only at intended torso cuts. Maximum sampled mating-plane mismatch below 0.01 mm. Nominal 0.55 mm bonding allowance, nearest shell distances about 0.36–0.53 mm for inserts and strips. [Assembly report](../exports/qa/assembly.json) and [exploded key](../renders/exploded.png). |
| Wearability | PROVISIONAL | Front and rear remain independent. Four flank connections, two shoulder bridges and four cap ties have pass-through anchors. The revised side openings cleared the relaxed arm proxy. Hard edges require smoothing and padding. Buckle access, suspension, strength and release speed need a wearer test. |
| Fit | PROVISIONAL, overhead test FAIL with fixed cap | Nominal torso minimum 10.43 mm. Static arm at rest, forward and out cleared by 9.50, 11.37 and 52.27 mm. Overhead intersects SH-L. FCL's negative contact result is not a penetration-depth estimate. No simulated flexible motion or breathing data. [Fit guide](FIT.md). |
| File integrity | PASS | [Blender reopen](../exports/qa/blender.json) found six cameras and checked the transformed bounds of every print object. No file-backed images or linked libraries. Blender exported a 20 mm cube at 8,000 mm³, independently reloaded, then sliced to 100 layers. |
| Meshes | PASS | All 31 binary STLs independently parsed. Each has one connected closed solid, consistent winding, positive signed volume, no tiny faces below 1e-7 mm² and no self-intersections detected by libigl/CGAL. [Mesh log](../exports/qa/mesh.json). |
| Wall samples | PASS for this draft | Minimum sampled distances between skins in mm were 3.551 torso, 2.353 splice, 2.854 shield and 2.477 shoulder. Torso median 3.8. Groove and rounded lips vary intentionally. |
| P1S | PASS for provisional profile | 31 successful final single-part slices with empty warnings and clean CLI logs. Largest oriented dimension 225.383 mm, tallest 216.4. Sampled deposition endpoints including supports and brims stayed at least 10.73 mm from the bed perimeter and 6.59 mm from the excluded rectangle. [Per-plate results](../exports/qa/slices.json). |
| Practical printing | NOT RUN | Reviewed three path samples per plate and checked model-layer continuity. No physical adhesion, tolerances, bond tests, strength, paint, thermal or wear trials. |
| Documentation | PASS for file inventory | [Parts](../exports/part_manifest.csv), [hardware](BOM.md), [assembly](ASSEMBLY.md), [printing](PRINTING.md), [sources](REFERENCES.md) and [rebuild](REPRODUCING.md). |
| Distribution | Private repository | [Project](https://github.com/btothefifth/dbs-broly-cosplay-armor). The delivery message records the verified revision separately so this document need not contain its own commit ID. |

## Methods and remaining risks

The shape was inspected with and without its simple sizing forms using front, rear and side cameras. The arm test uses straight cylinders in four prescribed positions on the left. It cannot infer the actual arm trajectory. The expansion tests change proxy radii uniformly, without simulating lungs, straps or pads. Do not add 10 mm padding everywhere.

The assembly check uses triangle collision queries and nearest distances in the original assembled frame. Intended mating surfaces touch. The center and transverse cuts lie on shared planes. The seam test samples their vertices against the neighboring surface. Wall estimates sample each skin's vertices against opposite triangles in both directions. They exclude the connecting rims and are not a continuous minimum-thickness proof. The mesh check operates on the actual STL after coordinate welding. Small slicer details may differ from the CAD surface.

First-pass failures included the exclusion corner, an unsupported curved test coupon and a thin oblique splice zone. Corrected the bed yaw, enabled support and compensated the projected surface normals at the cut. An enlarged side opening removed static rest contact. BK-R-U uses normal support after a tree branch warning. FR-R-U cleared a similar warning at a 35° tree support threshold on the smooth flank revision. The release checks use the final STLs.

The deposition audit looks at positive XY extrusion endpoints after layer changes and before printer end macros. It does not simulate nozzle width, every intervening move, machine startup, gantry movement or curling. The three path samples per part are spot checks, not an exhaustive island analysis. The upper shell needs particular care at the crown bridges. Check the actual local layer preview before printing.
