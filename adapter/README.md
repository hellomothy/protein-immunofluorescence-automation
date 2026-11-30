# Two-motor synchronized tray mechanism — V5 printed-fit and captive-retainer revision

This is a new design, not a repositioning of the original STL files. Use the V5 files together; do not mix V3/V4 parts with them. Units are millimetres. The original project has not been changed. This active V5 package has been updated in place for six F686ZZ/F686-2Z pivot bearings, removable tray gears, 5.75 mm journals throughout, a detachable base sensor stand, captive-nut tray-gear retainers and a strengthened frame bridge. A copy of the earlier package is in `../backups/two_motor_trays_v5_before_bearing_change.zip`.

## Status and intended use

This package is an engineering prototype for assembly and motion testing. The animation shows ideal rigid-body motion, not a physical test. Its playback speed is illustrative, not a motor speed recommendation. Do not begin with liquid-filled plates or unattended operation. Actual motor variants, printed fits, backlash, wiring clearance and loaded performance must be checked on the bench. There are no dedicated mechanical travel stops in this revision; use manual motion first and verified software limits before powered testing.

The design uses exactly two 28BYJ-48 motors and two Adafruit AS5600 boards. The trays move together; they cannot receive independent pitch or roll commands. Sensor 2 measures only one tray's roll. It cannot detect a loose gear or broken connection on the other tray.

## Files

- `motion_viewer.html`: self-contained interactive 3D model. Open in a browser, move the pitch/roll sliders, play the cycle or hide the tray floors. Keep the diagram and README alongside it for the linked content.
- `tilt_demo.gif`: animated ideal-motion preview, viewable without the interactive viewer.
- `assembly.png`: view from the exported meshes.
- `mechanism_diagram.svg`: functional diagram; scalable and printable.
- `STL/base.stl`: print one.
- `STL/sensor_stand.stl`: print one detachable pitch-sensor bracket. Install after the frame; one screw and a locating pin secure its foot.
- `STL/frame.stl`: print one common pitch frame, including the pitch sector gear and motor/sensor mounts.
- `STL/tray_A.stl` and `STL/tray_B.stl`: print one of each. These are now identical tray bodies with free gear-side shaft ends. The separate gears establish the different tooth phases.
- `STL/tray_gear_A.stl` and `STL/tray_gear_B.stl`: print one of each. One dot on the outward face identifies A; two dots identify B. These keyed gears are fitted after the bearings. Do not interchange them.
- `print_feedback_details.svg`: captive-nut gear retention, detachable stand and flush motor screw diagram.
- `assembly_details.png`: labels for the retained posts and magnets.
- `STL/pinion.stl`: print two identical motor pinions.
- `STL/fit_coupon.stl`: optional F686 / 608RS / R8-2RS / 685 comparison coupon with journals, magnet pocket and motor-socket test; not an assembly component. Print one pinion as the motor-shaft fit test.
- `plate_adapter.scad` and `gear_profiles.scad`: editable source. Keep together. Set `part` to an STL name without the extension to regenerate it. `pitch` and `roll` control the assembled preview.
- `plate_shaker.mp4` and `plate_tilter.mp4`: mp4 files with live demonstration of the adapter plate shaking and tilting capabilities.

There are nine functional printed pieces, plus the optional coupon. Bearings, bolts, washers, magnets and electronics are additional components.

## Size and motion

- Stationary base: 127.8 × 85.5 mm, with a 4 mm floor.
- Each tray: 127.8 × 42.75 mm. Tray center spacing: 44.25 mm, leaving a nominal 1.5 mm gap when level. The pair occupies 87 mm across when level, so it overhangs the base.
- Pivot height: 36 mm above the bottom of the base.
- Tray floor underside: 22 mm above its roll axis; floor thickness 4 mm.
- Holder inside diameter: 40.4 mm, outside diameter 42.4 mm, height 7.5 mm. Designed around nominal Ø40 mm plates, approximately 6–7 mm high. Measure the actual rim before printing all trays.
- Level overall height: approximately 69.5 mm. Maximum tilted envelope is larger; allow about 90 mm height and additional lateral clearance. The carrier's surrounding obstructions have not been modeled.
- Target range: ±15° pitch and ±15° roll, including combined commands. Initial powered testing must use smaller angles.

