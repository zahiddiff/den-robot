# Den Robot v6: printable parts

![Printed parts on the robot](../docs/parts_assembly.png)

All 23 STL files are in [`stl/`](stl/), already turned the right way up for printing, in one folder per filament colour:

| Folder | Parts | Filament |
|---|---|---|
| [`stl/white/`](stl/white/) | 8 parts: body box, torso shell and back, head front and back, mic cap, upper arm, forearm | White, about 0.55 kg |
| [`stl/green/`](stl/green/) | 9 files: lid, shoulder mount, wrist/gripper, moving jaw, neck parts, side cap, ears (`head_ear_x2` means print 2) | Green, about 0.2 kg |
| [`stl/black/`](stl/black/) | Visor | Black, about 10 g |
| [`stl/any_colour/`](stl/any_colour/) | The 2 gauges, the board tray and the shoulder backer (both hidden inside), and the antenna | Leftover filament |

They come from one parametric script, [`den_parts.py`](den_parts.py). No part has been test-printed yet.

| View | Image |
|---|---|
| Whole robot | [parts_assembly.png](../docs/parts_assembly.png) |
| Arm close-up | [parts_arm.png](../docs/parts_arm.png) |
| Neck and head | [parts_neck.png](../docs/parts_neck.png) |
| Left side and front | [parts_left.png](../docs/parts_left.png) |
| Inside the body box (battery, board tray, distance sensor) | [parts_box.png](../docs/parts_box.png) |
| Every part as it sits on the bed | [parts_parts.png](../docs/parts_parts.png) |

## Finish

The script gives every part the same finish, so the robot looks like one product:
- **Edges:** the top edges (as printed) are rounded by 0.8 mm and the bottom edge gets a 0.4 mm chamfer, which also stops the first layer bulging ("elephant's foot"). Neither adds overhangs.
- **Shapes:** the torso front and both head halves have rounded faces (5 mm and 4 mm). The body box has a chamfered bottom edge.
- **Details:** a round hexagonal speaker grille with a shallow ring around it, bezels round the status lights and headlights, side vents set into recessed panels, and a recessed window for the distance sensor.
- **Name:** "DEN OF BUILDERS" is set 0.7 mm into the left side of the body box and the outside of the torso back (the `LABEL` parameter). In white plastic it only shows by its shadow, so fill it with a black or green paint pen (or acrylic paint) and wipe the surface clean with a cloth before the paint dries; only the letters keep the colour. Do the same for "E-STOP" on the torso back.

The ready-made G-code prints every visible part at 0.08 mm layers with ironed tops. Sand the bed-side edges lightly after printing.

## Print the two gauges first

Some servo sizes in the script are estimates. They are marked `CHECK` in the `PARAMETERS` block at the top of `den_parts.py`. Feetech publishes the outside size of the ST3215 (45.2 × 24.7 × 35 mm), but not its exact height, shaft position or horn hole pattern.

1. Print `gauge_st3215` and `gauge_mg90s`. They take about 30 minutes together.
2. Test `gauge_st3215` on a real ST3215:
   - The servo should slide in from the open end with light friction.
   - The closed back part should sit just over the top face of the case.
   - The M3 holes in the horn should line up with the slots in the round pad. The slots fit any bolt circle from 11 to 21 mm, in a + or × pattern.
3. Test `gauge_mg90s` on an MG90S: the body should drop through the window and the ear holes should line up.
4. Test-fit an M3 heat-set insert in the gauge's insert hole.
5. If anything is off, measure the servo with calipers, change the numbers in `PARAMETERS`, and run the script again (see the next section).

## Make the STLs again after a change

```powershell
uv venv --python 3.12 $HOME\.venvs\robot-cad
uv pip install --python $HOME\.venvs\robot-cad\Scripts\python.exe build123d trimesh
cd cad
& $HOME\.venvs\robot-cad\Scripts\python.exe den_parts.py                 # all parts
& $HOME\.venvs\robot-cad\Scripts\python.exe den_parts.py arm_upper        # one part
& $HOME\.venvs\robot-cad\Scripts\python.exe preview.py                    # makes preview.html
```

The venv is kept under your home folder because a long project path breaks the CAD library's DLLs on Windows.

To see the robot, open `preview.html` and add one of these to the address: `?view=hero` (the labelled picture in the main README), `?view=assembly`, `?view=left`, `?view=box`, `?view=arm`, `?view=neck` or `?view=parts`.

