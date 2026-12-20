# Fitting the provisional shell

**Stop before a full print.** Only the 48 in (1219.2 mm) chest circumference was supplied. Posture, tape placement, clothing and breathing phase are unknown. The wearer chose provisional sizing and deferred accessories. The front follows a single smooth sweep under each pec, with revised matching internal splices. The revised shape has no on-body approval.

## Working dimensions

The design inputs live in [form.json](../config/form.json). They are independent design assumptions in millimetres. The [measurement record](../config/measurements.json) keeps unknown values null. A future measurement must be translated into the form controls before rebuilding.

| Proxy station | Z above nominal hem | Width × depth | Ellipse perimeter |
|---|---:|---:|---:|
| Hem | 0 | 334 × 258 | 933.75 |
| Lower ribs | 135 | 376 × 300 | 1065.22 |
| Chest | 245 | 430 × 343 | 1218.07 |

The assumed chest ellipse is 1.13 mm short of the supplied circumference. Many shapes have that same perimeter. The other cross sections have no measured residual. The design assumes the underlayer is included. The idealized proxy is symmetric, with a capped upper taper, 154 mm neck cylinder and separate shoulder ellipsoids. Estimated acromion and deltoid breadths are 450 and 556. Shoulder top Z379, drop 32 over roughly 148 horizontal, armpit Z234, shell arm sill Z181. The crown rises to about Z413 before its lip. Front neckline center Z310 above the nominal hem, and about 263 above the raised arch. Back center at meridian station 375 is about Z372. The opening landmarks are provisional. The drop, armpit and breadth guides are checks for placement, not automatic fitting constraints.

The working envelope is **794 × 437 × 473 mm** including the caps. Allow extra space at doorways. The torso starts at a 14 mm radial allowance plus outward muscular shaping, then loses space at inner splices. Minimum static clearance is 10.43 mm on the assumed torso. A uniform +5 mm enlargement leaves 5.58 mm. At +10 mm only 0.73 mm remains. These tests do not establish inhalation room. Use thin removable pads at selected supports, never a blanket 10 mm lining. Reserve room for the actual underlayer, seams, webbing and breath.

A simplified left upper arm of radius 55 mm cleared at rest, forward and out. **The overhead probe hits the fixed cap.** The flexible suspension must be tested for lift. Remove caps for overhead activity and do not force the joint. The tests omit soft goods, shoulder rotation, dynamic loads, sitting and twist. See [assembly measurements](../exports/qa/assembly.json).

## Get measurements before resizing

Use a helper and take each value twice over the intended layers. Record method, left/right differences and uncertainty. Use a level tape without compression and two parallel straightedges for width and depth. Mark the intended hem above the pelt.

1. At the fullest chest measure relaxed and comfortably inhaled circumference, straight width and front-to-back depth. Repeat the cross section at lower ribs and hem. Record each vertical height from the hem.
2. Measure notch to front hem and C7 to rear hem vertically and along the surface. Record neck base width and circumference, bony shoulder span, outer deltoid breadth, shoulder slope run/drop and shoulder-to-armpit distance. Measure both upper arms and note comfortable forward and raised positions.
3. Transfer reliable station widths, depths and heights to the proxy section of the form. Compare perimeter residuals and inspect the upper stations in the build script. Correct front/back asymmetry, upper taper, openings, cap position and relief explicitly as needed. Regenerate everything. Changing only the measurement record leaves geometry unchanged.
4. Check the 20 mm cube, then CP-FIT on the wearer's left chest at Z237–255 with the straight center edge at the sternum. This is a short arc, so it cannot prove circumference. Mock up a complete adjustable band in card at each station and test padding before a full torso. Check in particular the amplified pec projection and underarm edges.
5. Dry-fit with a helper, first without caps. Breathe deeply, sit, turn and reach slowly. Add the pelt and caps last. Stop for pinching, restricted breathing, pressure at the throat or arms, loss of circulation, or difficulty opening the closures. Change the design before wearing it further.

## Deferred modules

Forearm cuffs require left/right upper and lower circumferences, width/depth profiles, lengths and hand breadth. Shin guards require top, middle and ankle profiles and circumferences, length, knee clearance and boot overlap. Removable toe shells require the actual shoe length and width, toe heights, curvature, flex point and desired coverage. These pieces, shoes, collar and textiles are outside this print list.