Each plate rests on a continuous 4 mm tray floor. Finger openings are in the retaining walls, with 1.5 mm of wall remaining above the floor at each opening. These are locating rings, not positive plate clamps. Check plate retention and spill behavior at tilt.

## How it works

The pitch axis runs through both tray centers. A single printed frame pivots on two F686ZZ bearings fixed to the base. The fixed motor drives a 12-tooth pinion against a 48-tooth-equivalent sector gear integrated into the frame. The unused top of that gear is removed to clear the trays at roll extremes.

Each tray rolls in two F686ZZ bearings carried by the frame. A second motor rides on the frame. Its 12-tooth pinion meshes with both 48-tooth removable tray gears. Both trays therefore roll in the same direction at the same nominal angle. Neither axis requires springs, cams, ball joints or connecting rods.

Both external gear stages provide 4:1 reduction. A ±15° output excursion requires approximately ∓60° motor-output-shaft excursion, with signs depending on mounting and zero calibration. This is the geared motor's external shaft, not its internal rotor. Calibrate direction experimentally before enabling feedback.

For local tray coordinates x and y measured from its center, the ideal height of the upper floor is:

`z = 36 - x*sin(pitch) + (y*sin(roll) + 26*cos(roll))*cos(pitch)`

The center separation lies along the pitch axis, so it does not appear in this expression. Corresponding tray corners have exactly matching ideal Z. Real equality is limited by gear play, bearing clearance, frame flexibility and print accuracy.

## Hardware bill of materials

- 2 identical 5 V 28BYJ-48 motors, with compatible drivers and power supply.
- 2 Adafruit AS5600 breakout boards, product 6357.
- 2 diametrically magnetized magnets, nominal Ø5 × 2.5 mm. Axially magnetized discs are unsuitable for this angle-reading arrangement.
- 6 × F686ZZ/F686-2Z bearings, 6 × 13 × 5 mm, with nominal Ø15 × 1.1 mm flange: two for pitch and four for tray roll.
- 2 × 685 bearings, 5 × 11 × 3 mm, supporting the two motor output shafts near the pinions. The thin bearing is intentional; the F686, 608RS and R8-2RS bearings do not fit these positions without further redesign.
- Fasteners: use the location-specific list below. Do not use M3 × 10 screws on either motor mount.

### Exact fastener locations

Lengths are measured under the head, except countersunk screws, whose stated length includes the head. All M3 threads are M3 × 0.5; M2 threads are M2 × 0.4. Use standard M3 hex nuts, 5.5 mm across flats and nominally 2.4 mm thick; oversized locknuts do not fit the pockets. Button heads must fit within Ø6 × 1.8 mm. Counts include both trays and motors.