The script also cleans each STL (it merges duplicate points and removes zero-size triangles) and prints `watertight=True` for each part. It needs `trimesh` for that.

## What to print

Use PETG, 4 walls, and 25 % infill (40 % for the arm parts). For the Kingroon KP3S Pro there is ready-to-print G-code; see [Ready-to-print G-code](#ready-to-print-g-code-kingroon-kp3s-pro-klipper-petg) below. The weights below are rough.

| File | Qty | Colour | Size (mm) | Supports | Notes |
|---|---:|---|---|---|---|
| gauge_st3215 | 1 | any | 52 × 75 × 37 | no | Print first |
| gauge_mg90s | 1 | any | 48 × 22 × 8 | no | Print first |
| arm_shoulder_mount | 1 | green | 56 × 56 × 47 | no | Flange on the bed |
| arm_shoulder_backer | 1 | any | 56 × 56 × 4 | no | Hidden inside the torso |
| arm_upper | 1 | white | 121 × 31 × 46 | yes, under the channel roof | Plate on the bed. Max 9 cm between axes. |
| arm_fore | 1 | white | 121 × 31 × 46 | yes, under the channel roof | Same as arm_upper |
| arm_wrist_gripper | 1 | green | 140 × 34 × 46 | yes | Fixed jaw with the knife groove |
| arm_jaw_moving | 1 | green | 84 × 28 × 6 | no | |
| body_box | 1 | white | 192 × 130 × 64 | no | Fits a 200 × 200 mm bed |
| body_lid | 1 | green | 192 × 130 × 3 | no | Flat plate, outside face up (ironed); the four corner screws locate it |
| body_tray | 1 | any | 184 × 108 × 9 | no | Hidden in the box. Print it after measuring your boards (see below) |
| torso_shell | 1 | white | 120 × 120 × 100 | no | Front face on the bed. About 5 h. |
| torso_back | 1 | white | 120 × 120 × 10 | no | |
| torso_side_cap | 1 | green | 52 × 52 × 5 | no | Glue on the left side |
| neck_collar | 1 | green | 68 × 68 × 8 | no | |
| neck_yoke | 1 | green | 39 × 36 × 30 | a little, under the window | |
| neck_head_plate | 1 | green | 56 × 20 × 22 | no | |
| head_front | 1 | white | 76 × 104 × 33 | no | Face on the bed |
| head_back | 1 | white | 76 × 104 × 53 | no | Back on the bed |
| head_visor | 1 | **black** | 84 × 45 × 4 | no | Needs a little black filament, or print it white and paint it |
| head_ear | 2 | green | 34 × 34 × 7 | no | Glue on |
| head_mic_cap | 1 | white | 77 × 77 × 6 | no | |
| head_antenna | 1 | any | 14 × 14 × 56 | no | Glue on |

About 0.8 kg in all: roughly 0.55 kg white, 0.2 kg green and 10 g black.

## Ready-to-print G-code (Kingroon KP3S Pro, Klipper, PETG)

The `gcode/` folder has one file per part, sorted into the same colour folders as `stl/`. Upload a file through Mainsail or Fluidd and print it. Each file was sliced from the STL as it is now, so if you change the script (after measuring your boards or speaker, for example), slice that part again.

**OrcaSlicer profiles** are in `orca/`. Import them with *File → Import → Import Configs*, or copy them into `%APPDATA%\OrcaSlicer\user\default\` (`machine`, `filament`, `process`) and restart Orca. They build on Orca's own "Kingroon KP3S PRO S1 0.4 nozzle" profile.

| Profile | Used for | Main settings |
|---|---|---|
| Den KP3S Pro S1 Klipper 0.4 | printer | Klipper G-code, 200 × 200 × 200 mm, purge line along the front edge, 0.8 mm retraction with 0.2 mm spiral Z-hop |
| Den PETG @KP3S Pro S1 | filament | 240 °C first layer then 235 °C, bed 80 °C then 75 °C, fan 30–50 % (off for the first 3 layers), 9 mm³/s max flow, flow ratio 0.95 |
| Den PETG 0.08 Best | every visible part (the G-code uses this) | 0.08 mm layers, 4 walls, 10 top / 7 bottom layers, 25 % gyroid, outer wall and top surface 30 mm/s at 1000 mm/s², ironed top surfaces, scarf seam, elephant-foot compensation |
| Den PETG 0.08 Best Thick Bottom | body_lid | As Best with 14 bottom layers (1.24 mm), for a solid side on the bed (it faces into the box) |
| Den PETG 0.08 Best Arm (supports) | arm_upper, arm_fore, arm_wrist_gripper, neck_yoke | As Best plus 40 % infill and tree supports |
| Den PETG 0.12 Showcase / 0.12 Arm | not used by the G-code | The same at 0.12 mm layers, about half the time, if you ever need a part quickly |
| Den PETG 0.20 Draft | gauges, body_tray, arm_shoulder_backer | 0.20 mm layers, faster; these are hidden or test parts |

The antenna was sliced with a 5 mm brim because it is tall and thin. Nothing else has a brim.

**Print times** (Orca's estimates, about 141 h and 865 g in all):

| Part | Time | PETG |
|---|---|---:|
| body_box | 33 h 31 min | 187 g |
| torso_shell | 30 h 02 min | 182 g |
| head_back | 9 h 51 min | 62 g |
| body_lid | 10 h 07 min | 67 g |
| arm_wrist_gripper | 7 h 37 min | 40 g |
| arm_upper, arm_fore | 6 h 46 min each | 35 g each |
| head_front | 6 h 18 min | 37 g |
| torso_back | 6 h 16 min | 37 g |
| arm_shoulder_mount | 5 h 30 min | 33 g |
| body_tray (0.20 mm) | 2 h 31 min | 50 g |
| neck_yoke | 2 h 25 min | 11 g |
| neck_collar | 2 h 13 min | 14 g |
| head_mic_cap | 2 h 02 min | 13 g |
| head_antenna | 1 h 38 min | 4 g |
| neck_head_plate | 1 h 19 min | 6 g |
| arm_jaw_moving | 1 h 14 min | 5 g |
| head_visor | 1 h 13 min | 7 g |
| torso_side_cap | 59 min | 6 g |
| gauge_st3215 (0.20 mm) | 49 min | 13 g |
| head_ear_x2 | 33 min | 3 g |
| arm_shoulder_backer (0.20 mm) | 27 min | 10 g |
| gauge_mg90s (0.20 mm) | 11 min | 3 g |

The body box and torso run for more than a day each. Klipper can't resume after a power cut, so start them when the printer can run undisturbed, with the PETG dry and fed from the dryer. If a long print is ever a problem, slice that part with the 0.12 mm Showcase profile instead; it takes about half the time.

**Before the first print:**
1. **Dry the PETG** (65 °C for 4–6 h) if the roll has been open. Wet PETG strings and pops.
2. **Bed:** the files assume the textured PEI sheet. On a smooth PEI sheet, wipe on a thin layer of glue stick first; PETG can stick so hard to smooth PEI that it tears the surface.
3. **Z-offset:** check the first layer of a gauge. It should be slightly squished, with no gaps between the lines.
4. **Bed mesh:** the start G-code uses plain commands only (`G28`, `M190`, `M109`), so it works with any Klipper config. If your Klipper has a saved bed mesh, add `BED_MESH_PROFILE LOAD=default` after `G28` in the printer profile's start G-code and re-slice.
5. **Calibrate once** with Orca's *Calibration* menu: temperature tower, flow rate, then pressure advance. Put the pressure-advance value in Klipper's `printer.cfg` (`[extruder] pressure_advance`), or in the filament profile, and re-slice.
6. Print the two gauges first. They check the servo sizes, and they test the profile in under an hour.

## Screws and small hardware

| What | Qty | Where |
|---|---:|---|
| M3 heat-set inserts (M3 × 5 × 4) | ~24 | Lid corners (4), tray posts (4), torso back (4), head halves (4), head pivot (1), spares |
| M3 × 35 bolt + nut | 4 | Stop bolt across the front of each ST3215 channel. Bought as a separate 20-piece M3×35 pack (see the build guide); an M3 threaded rod also works. |
| M3 × 10 bolt | 16 | Pads to the ST3215 metal horns (4 per joint). CHECK: the horn holes must be threaded M3. |
| M3 × 16 bolt + nut | 4 | Shoulder flange, through the torso wall and the backer |
| M3 × 12 bolt + nut | 4 | Torso to the lid |
| M3 × 10 bolt + nut | 4 | Neck collar to the torso top |
| M3 × 20 bolt | 4 | Joining the head halves |
| M3 × 8 bolt (+ nut) | ~17 | Lid (4), torso back (4), head plate (2), mic cap (3), body box to the chassis (4) |
| M3 × 12 bolt | 1 | Tilt pivot (in the insert) |
| M2.5 self-tapping screw | 4 | Pi 4 on the standoffs |
| M2.5 × 6 self-tapping screw | 4 | Servo bus adapter on its tray posts |
| M3 × 8 bolt | 4 | body_tray onto the posts in the box |
| Small zip ties (2.5 mm) | ~10 | Battery (2), relay (2), boards on the tray (5), amplifier (1) |
| Small screws that come with the MG90S | — | Horns to the yoke and the head plate, ears to the collar and the yoke |

## How the parts fit together

**Arm**
- Every ST3215 horn faces outward. Each link is a 6 mm plate that bolts to one horn and carries the next servo in a channel hanging under it.
- The servo slides in from the front of the channel until it stops against the closed back part. The M3 stop bolt then goes in across the front. The cable leaves through the window in the back wall.
- Because every link plate sits on the same layer, the arm sticks out only about 5.5 cm from the side of the torso (3.5 cm past the tracks). A joint can fold until the next link meets the link before it, about ±130° at the elbow. Set the software limits a little inside that.

**Gripper**
- The fixed jaw is part of `arm_wrist_gripper`.
- Zip-tie the plastic knife's handle into the groove on the outside of the fixed finger, through the two notches.
- The moving jaw closes against the fixed finger. In code, limit the gripper so it stops before it presses hard.

**Shoulder**
- `arm_shoulder_mount` bolts to the right side of the torso through four holes, with `arm_shoulder_backer` inside the torso.
- A 6 mm stand-off keeps the elbow clear of the flange.

**Neck**
- The pan MG90S drops through `neck_collar`, with its ears screwed to the top of the collar.
- `neck_yoke` screws to the pan horn.
- The tilt MG90S sits on the outside of the yoke's +Y arm, with its shaft pointing in through the window.
- `neck_head_plate` screws to the tilt horn on one side and turns on an M3 pivot (a bolt into an insert) on the other.
- The head bolts on top of the head plate. Tilt is limited to about ±15° before the plate meets the yoke arms.

**Head**
- The front and back halves are joined by 4 × M3 bolts into inserts.
- The black visor is glued into the recess on the face. The two GC9A01 displays sit in the recesses on the back of the visor.
- The camera board sits in a pocket behind the lens hole. Tape or glue it there.
- The XVF3800 sits in `head_mic_cap`.

**Body**
- `body_box` bolts to the TP101 deck through the floor slots. The deck's hole pattern is not known yet, so drill the deck if needed.
- The battery lies on the box floor, held by zip ties. The relay is strapped beside it.
- `body_tray` sits on four posts 40 mm above the floor (`TRAY_Z`), over the battery. It carries the motor driver, the servo bus adapter, both converters, the PCA9685 and the gyro. The big slot in the middle lets the battery leads and the cables to the torso through.
- The VL53L0X distance sensor slides down into two rails behind the small window under the headlights.
- The PAM8406 amplifier sits in a cradle on the inside of `torso_back`, above the vents.
- The torso bolts to `body_lid`, and the lid screws into the box.

## Known limits

- The sizes marked CHECK are estimates. The gauges are there to catch them.
- **Board mounts.** Only the servo bus adapter has a published hole pattern (37 × 28 mm, M2.5), so it is the only board on screw posts. The other boards (motor driver, converters, PCA9685, gyro, amplifier, distance sensor) sit in cradles sized from their listings, held by a zip tie. When your boards arrive, measure each one and its mounting holes, put them in the `BOARDS` table in `den_parts.py`, and the script gives that board screw posts instead of a cradle. The tray and torso back are quick prints, so do this before printing them.
- The torso's speaker recess (`SPK_D` = 53 mm) is sized for the 2" speakers ordered. Measure one before printing `torso_shell`, and check its depth fits. The speaker is glued in; there are no screw points for it yet.
- These items aren't modelled: the exact mounting of the TP101 deck, the XVF3800 case (`MIC_D` = 70 mm is a guess) and the GC9A01 board outline. Measure them and adjust the script.
- In this assembly the head sits about 2 cm higher than in the concept model, and the antenna tip is at about 45 cm.
