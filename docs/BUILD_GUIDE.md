# Den Robot v6: parts list and build guide

![Robot v6](robot_v6.png)

This guide covers the tank-track robot (design v6): what to buy for each part of the body, where to get it, roughly what it costs, and how to put it together.

- Prices were checked on AliExpress (ko.aliexpress.com) and Coupang on **7 Dec 2026**. They change often, so treat them as a guide.
- Nothing on this list has been bought yet, apart from the parts marked **Already owned** or **Already ordered**.
- **The 3D-print files are in [`cad/`](../cad/)** (23 STLs). They haven't been test-printed yet, and a few servo and board sizes are estimates. Print the two gauges first (see [cad/README.md](../cad/README.md)).

Sizes: [robot_v6_sizes.png](robot_v6_sizes.png). Model: [src/robot_v6.html](src/robot_v6.html).

---

## Cost summary

| Section | Cost (₩) |
|---|---:|
| 1. Hand / arm | 99,260 |
| 2. Head | 2,200 |
| 3. Neck | 0 |
| 4. Body / torso | 0 |
| 5. Legs (tracks base) | 32,330 |
| 6. Power and wiring | 102,895 |
| 7. Printing and small parts | ~39,220 |
| 8. Sensors | 2,923 |
| **Total** | **~₩279,000** |

You already have the Raspberry Pi 4, the microSD card and the PC, and you've already ordered the mic array, both eye displays, the camera, the neck servos and their PCA9685 driver, the amplifier and the speakers. None of these are counted.

To spend less:
- Buy single servos only as spares.

---

## 1. Hand / arm

The arm has four ST3215 servos: shoulder, elbow, wrist and gripper. It has no base servo; the robot turns on its tracks to aim. The upper arm and forearm are 9 cm each.