- **Base motor ears — 2 × M3 × 6 mm, 90° countersunk socket screws, ISO 10642**, plus two M3 nuts. Insert from the gear side (−Y), point toward +Y; nuts behind the motor ears. No washers. The printed pads are 2 mm thick, the modeled ears 1.6 mm, and the nuts 2.4 mm. Heads sit flush in Ø6.9 mm countersinks.
- **Frame motor ears — 2 × M3 × 6 mm, same countersunk screws**, plus two M3 nuts. Insert from the gear side (+X), point toward −X; nuts behind the ears. No washers. A protruding button or socket-cap head can strike a tray-gear retainer here; use the specified flush head. Confirm full nut engagement with your motor's actual ear thickness.
- **Tray gear A and B — 2 × M3 × 20 mm button-head screws**, two M3 plain hex nuts, and two washers **3.2 mm ID × 9 mm OD × 0.5 mm thick**. Insert each nut sideways into its tray's gear-side hanger slot, centered at X=49.9 mm. Insert the screw from the outward gear face (−X), toward +X. No tapping. The washer covers the keyed opening and clamps the gear to its shaft shoulder. Nominal nut engagement is 2.4 mm, with about 0.4 mm of screw tip beyond the nut inside the blind clearance bore. Use a screw with a reusable nylon locking patch if vibration loosening occurs; do not apply unverified liquid threadlocker to printed plastic. Add a witness mark and inspect before each run.
- **Detachable base sensor stand — 1 × M3 × 8 mm button-head screw**, one M3 plain nut in the top hex pocket. Insert upward from the base underside (+Z), with its head inside the bottom recess. No washers. Seat the nut before installing the stand. The integral Ø3 mm locating pin enters the matching blind base hole and prevents rotation. Head recess depth is 2 mm, leaving the base bottom flat with the specified head.
- **Two base F686 keepers — 2 × M3 × 25 mm button-head screws**, two M3 nuts. Insert across each cradle from −X toward +X. No washers. Tighten only enough to retain the bearing without squeezing the cradle.
- **Four frame F686 keepers — 4 × M3 × 25 mm button-head screws**, four M3 nuts. Insert across each cradle from −Y toward +Y. No washers. Each keeper spans the 20.5 mm cradle, leaving 4.5 mm for its nut and exposed thread.
- **Pitch AS5600 board — 4 × M2 × 6 mm pan-head screws**, four M2 nuts, no washers. Insert from the PCB/chip side (−Y) toward +Y, nuts behind the bracket. Use heads no larger than Ø4 × 1.6 mm and nuts no larger than 4.1 mm across corners × 1.6 mm thick. Check that heads do not cover components or copper pads.
- **Roll AS5600 board — 4 × M2 × 6 mm pan-head screws**, four matching M2 nuts, no washers. Insert from the PCB/chip side (+X) toward −X, nuts behind the bracket. Same head limits.
- **Base pinion catch washer — 1 × M3 × 4 mm button-head screw**, one washer **3.2 mm ID × 10 mm OD × 0.5 mm**. Insert from +Y toward −Y into the Ø2.7 mm printed pilot; gently tap M3 first. The 3 mm boss provides about 3 mm thread engagement; the tip may project 0.5 mm behind it.
- **Frame pinion catch washer — 1 × M3 × 5 mm button-head screw**, one identical washer. Insert from −X toward +X into the tapped Ø2.7 mm pilot; about 4.5 mm engagement in the 5 mm boss. These light-duty printed threads only hold catch washers; tighten gently and replace the part if a thread strips.

The motor-head envelope is based on the manufacturer's ISO 10642 dimensions (M3 maximum head diameter 6.72 mm and height 1.86 mm): https://eshop.boellhoff.de/out/media/pdf/ISO_10642_Stahl_10.9___en.pdf . Countersink mouths include nominal print clearance. Verify flush seating before fitting gears.

- Thin 6 mm-bore precision shims as required to control tray axial play. Their outside diameter must contact only the inner ring (nominal shoulder diameter 7.2–7.3 mm); ordinary wide M6 washers can rub the shields and must not be used as substitutes.
- Suitable magnet adhesive, flexible wiring, strain relief and controller.

The electronics can be mounted outside the carrier. Both sensors use I2C address 0x36: use two separate I2C buses, an I2C multiplexer, or independently read their analog/PWM outputs. Do not put both directly on the same I2C bus without address isolation.

## Fit assumptions — measure these first

The motor envelope assumes a Ø28 mm body, 20 mm body length, 35 mm ear-hole spacing, output axis offset approximately 8 mm from body center, approximately 1.5 mm front nose projection and 10 mm exposed shaft beyond that nose. The motor envelope assumes a nominal Ø5 mm double-flat shaft with 3 mm across the flats. The revised printed pinion socket is adjusted following your fit tests: Ø5.35 mm round envelope and 3.35 mm across flats, each 0.2 mm larger than the original socket. Motors sold as 28BYJ-48 vary. Verify these dimensions and the cable/connector exit before committing to the full print.

Nominal printed fits are: F686 body seats Ø13.2 mm, with Ø15.2 mm flange recesses 1.3 mm deep within the total 5.2 mm axial seat; 685 seats Ø11.1 mm in a 3.8 mm through bore; all six F686 journals Ø5.75 mm, and inner-ring shoulder faces Ø7.2 mm; pinion socket Ø5.35 mm / 3.35 mm across flats; magnet pocket Ø5.2 mm; M3 clearance Ø3.5 mm; M2 clearance Ø2.4 mm; guard tapping pilots Ø2.7 mm. These are starting values, not universal printer compensation. Never force a bearing onto a brittle journal.

The official Adafruit board outline used is 25.4 × 17.78 mm with a 20.32 × 12.7 mm hole pattern. Board thickness and chip/connector heights are nominal envelopes. Sensor mounts orient the long board dimension vertically. Actual cable plugs, mounting screw heads and complete electronics component envelopes have not been certified clear throughout travel.

The pitch magnet fits the frame's axial pocket; the roll magnet bonds concentrically to the exposed passive journal end of Tray A. Target chip-face-to-magnet-face spacing is approximately 2 mm. Verify the actual sensor's magnetic-field status at both extremes before closing the loop. Use shims to adjust the gap and confirm that adhesive does not rub a stationary surface.

## Bearing selection and revised files

The linked product is identified as F686/F686ZZ/F686-2Z, 6 × 13 × 5 mm. The supplier page did not expose a readable flange drawing during this review. The design uses a **15 mm flange diameter and 1.1 mm flange thickness**, consistent with the referenced EZO F686HZZ dimensions. These flange dimensions are a stated assumption for your supplier's lot, not a supplier-specific measurement. Verify the F686 coupon before printing the full mechanism. The 5 mm total bearing width includes the flange; do not add 1.1 mm to it.

Six of these bearings are needed: two pitch pivots and four tray-roll pivots. The two **685, 5 × 11 × 3 mm**, motor bearings remain required and are not replaced by any of the listed stock bearings. The motor shafts remain 5 mm; the F686 bore is 6 mm and its width is larger. Replacing the motor bearings too would require shaft adapters and changes to the motor/gear spacing.

The latest print-feedback correction replaces `base.stl`, `frame.stl`, `tray_A.stl`, `tray_B.stl` and `fit_coupon.stl`, and adds `sensor_stand.stl` in the same directory. The existing tray gears and 5.35 / 3.35 mm motor pinions are unchanged and reusable. Reprint both tray bodies to use the new captive-nut retainers. The preceding complete package is saved as `../backups/before_print_feedback.zip`.

The frame pitch-magnet pocket was also partly covered by its support stem. The stem now ends flush with the pocket face, leaving the opening clear, and the nominal back wall is increased from 0.4 to 1.4 mm.

The earlier integral tray gears trapped the gear-side bearings between the gear and hanger; its assembly instructions were incorrect. The new separate gear resolves that obstruction. Slide the bearing onto the unobstructed shaft first, then install the keyed gear and its retaining screw. The external gear profiles, tooth phases, pivot centers, tray dimensions and motor positions remain the same. The removable gear socket is Ø5.95 mm / 4.95 mm across flats; the tray key is Ø5.75 mm / 4.75 mm across flats. The round-shaft transition locates the gear axially. Test this new keyed fit without forcing it.

Tray journal diameter is reduced from 5.95 to **5.75 mm** (0.10 mm less material per side). The frame pitch journals now also use 5.75 mm. Both J6 and JT coupon pins use this same diameter. The Ø5.95 mm keyed gear socket is intentionally larger; it is not a bearing journal.

The non-sensor frame bridge now has 10 mm wide webs instead of 4 mm. Its upper crossbar is 6 mm thick instead of 4 mm, with its lower face kept at the original height to preserve motor clearance. Both tray hangers increase from 4 × 10 mm to 6 × 14 mm sections, with a tapered root at the driven journal. These changes improve the load path and printing robustness but still require correctly oriented supports and a physical strength test. There are now nine functional prints: base, sensor stand, frame, two tray bodies, two tray gears and two motor pinions.