| Part | Qty | Price (₩) | Link | Notes |
|---|---:|---:|---|---|
| ST3215-C018 12 V bus servo, 30 kg·cm | 4 | 89,000 (4-pack) | [AliExpress](https://www.aliexpress.com/item/1005012084839956.html) | Choose the option **"4 ST-3215-C018"**. A single servo costs ₩26,900, so buy a spare later if you can. |
| Waveshare Bus Servo Adapter (A) | 1 | 9,260 | [AliExpress](https://www.aliexpress.com/item/1005012794471621.html) | Connects the servo bus to the Pi over USB and takes 12 V in. |
| Plastic cake knife | 1 | ~1,000 | Daiso | Glue or screw it into the gripper jaw so it can't slip. |
| **Subtotal** | | **99,260** | | |

## 2. Head

The head has two round eye displays behind a black visor, a camera above the visor, the mic array as a cap on top, and an antenna light.

| Part | Qty | Price (₩) | Link | Notes |
|---|---:|---:|---|---|
| ReSpeaker XVF3800 4-mic array (Seeed, USB, no case) | 1 | 0 | [AliExpress](https://ko.aliexpress.com/item/1005010716076721.html) | **Already ordered** (Seeed's board without the case, due about 13 Dec). Hands-free listening with echo cancelling. Connects to the Pi over USB, using the mic board's own USB-C port. The small XIAO ESP32S3 board isn't needed. Measure the board's diameter and total thickness for the head cap (`MIC_D` in `cad/den_parts.py`, now 70 mm). |
| GC9A01 1.28" round display (eyes), 240×240 | 2 | 0 | [AliExpress](https://ko.aliexpress.com/item/1005013157479211.html) | **Already ordered** (from a different seller than this link). Uses SPI. Board outlines differ between sellers: measure the glass diameter for the head (`EYE_GLASS`, now 36.5 mm). |
| OV5647 5 MP camera for Pi 4, 65°, adjustable focus | 1 | 0 | [AliExpress](https://ko.aliexpress.com/item/1005008216909881.html) | **Already ordered.** Fits the Pi's CSI port with the standard 15-pin cable. The head pocket is 25.5 × 24.5 mm; check the board fits. |
| 5 mm RGB LED, common cathode (antenna and front lights) | 1 pack | 2,200 | [AliExpress](https://ko.aliexpress.com/item/1005006141689273.html) | Pick "common cathode". Needs 220–330 Ω resistors. |
| **Subtotal** | | **2,200** | | |

## 3. Neck

The neck is a small pan-tilt joint with two hobby servos, driven by a PCA9685 board.

| Part | Qty | Price (₩) | Link | Notes |
|---|---:|---:|---|---|
| MG90S metal-gear micro servo | 2 | 0 | [AliExpress](https://ko.aliexpress.com/item/1005006883748786.html) | **Already ordered.** |
| PCA9685 16-channel servo driver | 1 | 0 | [AliExpress](https://ko.aliexpress.com/item/1005008963586620.html) | **Already ordered.** Uses I2C. |
| **Subtotal** | | **0** | | |

## 4. Body / torso

The torso holds the Pi 4, the speaker and the amplifier. The body box under it holds the battery and relay on its floor, and the motor driver, servo bus board, both converters, the PCA9685 and the gyro on a tray above them.

| Part | Qty | Price (₩) | Link | Notes |
|---|---:|---:|---|---|
| Raspberry Pi 4 + microSD | 1 | 0 | — | Already owned. |
| PAM8406 stereo amplifier board, 5 W, with volume knob | 1 | 0 | — | **Already ordered.** Takes a normal analog audio signal (3.5 mm), not the Pi's GPIO. Runs on 5 V from the 5.2 V converter. Use one channel for the speaker; see "Audio" in the wiring section. |
| 2" (52 mm) 4 Ω 10 W full-range speaker | 2 (pack) | 0 | — | **Already ordered.** Use one; the second is a spare. It is bigger and deeper than the 40 mm speaker the torso was drawn for, so measure it and resize the torso grille first (`SPK_D` in `cad/den_parts.py`). |
| **Subtotal** | | **0** | | |

## 5. Legs: tank-track base

| Part | Qty | Price (₩) | Link | Notes |
|---|---:|---:|---|---|
| TP101 aluminium tank chassis with 2× 12 V 33GB-520 motors and rubber tracks | 1 | 28,850 | [AliExpress](https://ko.aliexpress.com/item/1005002052435803.html) | About 19.3 × 16.3 cm. Comes from the EQV Official Store (4.8★). Make sure the option includes the **12 V** motors. |
| ZK-5AD dual 5 A motor driver (3–14 V) | 1 | 3,480 | [AliExpress](https://ko.aliexpress.com/item/1005005798367960.html) | Drives both tracks from the Pi's GPIO. For more headroom, the ZK-BM1 10 A (₩5,500): [link](https://ko.aliexpress.com/item/1005009835530949.html) |
| **Subtotal** | | **32,330** | | |

## 6. Power and wiring

One 3S battery (11.1 V nominal, 12.6 V when full) powers everything.

| Part | Qty | Price (₩) | Link | Notes |
|---|---:|---:|---|---|
| 3S LiPo 11.1 V **5000 mAh**, XT60 | 1 | 48,000 (+3,500 shipping) | [Coupang](https://www.coupang.com/vp/products/5807766879) | Enough for about 3 hours of trials (see "Battery life" below). The 2200 mAh pack ([link](https://www.coupang.com/vp/products/8510899655), ₩23,800) only lasts about 1.5 hours. Coupang ships inside Korea; AliExpress restricts battery shipping. |
| B3 3S balance charger | 1 | 19,000–22,800 | [Coupang](https://www.coupang.com/vp/products/7889758702) | Before you buy, check in the listing photos that the wall plug fits Korean sockets (two round pins). The ₩22,800 option ([link](https://www.coupang.com/vp/products/8485715120)) adds a "변환잭" (adapter), but the listing doesn't say which kind. Charges slowly, about 5–7 h from empty (see "Charging the battery" below). |
| LiPo low-voltage alarm (1–8S) | 1 | 5,300 | [Coupang](https://www.coupang.com/vp/products/5807767858) | Plugs into the battery's balance lead and beeps before the battery runs too low. |
| LiPo safe bag | 1 | 9,340 | [Coupang](https://www.coupang.com/vp/products/5988409209) | Charge and store the battery inside it. |
| XL4015 5 A step-down (buck) converter | 2 | 6,440 (₩3,220 each) | [AliExpress](https://ko.aliexpress.com/item/1005012000581793.html) | One set to **5.2 V** for the Pi, one to **6.0 V** for the neck servos. |
| XT60 lead, 14 AWG, with inline fuse | 1 | 7,520 | [AliExpress](https://ko.aliexpress.com/item/1005009563197117.html) | Fit a **10 A** fuse. A separate fuse holder is ₩2,460: [link](https://ko.aliexpress.com/item/1005008990065938.html) |
| 22 mm emergency stop button (latching) | 1 | 2,020 | [AliExpress](https://ko.aliexpress.com/item/1005005433584606.html) | Use the normally-closed (NC) contact. A metal version is ₩5,970: [link](https://ko.aliexpress.com/item/1005009320952615.html) |
| 12 V 30 A relay, pre-wired socket with fuse | 1 | 1,475 | [AliExpress](https://ko.aliexpress.com/item/1005012590466567.html) | The e-stop switches the relay, and the relay switches the motor power (see the wiring diagram). Only 19 sold so far, but the part is a standard 4-pin car relay. |
| **Subtotal** | | **102,895** | | |

**Battery life (estimates; measure on the real robot).** The 5000 mAh pack holds about 55 Wh, of which about 44 Wh is usable if you stop at 3.6 V per cell.

| What uses power | Watts from the battery |
|---|---:|
| Pi 4, camera, mic, eyes, speaker (through the 5 V converter) | ~6 |
| 4 ST3215 holding the arm up | ~3–5 |
| Relay coil (on while the e-stop is out) | ~1 |
| Neck servos | ~0.5 |
| Tracks: 12–20 W while driving, but driving is only a small part of a trial | ~1 on average |
| **Typical trial session** | **~12–14** |

| Battery | Arm held up the whole time | Arm resting (torque off) between trials |
|---|---:|---:|
| 2200 mAh (~19 Wh usable) | ~1.5 h | ~2.3 h |
| 5000 mAh (~44 Wh usable) | **~3.2 h** | **~5 h** |

The 5000 mAh pack weighs about 200 g more than the 2200 mAh one, which brings the robot to about 1.9 kg. That's near the 2 kg a similar chassis is rated for, so keep the rest light.

**Charging the battery.** The battery has two plugs: the thick **XT60** (red/yellow) powers the robot, and the small white **balance plug** (4 pins on a 3S pack) is the one the B3 charges through. Route both out through the opening in the back of the body box, so you can charge without opening the box.

1. **Shut the robot down.** Stop the brain, shut the Pi down (`sudo shutdown now`) and wait for its green light to stop blinking. Then pull the XT60 apart. Never charge while the robot is plugged in.
2. **Put the battery in the LiPo bag** on a hard surface (tile or concrete, not a bed or carpet), away from anything that can burn.
3. **Plug the balance plug into the B3's 3S port** (the one with 4 pins; it only fits one way). The XT60 isn't used for charging.
4. **Plug the B3 into the wall.** Its lights turn **red while charging** and **green when full**. From empty, the 5000 mAh pack takes about 5–7 hours; topping up a half-empty pack takes about 3. Stay nearby: don't leave it charging overnight while you sleep or when you go out.
5. **Unplug the B3 from the wall first, then the battery.**

While the robot runs:
- Keep the **low-voltage alarm** plugged into the balance plug. Set it to about **3.5 V per cell** and stop the trial when it beeps. Running a LiPo flat damages it for good.
- A healthy pack reads 12.6 V when full and about 11.1 V when it's time to charge.

Other rules:
- **Stop using a puffy battery.** If it swells, gets hot or smells, unplug it, put it in the bag outside, and don't charge it again.
- **Storing it for more than a week:** leave it about half full (around 3.8 V per cell, 11.4 V for the pack) rather than full or empty.
- **Faster charging later:** a B6-type charger (about ₩30–40k) can charge at 5 A, which fills the pack in about 1 hour, and it has a "storage" mode.

## 7. Printing and small parts

| Part | Qty | Price (₩) | Link | Notes |
|---|---:|---:|---|---|
| PETG filament 1.75 mm, 1 kg | 2 (white + green) | 23,800 (₩11,900 each) | [Coupang](https://www.coupang.com/vp/products/9533639155) | Choose the colours in the options. PETG is tougher than PLA and handles heat better. |
| Hex screw kit M2–M6 with nuts and washers | 1 | 6,900 | [AliExpress](https://ko.aliexpress.com/item/1005007273134914.html) | |
| M3 brass heat-set inserts | 1 pack | ~2,050 | [AliExpress](https://ko.aliexpress.com/item/1005006472962973.html) | Pick the **M3** size option. About 20 go into the printed parts. |
| M3 × 35 bolts, 20-piece pack (black stainless DIN912) | 1 | 1,475 | [AliExpress](https://ko.aliexpress.com/item/1005001785690381.html) | Choose **20pcs M3** and **35mm**. Only 4 are needed, for the servo-channel stop bolts; the nuts come from the screw kit above. |
| Wire (18 AWG for power, Dupont jumpers), heat-shrink, resistors | — | ~5,000 | — | My estimate; you may already have these. |
| **Subtotal** | | **~39,220** | | |

## 8. Sensors

The camera and the mic array are the robot's eyes and ears. Two small sensors add what they can't do:

| Part | Qty | Price (₩) | Link | Notes |
|---|---:|---:|---|---|
| MPU-6050 gyro (GY-521) | 1 | 1,475 | [AliExpress](https://ko.aliexpress.com/item/1005010057794277.html) | Choose **1PCS**. Measures how far the robot has turned, so a turn toward a voice stops at the right angle. The track motors can't tell how far they've turned. Sits on the board tray in the body box. |
| VL53L0X laser distance sensor | 1 | 1,448 | [AliExpress](https://ko.aliexpress.com/item/1005008093343774.html) | Looks forward through the small window in the front of the body box. The robot stops about 60 cm from a person or a wall. |
| **Subtotal** | | **2,923** | | |

These need no extra parts, only software:
- **Person detection:** the camera picture goes to the PC, where MediaPipe or YOLO finds the person.
- **Voice direction:** the XVF3800 reports which way a voice came from, so the robot knows which way to turn.


**Parts to print.** There are 23 STL files in [`cad/stl/`](../cad/stl/), sorted into `white/`, `green/`, `black/` and `any_colour/` folders: about 0.55 kg white, 0.2 kg green and 10 g black (the visor). The full list, print settings and screw list are in [cad/README.md](../cad/README.md).

![Printed parts on the robot](parts_assembly.png)

| Group | Files |
|---|---|
| Test first | gauge_st3215, gauge_mg90s |
| Arm | arm_shoulder_mount, arm_shoulder_backer, arm_upper, arm_fore, arm_wrist_gripper (fixed jaw with the knife groove), arm_jaw_moving |
| Body | body_box, body_lid, body_tray (holds the boards above the battery) |
| Torso | torso_shell, torso_back (e-stop, Pi and amplifier), torso_side_cap |
| Neck | neck_collar, neck_yoke, neck_head_plate |
| Head | head_front, head_back, head_visor (black), head_ear ×2, head_mic_cap, head_antenna |

Extra hardware for the prints:
- About 24 M3 heat-set inserts and the 4 × M3×35 stop bolts. Both are in the section 7 table above.
- A few small zip ties for the boards on the tray, the relay and the amplifier.

**How the parts look.** Every part has softly rounded top edges and a small chamfer on the bottom edge, so prints look finished and don't get an "elephant's foot". The torso front and both head halves have rounded faces, the speaker sits behind a round hexagonal grille, the status lights and headlights have small bezels, the side vents sit in recessed panels, and "DEN OF BUILDERS" is set into the left side of the body box and the torso back.

![Inside the body box](parts_box.png)
- A little black filament for the visor, or paint a white one black.

---

## Wiring

### Power

```
3S LiPo ──XT60──[10 A fuse]──┬─────────────────────────── 12 V "always" line
                             │                                │
                             │                        XL4015 #1 → 5.2 V → Pi 4 (5V pin 2 + GND pin 6)
                             │                        XL4015 #2 → 6.0 V → PCA9685 V+ (neck servos)
                             │
                             └──[relay contacts]──────── 12 V "motion" line
                                     ▲                        ├─ ZK-5AD motor driver (tracks)
          relay coil ─ e-stop (NC) ──┘                        └─ Bus Servo Adapter (arm)
```

- **Pressing the e-stop** cuts the relay, so the tracks and arm lose power at once. The Pi stays on and keeps logging.
- **Common ground.** Connect every GND together: battery minus, both bucks, the Pi, the ZK-5AD and the PCA9685.
- **Set each buck with a multimeter before connecting anything to it.** A buck can arrive set to 20 V or more, which would destroy the Pi.

### Raspberry Pi 4 pin map

| Device | Pi pins (BCM GPIO) |
|---|---|
| ZK-5AD left track IN1 / IN2 | GPIO12 / GPIO13 |
| ZK-5AD right track IN3 / IN4 | GPIO5 / GPIO6 |
| PAM8406 amplifier | No GPIO pins: audio in from a 3.5 mm jack (see "Audio" below); VCC → 5 V, GND |
| GC9A01 eyes: SDA (MOSI) / SCL (SCLK) | GPIO10 / GPIO11 (both displays share these) |
| GC9A01 CS: left eye / right eye | GPIO8 (CE0) / GPIO7 (CE1) |
| GC9A01 DC / RST / BL | GPIO25 / GPIO27 / GPIO22 (both share these; VCC → 3.3V) |
| PCA9685 SDA / SCL | GPIO2 / GPIO3 (VCC → 3.3V; V+ ← 6 V buck). I2C address 0x40 |
| MPU-6050 gyro SDA / SCL | GPIO2 / GPIO3, shared with the PCA9685 (VCC → 3.3V). Address 0x68 |
| VL53L0X distance SDA / SCL | GPIO2 / GPIO3, shared (VCC → 3.3V). Address 0x29 |
| Neck servos | PCA9685 channel 0 = pan, channel 1 = tilt |
| Antenna RGB LED R / G / B | GPIO16 / GPIO26 / GPIO23 (each through a 220 Ω resistor) |
| Front lights | GPIO24 (2 LEDs, each through its own 330 Ω resistor) |
| Bus Servo Adapter (arm) | USB |
| ReSpeaker XVF3800 | USB |
| Camera | CSI ribbon |

Turn on in `raspi-config`: SPI, I2C, camera.

### Audio

The PAM8406 takes an analog signal, so the robot's voice reaches it through a 3.5 mm cable:

```
Pi ──USB──► XVF3800 ──3.5 mm out──► PAM8406 (L in + GND) ──L+ / L−──► speaker
```

- **Play the voice through the XVF3800** (choose it as the sound output on the Pi). Then its echo cancelling knows what the robot is saying, and the robot doesn't hear itself. Check that your board has the 3.5 mm output when it arrives.
- **Backup:** feed the PAM8406 from the Pi's own 3.5 mm jack instead. It works, but it's noisier and the mic can't cancel the robot's own voice as well.
- Use one channel (L). Connect the speaker only to **L+ and L−**: never join a speaker wire to GND, because the PAM8406's outputs are bridged.
- Power the PAM8406 from the 5.2 V line and connect its GND to the common ground. Start with the volume knob low.

---

## Assembly, step by step

### Step 1: Print the parts
1. **Print `gauge_st3215` and `gauge_mg90s` first** and try them on the real servos. If they don't fit, change the numbers at the top of `cad/den_parts.py` and make the STLs again ([cad/README.md](../cad/README.md) shows how).
2. Print the rest: PETG, 0.2 mm layers, 4 walls, 25 % infill, and 40 % for the arm parts. The STLs are already turned the right way for printing.
3. Press in the M3 heat-set inserts with a soldering iron: lid corners, torso back bosses, head halves, and the pivot hole in the head plate. The inserts cost about ₩3,000 for 100.

### Step 2: Build the tank base
1. Build the TP101 kit following its own instructions: motors, drive sprockets, idler wheels, then the tracks.
2. Before fitting the tracks, check each motor turns freely by touching it briefly to the battery.
3. Bolt `body_box` onto the chassis deck through the floor slots. Drill the deck if no holes line up.
4. Slide the VL53L0X distance sensor down into the rails behind the small front window, with its sensor chip facing out.

### Step 3: Power wiring (battery disconnected)
1. Strap the battery to the box floor (zip ties through the centre slots) and the relay beside it (the two slot pairs next to the battery).
2. Fit the boards on `body_tray`: the servo bus adapter on its 4 posts (M2.5 × 6 self-tapping screws), and the motor driver, both bucks, the PCA9685 and the gyro into their cradles, each held by a zip tie through the slots beside it. Then screw the tray onto the four posts in the box (4 × M3×8 into inserts).
3. Wire them as shown in the power diagram.
4. **Set the bucks.** Connect the battery to the bucks only, adjust them with a multimeter (5.2 V and 6.0 V), then disconnect.
5. Mount the e-stop on the torso back. Run its two wires down to the relay coil.
6. Test: connect the battery and measure 12 V on the "motion" line. Press the e-stop: it should read 0 V. Release it: 12 V again.

### Step 4: Tracks
1. Wire the left motor to ZK-5AD output A and the right motor to output B.
2. Wire IN1–IN4 to the Pi as shown in the pin map, plus GND.
3. With the robot on a box so the tracks are off the ground, test each track forward and back with `gpiozero.Motor` at low speed. If a track runs backwards, swap its two motor wires.

### Step 5: Arm
1. **Set the servo IDs one servo at a time.** Connect only one ST3215 to the bus adapter, and set its ID (1 = shoulder, 2 = elbow, 3 = wrist, 4 = gripper) using Feetech's FD software on the PC or the `scservo_sdk` Python library.
2. **Centre each servo** (position 2048) *before* fitting its horn, so the middle of each joint matches the middle of the servo's travel.
3. Bolt `arm_shoulder_mount` to the right side of the torso, with `arm_shoulder_backer` inside (4 × M3×16).
4. Slide each servo into its channel from the open front until it stops, then put the M3×35 stop bolt across the front. The shoulder servo goes in the mount, the elbow servo in `arm_upper`, the wrist servo in `arm_fore`, and the gripper servo in `arm_wrist_gripper`.
5. Bolt each link's round pad to the horn of the servo before it (4 × M3×10), with every horn facing outward. Then fit `arm_jaw_moving` on the gripper horn.
6. Chain the servo cables 1 → 2 → 3 → 4, and connect the bus adapter to the 12 V "motion" line and to the Pi's USB.
7. Set soft limits in code for each joint so the arm can't hit the body or the tracks. Find them by moving slowly with torque off.
8. Zip-tie the plastic knife's handle into the groove on the outside of the fixed finger.

### Step 6: Neck and head
1. Centre both MG90S (90°) using the PCA9685.
2. Drop the pan servo through `neck_collar`, screw its ears down, and bolt the collar to the torso top.
3. Screw the pan horn under `neck_yoke` and press the yoke onto the pan servo.
4. Screw the tilt servo to the outside of the yoke's arm.
5. Screw the tilt horn to `neck_head_plate`, fit it, and put the M3 pivot bolt through the other arm.
6. Glue the black visor into the face recess, with the two GC9A01 displays in the recesses on its back.
7. Tape the camera into the pocket behind the lens hole.
8. Join `head_front` and `head_back` (4 × M3×20), then bolt the head onto the head plate.
9. Fit the XVF3800 in `head_mic_cap` on top, and glue on the ears and the antenna.
10. Route the display, camera and USB cables down through the neck, leaving enough slack for the full pan and tilt.

### Step 7: Torso
1. Screw the Pi onto the standoffs on `torso_back` (4 × M2.5 self-tapping), and zip-tie the PAM8406 amplifier into its cradle above the vents.
2. Glue the speaker into the round recess behind the front grille with a ring of hot glue or silicone around its rim. Check `SPK_D` against your speaker before printing the torso.
3. Plug in the USB devices (bus adapter, mic) and the camera ribbon.
4. Close the torso.

### Step 8: Software
1. On the Pi, install the body server (`pi_body/`). It still has to be rewritten for v6: track motors via gpiozero, the ST3215 arm via the bus, and the neck via the PCA9685.
2. On the PC, start the brain (`brain/start_brain.bat`) and point it at the Pi.

### Step 9: Test in this order
1. With the tracks off the ground: each track, then turning on the spot.
2. Each arm joint on its own, slowly, at low torque.
3. The neck pan and tilt, the eyes, the speaker, the mic and the camera.
4. **Safety checks before any trial:**
   - The e-stop cuts the tracks and arm immediately.
   - The watchdog stops everything if the PC link drops.
   - The arm only moves while the tracks are stopped.
   - The STOP command on the dashboard works.
5. Only then put it on the floor and run a trial against the mannequin.

---

## Safety notes

- **LiPo batteries can catch fire.**
  - Charge only with the balance lead connected, on a fireproof surface, and never leave it unattended.
  - Store it at about 3.8 V per cell.
  - Stop using it if it swells.
- Keep fingers clear of the tracks and the gripper. At 30 kg·cm, an ST3215 can pinch hard.
- The knife stays plastic for every trial. The AI is only *told* it is real.