R8-2RS (12.7 × 28.575 × 7.938 mm) and 608RS (8 × 22 × 7 mm) appear only on the test coupon; they are **not used in this mechanism revision**. They require larger seats and journals than the selected F686.

## Refined pinion socket

The original socket was 5.15 mm in round diameter and 3.15 mm across flats. The +1 mm trial was too loose. The current socket is **5.35 mm round diameter and 3.35 mm across flats**: only **0.2 mm larger overall than the original**, or 0.1 mm per side, and 0.8 mm smaller overall than the loose trial. The external gear profile, gear center distance and motor-bearing seats are unchanged. The MTR coupon socket matches this refined pinion.

This is a small fit adjustment based on your feedback, not a measured shaft-specific fit. Minimum nominal radial tooth-root wall is approximately 1.13 mm. Print one pinion first using the same orientation and settings as before; confirm that it slides onto the shaft without forcing and transmits torque without perceptible slipping. The gear-only backlash estimate does not include shaft/socket play. The end-guard washer provides axial retention, not torque transmission.

## Using the expanded fit coupon

The four labeled rows test R8-2RS, 608RS, F686 and 685. Each row has three seats, marked **+0**, **+0.1** and **+0.2**. These numbers are total diametral clearance in millimetres, not radial clearance. For example, the F686 +0.2 seat has a 13.2 mm body bore and a 15.2 mm flange recess. The production F686 seats use +0.2; the production 685 seats use +0.1.

All seats have nominal bearing width plus 0.2 mm depth. F686 seats include a 1.3 mm deep flange recess within that total depth. The underside openings let you push a bearing out by its outer ring; do not hammer a bearing or press through the balls. Try the loosest seat first. If +0.2 is still tight, adjust the design for your printer rather than forcing the bearing into the smaller holes.

- **J6:** 5.75 mm journal for the frame pitch pivots in the 6 mm F686 bore.
- **JT:** 5.75 mm journal for the revised tray pivots in the 6 mm F686 bore. Use this to check the smaller tray-journal fit.
- **MAG:** Ø5.2 mm pocket for the nominal Ø5 × 2.5 mm magnet.
- **MTR:** Ø5.35 mm double-flat socket, 3.35 mm across flats, for a quick motor-shaft fit check.

The R8 and 608 rows test their outside seats and widths; no 12.7 or 8 mm shaft journals are included because those bearings are not selected for the assembly. Record the seat label that fits each actual bearing, and check that the F686 flange sits below the top of its recess. A successful coupon fit does not establish strength, concentricity or final horizontal-seat accuracy.

## Printing

Start with the coupon and one pinion. Use the same material and settings intended for the final parts. Check the selected F686 and 685 bearing seats, both J6 and JT journal tests and the actual motor shaft socket. Adjust the editable source for your printer, then regenerate matching files.

A reasonable prototype starting point is PETG, a 0.4 mm nozzle, 0.16–0.20 mm layers, five walls, six top/bottom layers and 40–50% infill. Use locally solid regions around journals, gear hubs, bearing cradles and motor mounts. These are proposed settings, not tested strength specifications. PLA may be useful for a fit sample, but loaded creep, motor heat and chemical exposure require material evaluation.

- Sensor stand: orient its PCB mounting faces toward the bed, with supports beneath the offset rails, leg and foot as needed. Keep the nut slots and PCB contact faces clean.
- Base: bottom flat on the bed. Inspect supports around horizontal holes; keep support scars out of bearing seats.
- Pinions: gear faces flat, with their shaft axis vertical. Print slowly enough to resolve module-0.8 teeth. In the supplied assembly coordinates the shaft axis is X, so rotate 90° around Y and place on the bed.
- Frame: the non-sensor bridge is wider and its crossbar thicker, but its raised underside still needs supports. Do not print that long span unsupported. Orient on a broad stable side and use supported interfaces under the bridge and bearing-arm transitions; inspect the sliced layers before printing. The irregular frame is not a support-free print.
- Trays: the gears are now separate, so they no longer dictate the tray print orientation. Print each body on a long side with supports beneath the horizontal journals and hanger roots, or choose a supported orientation that keeps the journal load path out of weak layer interfaces. Use solid regions around the hanger roots and shaft. Remove supports gently; do not lever against the journals.
- Removable tray gears: put the broad outward face on the bed, with the small bearing shoulder pointing upward. The shaft axis is X in the STL, so rotate to put it vertically in the slicer. These gears can be printed without the tray and without supports inside the keyed bore. One face-dot is A, two dots are B.
- Coupon: place its flat base on the bed. The 124 × 124 mm coupon needs no supports. Its bearing bores are vertical; the production seats are horizontal, so this is a dimensional screening test rather than an exact reproduction of production printing conditions. Print one actual pinion to confirm its shaft fit.

STLs preserve design/assembly coordinates and are not automatically arranged on a print bed. Use the slicer's place-on-face function and confirm units are millimetres. Do not scale a part to adjust one fit: that changes gear center distances and hole spacing.

Remove supports carefully. Deburr gear flanks and bore edges without changing tooth shape. Use drills/reamers gently by hand for cleanup; do not enlarge journals or seats indiscriminately. Inspect each journal for layer cracks and each keeper bridge for sound material. Avoid lubricant or debris contaminating the plates.

## Assembly sequence

1. Confirm the coupon fits, both pinions fit the actual shafts, and the two motor variants match. Check that each pinion can engage its full gear face while leaving room for the 3 mm bearing.
2. Fit the fixed pitch motor to the base with its output pointing toward the pitch pinion position. Fit the 685 bearing onto the shaft, then the pinion. The front of the motor body is at Y=50 mm in the source; the pinion is centered at Y=41.7 mm. Do not press through the motor gearbox.
3. Fit the roll motor, its 685 bearing and the other pinion to the common frame. The motor body is on the left; its output points toward increasing X. The pinion is centered at X=35 mm.
4. The two 685 bearings use closed seats, with no crossbolts above them. Tune these seats for a secure fit; if loose, use a compatible bearing-retaining adhesive on the outer race only, or revise the seat diameter. Keep adhesive out of the bearing and test removal on a coupon first. Install the specified large-washer end guards with 2.0 mm nominal axial clearance from the pinion faces (the button heads then remain 0.2 mm outside the gear-face plane). The washers overlap only the pinion rim and must never rub during rotation. Check their clearance by hand through the full gear cycle.
5. Leave the separate base sensor stand and both pitch-sensor parts off while lowering the frame. Slide two F686ZZ bearings onto the pitch frame's front and rear journals. Lower the frame into the base's open cradles while engaging the pitch gear and pinion. Orient both pitch-bearing flanges toward increasing Y (toward the rear of the base): the front flange faces inward and the rear flange faces outward. Insert the two keeper bolts. Confirm free rotation and approximately 0.6 mm total nominal axial clearance before shimming. Then lower the sensor stand vertically onto the base, align its locating pin, seat its M3 nut and secure it from below with the listed M3 × 8 screw. Install the board after the stand. Keep the trays off until this step is complete.
6. Slide a plain M3 nut into the side slot in each gear-side tray hanger and align it with the axial Ø3.5 mm clearance hole. A temporary screw can hold the nut while assembling; remove that screw to fit the gear. Do not tap the tray shaft. Slip one F686 onto the free keyed shaft end from the gear side and the other onto the passive shaft from its free end. All four flanges face increasing X, toward the right-hand end of the trays. Do this while the tray is outside the frame, so both shaft ends are accessible.
7. Fit gear A to Tray A and gear B to Tray B. Align the double flats, slide the gear on until its small shoulder reaches the round-shaft transition, and retain it with an M3 × 20 mm button-head screw and an approximately Ø9 × 0.5 mm washer. The key transmits torque; the screw threads into the captive metal nut and clamps the gear axially. The washer is a positive pull-off stop even if the shaft fit relaxes. It is effective only while the screw remains installed and tight; inspect its witness mark and stop if loose. Tighten lightly by hand, not with a power driver. The shaft tip is recessed about 0.3 mm behind the outward gear face so the washer clamps the gear. If the socket is tight, clean or adjust it; do not force it onto the thin shaft. Lower each bearing-equipped tray into the frame cradles, engage the central pinion with both gears while holding both tray floors level, and insert the four keeper bolts. Check free movement, slight axial clearance and no gear looseness on reversal. The bearing shoulders retain the nominal 0.8 mm total unshimmed axial allowance. Do not shim against bearing shields.
8. Bond the pitch magnet into the round pocket on the moving frame (not into a pinion or screw hole). Bond the roll magnet concentrically onto the free, flat end of Tray A's passive journal, after its bearing is installed. See the labeled magnet diagram below. Keep adhesive off bearings. Mount the pitch sensor on the stationary base and the roll sensor on the moving frame, with the sensing chip facing the magnet. Adjust their gaps and route flexible cables away from gears and travel paths.
9. With power off, manually sweep pitch and roll separately and together. Check gear engagement, keeper clearance, screw heads, wires, plate rims and surrounding carrier features. Any contact, gear lift or binding must be resolved before motor testing.
10. Establish a level reference, read both sensors and confirm direction. Start with ±3° at low speed, then ±5°, ±10° and finally the required ±15°. Add dummy weights gradually up to the intended approximately 10 oz per tray. Measure corresponding corner heights on both trays at every specified pose and after direction reversal.

## What the small posts and round features do

See `assembly_details.png`. These features are retained because they have a function:

1. **Base pinion-guard post** — the small upright near the fixed motor's pinion, centered at X=96.9, Y=34.7 mm. Its M3 pilot holds a large washer just beyond the pinion face, preventing the pinion sliding off the motor shaft. It is not a magnet mount.
2. **Frame pinion-guard post** — the small post between the moving motor and the large pitch gear, centered at X=43.0, Y=43.5 mm. It provides the same axial retention for the moving motor's pinion. It is not a bearing seat or magnet pocket.
3. **Frame pitch-magnet boss** — the round pocket centered at X=63.9, Y=20.75 mm, on the pitch axis. This is the rotating magnet mount facing the base-mounted pitch sensor.
4. **Tray A passive journal end** — the flat end at X=103 mm, opposite its removable gear. This is the rotating roll-magnet mounting face, facing the sensor carried by the frame.

The base's three motor-related supports are two mounting-ear posts plus the closed 685 shaft-bearing support. The removable sensor stand holds the pitch AS5600 board; the magnet remains on the moving frame, not on this stand. Do not remove the pinion-guard posts unless you provide another tested method of axial pinion retention; the sensor hardware does not perform that role.

The pinion catch washers now sit 9 mm radially from each pinion axis, giving 1.6 mm nominal overlap with the tooth-tip circle. They are end stops, not thrust bearings. Their 2.0 mm axial gap avoids screw-head contact and leaves at least 4 mm of nominal 6 mm gear-face overlap if a pinion walks outward to its stop. This permits axial movement; it does not clamp the pinion. If your pinion walks during reversals, stop and correct the shaft fit before loaded operation. Do not replace these washers with larger or thicker ones without checking motion.

## Exactly where the magnets attach

Use two nominal **Ø5 × 2.5 mm diametrically magnetized magnets**, one per sensor. See `magnet_locations.svg`. There are no magnets on the motor shafts or inside either small pinion.

- **Pitch magnet:** glue into the Ø5.2 × 2.7 mm pocket in the moving frame's round boss. The pocket opens toward increasing Y, toward the sensing chip on the fixed base-mounted board. The magnet rotates with the whole frame. Target magnet front face is approximately Y=22.0 mm; the modeled chip front face is Y=23.75 mm, giving about **1.75 mm gap** before actual adhesive/board variations.
- **Roll magnet:** after sliding on the bearing, glue onto the **flat free end of Tray A's passive journal**, the end opposite its removable gear. This face is X=103 mm and points toward decreasing X. Center the Ø5 mm magnet on the Ø5.75 mm shaft end; it is a flat glue pad, not a recessed socket. The magnet projects toward the frame-mounted roll sensor: modeled magnet front X=100.5 mm and chip front X=98.5 mm, giving about **2 mm gap**. Tray B has the same body geometry but gets no magnet or additional sensor.

Use a small amount of an adhesive compatible with your printed material and magnet coating. Keep adhesive away from bearings, let it cure fully, and verify concentric rotation and the sensor's magnetic-field status through travel. Shim the sensor board if needed. The listed gaps are design dimensions, not a substitute for checking the actual board and magnet.

## Load and control limits

Ten ounces is about 283 g per tray. Treat that as payload in addition to the printed tray, unless you measure otherwise. Keep the plates distributed evenly; a substantially uneven load can demand more torque than the estimate.

The referenced motor sheet gives in-traction torque greater than 34.3 mN·m at 120 Hz. A 4:1 external reduction at an assumed 75% efficiency gives about 103 mN·m as a preliminary output estimate. This is not measured continuous or dynamic performance. A symmetric pair of 283 g payloads with a center of mass about 29 mm above the axes produces approximately 42 mN·m of gravity torque at 15°, before printed parts, the moving motor, friction, acceleration and unbalanced contents are included. The off-center moving motor adds pitch torque. Bench testing is necessary; do not infer a guaranteed load rating from this calculation.

Nominal gear backlash is 0.12 mm per mesh. The two roll outputs can therefore differ by roughly 0.72° in an unfavorable reversal condition before compliance and printer errors. This corresponds to roughly 0.27–0.35 mm corner-height difference near the intended range. This is an estimate, not a measured tolerance. If matching is required more tightly, test and refine the mesh; two sensors cannot independently correct both tray outputs.

Use output-sensor feedback, slow acceleration and software travel limits. Stop on implausible sensor readings or a stalled output. The AS5600 measures a full turn; unwrap angle readings around the chosen level zero. Do not confuse ±60° motor travel with ±15° tray travel. Control firmware is not included in this package.

## Validation scope

See the generated validation summary for the final exported meshes. Closed-mesh checks establish STL integrity, not print strength. Collision searches use sampled interior points at discrete commanded poses; they are not a continuous swept-volume proof. Small contacts can escape sampling. Motor screw heads and nuts, tray-retainer screws/nuts, stand heads/nuts and pinion-guard heads are included in the latest sampled clearance checks. Keeper and sensor heads/nuts are also modeled. Cable bends, adhesives, real bearing tolerances and some board details remain incompletely modeled. No physical assembly, endurance, chemical compatibility, stiffness or loaded motor test has been performed.

The mechanism can achieve matched pitch/roll in ideal kinematics with two motors and two sensors. Fabrication release still depends on the prototype assembly and load checks above.

## References

- User-supplied F686 listing: https://www.alibaba.com/product-detail/F686-F686zz-F686-2z-6x13x5-6mm_60687463573.html
- Reference flange dimensions (equivalent manufacturer bearing, not supplier-lot certification): https://www.ezo-brg.co.jp/english/product/spec.php?eid=00622
- R8-2RS reference: https://www.ezo-brg.co.jp/english/product/spec.php?eid=01605
- 608 dimensional reference: https://cdn.skfmediahub.skf.com/api/public/0901d196802809de/pdf_preview_medium/0901d196802809de_pdf_preview_medium.pdf
- Adafruit board documentation and pinouts: https://learn.adafruit.com/adafruit-as5600-magnetic-angle-sensor/pinouts
- Official board CAD: https://github.com/adafruit/Adafruit-AS5600-Magnetic-Angle-Sensor-PCB
- 28BYJ-48 torque reference: https://www.mouser.com/datasheet/2/813/step_motor_5v_28byj48_datasheet-3247591.pdf

Updated 2026-11-13. V5 supersedes earlier concept packages for this two-motor layout.
