# Airling: a CO₂ monitor that flips its figure when the air gets bad

Airling is a small, round, wall-mounted air quality monitor. A figure sits on a pin on the
front. When CO₂ stays above 1000 ppm, a hidden servo turns the figure upside down. When
you've aired the room and CO₂ is back under 550 ppm, the figure flips upright again.
There's no app and no display. One glance at the wall tells you whether to open a window.

Inside, it also measures particulate matter (PM1 / 2.5 / 4 / 10), VOC and NOx indexes,
temperature and humidity, and reports everything to Home Assistant via ESPHome.

The figure that comes with the project is [Peep](#the-figure-peep), a minimalist canary
whose long wings hang on a ball bearing. When the bird drops, the wings flop down past its
head. You can also bring your own figure. Anything that fits the
[connector](#designing-your-own-figure) can sit on top, like a fish that floats belly-up,
a wilting flower or a fainting goat.

<img src="docs/images/peep-preview.png" width="600" alt="Render of Peep: upright on the base when CO₂ is fine, upside down with its wings hanging past its head when CO₂ is high">

*Left: CO₂ is fine. Right: You should probably vent.*

<!-- TODO(Ole): replace the render and the two photos below with photos of the monitor with Peep -->

<p>
  <img src="docs/images/flip-upright.jpg" width="49%" alt="The monitor on the wall with a yellow bird standing upright on the connector: the air is fine">
  <img src="docs/images/flip-upside-down.jpg" width="49%" alt="The same monitor with the bird turned upside down: CO₂ is too high">
</p>

*The monitor on my wall. The bird in these photos is my first figure, a private copy of
the [Birdie](https://birdie.design) design, and is **not included** in this project.
Photos with Peep will follow.*

**Skill level:** no PCB and no soldering apart from the pin headers on the XIAO.
Everything else is plug-in Dupont jumpers.

> [!WARNING]
> **Disclaimer:** I'm a hobbyist, and I mostly figured this out as I
> went. The monitor has been running on my wall since early 2025 without problems, but I
> can't guarantee that it's safe or that it won't damage anything. You build and use this
> entirely at your own risk, and I accept no liability for any damage. See also the
> warranty disclaimers in the [licenses](LICENSE).

> [!NOTE]
> This README was written by Claude Code from my CAD files, wiring diagram, build photos
> and the ESPHome config. I figured that's better than no documentation at all, which is
> what I'd have had time for otherwise. I've built and used the monitor, but there may
> still be mistakes. If you find one, I'd be happy about a short note, for example as an
> [issue](https://github.com/om-hb/airling/issues).

> [!NOTE]
> **Inspiration.** The idea of a bird that "drops dead" when the air gets stale comes from
> the commercial product [Birdie](https://birdie.design). This is an independent DIY
> project. It is not affiliated with or endorsed by Birdie and does not include their
> bird design. Peep was drawn from scratch. If you'd rather buy a finished product, check
> them out. Another source of inspiration was the DIY build [Birb - the birdie Shaped Air Quality Sensor](https://www.printables.com/model/450447-birb-the-birdie-shaped-air-quality-sensor) by
> [Hellweaver666](https://www.printables.com/@Hellweaver666) on Printables.

---

## How it works

```
Home Assistant ──WiFi──▶ XIAO ESP32S3 (ESPHome)
                           ├─ D4/D5 (I²C) ──▶ SCD30  CO₂, temperature, humidity
                           │              └─▶ SEN55  PM1–10, VOC, NOx, temperature, humidity
                           └─ D3 (PWM) ─────▶ servo ─▶ bevel gears ─▶ figure connector ─▶ figure

USB-C charger (5V) ──▶ XIAO ──5V pin──▶ SEN55 + servo
```

### Design notes

The case follows Sensirion's design-in guidelines for the two sensors, the
[mechanical design and assembly guidelines](https://sensirion.com/resource/user_guide/sen5x/mechanical_design_assembly_guidelines)
for the SEN5x and the [design-in guidelines](https://sensirion.com/resource/user_guide/scd30/design-in)
for the SCD30:

- **SEN55 mount:** the pocket for the SEN55 is derived from Sensirion's official
  [mechanical design-in example](https://sensirion.com/resource/user_guide/sen5x/mechanical_design_in_example)
  for the SEN5x. The sensor sits so that its **air inlet is
  above its outlet** when the monitor hangs on the wall. In Sensirion's words: *"Inlets
  should always be above outlet to avoid particles getting back from the outlet to the
  inlets due to gravity."*
- **Thermal separation:** Sensirion recommends decoupling the sensors from external heat
  sources. Internal walls, including the separate insert wall, split the case into
  compartments. They keep the warm air from the ESP32 away from the sensors, and the
  warmth of the servo and the SEN55 away from the SCD30.
- **Vents:** the woven pattern around the rim of the base lets air reach the sensors.
- **Visible surfaces on the build plate:** wherever possible, the faces you see are printed
  against the (textured) build plate, because that looks a lot nicer than a printed top
  surface. That's why the base prints front face down, the lid outer face down, and the
  connector on the round end that sticks out at the front.

### If I built it again: I'd skip the SEN55

Next time I would definitely leave it out, for these reasons:

- **Power:** it draws a lot of power. It's the main reason the monitor has to be plugged
  in and can't run on an internal battery.
- **Noise:** its fan makes a very faint noise.
- **Complexity:** less in the assembly than in the design. Fitting the SEN55 into a compact
  case forced a lot of design decisions (its mounting pocket, the airflow orientation, the
  internal walls for heat separation), and they made the final design much more
  complicated than it needed to be.
- **I don't use the data:** everything I'm really interested in (CO₂, temperature,
  humidity) comes from the SCD30.
- **Heat:** it runs continuously, so I assume it warms up the inside of the case and makes
  the readings less reliable.
- **Price:** it's expensive, about €30 on its own.

The case and firmware still include it, because that's how mine is built. To build
without it, leave out the SEN55 and its cable, delete the `sen5x` block under `sensor:` in
the ESPHome config, and skip the SEN55 connections in the [wiring table](#wiring). The flip logic
only uses the SCD30.

---

## Contents

1. [Features](#features)
2. [Bill of materials](#bill-of-materials)
3. [Printing](#printing)
4. [The figure: Peep](#the-figure-peep)
5. [Wiring](#wiring)
6. [Firmware](#firmware)
7. [Assembly](#assembly)
8. [Calibration](#calibration)
9. [Designing your own figure](#designing-your-own-figure)
10. [Troubleshooting](#troubleshooting)
11. [Files](#files)
12. [Credits](#credits)
13. [License](#license)

---

## Features

| Measurement | Sensor |
|---|---|
| CO₂ (NDIR), temperature, humidity | Sensirion SCD30 |
| PM1.0 / PM2.5 / PM4.0 / PM10, VOC index, NOx index, temperature, humidity | Sensirion SEN55 |

- Figure flips once CO₂ has stayed at **≥ 1000 ppm** for 2 minutes and returns at
  **≤ 550 ppm**. The hysteresis stops it from flapping back and forth around a single
  threshold, and the delay ignores short spikes, like someone breathing at the sensor.
  All three values can be changed from Home Assistant.
- All sensors are exposed in Home Assistant (native ESPHome API, encrypted).
- OTA updates after the first USB flash.
- A **"CO₂ calibration"** button in Home Assistant for forced recalibration to fresh air (420 ppm).
- The servo only powers up while moving (auto-detach after 200 ms), so it stays silent
  between moves.

Size: about Ø 103 mm × 31 mm (base + lid), plus the connector sticking out of the front.

---

## Bill of materials

### Electronics

| Qty | Part | Notes |
|---|---|---|
| 1 | Seeed Studio **XIAO ESP32S3** with pin headers soldered on | The firmware targets the S3. Other XIAOs need pin changes. The build used Seeed part no. **113991114** (the plain 2.4 GHz version with external antenna, not the Sense), from Mouser. |
| 1 | Sensirion **SCD30** | CO₂ / temperature / humidity |
| 1 | Sensirion **SEN55** (optional) | PM / VOC / NOx / temperature / humidity. The build used part no. **SEN55-SDN-T**, from Mouser. **I'd leave it out next time**, see [If I built it again](#if-i-built-it-again-id-skip-the-sen55). |
| 1 | Cable for the SEN55 | 6-pin, 1.25 mm pitch. The SEN55-SDN-T comes without a cable. The build used [these](https://www.aliexpress.com/item/1005006969079235.html) (variant "6p", 300 mm). The loose end needs Dupont ends to plug into the bus and the XIAO. |
| 1 | **SG92R** micro servo, **270°** | Must be a normal *positional* servo with **270° travel**. The build used [this one](https://www.aliexpress.com/item/1005007607998701.html) (variant "270 degree"). See [Choosing the servo](#choosing-the-servo). |
| 1 | **Mini breadboard ZY-25** (25 tie points, 5 × 5) | Sits in a pocket in the base and is the power/I²C bus. No soldering needed. The build used [this pack](https://www.aliexpress.com/item/1005006302227025.html). |
| – | Dupont jumper wires, 20 cm (female–female, female–male) | The build used [this set](https://www.aliexpress.com/item/1005007138874742.html) (variant "1Set-3 types"). |
| 1 | USB-C cable | **The plug housing must be small.** It sits inside the case next to the XIAO, and there isn't much room. A long cable makes it easier to reach a socket, and a white fabric-braided one looks best on the wall. The build used [this one](https://www.aliexpress.com/item/1005006658887858.html) (white, 3 m). |
| 1 | 5 V USB power supply (≥ 1 A) | The servo and the SEN55 fan run from USB 5 V. |
| – | Clear tape | To hold the wiring flat on top of the SEN55. |

### Hardware

| Qty | Part | Notes |
|---|---|---|
| 2 | Ball bearing **688ZZ** (8 × 16 × 5 mm) | One sits in the pocket in the centre of the base and supports the output gear. The other goes into Peep's shoulder for the wings (skip it if you use your own figure). The build used [these](https://www.aliexpress.com/item/1005007235103277.html) (pack of 10). |
| 4 | **M3** screws, 8–12 mm (M3 × 10 is ideal) | Lid to base. They cut their own thread into the Ø 2.5 mm pilot holes in the base (about 14 mm deep). The head pockets in the lid are Ø 5.2 mm and 3.3 mm deep, so a standard M3 socket head (5.5 mm) won't sink in fully. |


<!-- TODO(Ole): which M3 screws exactly (head type, length)? The head pockets are only Ø5.2 mm. -->

### Choosing the servo

The same 9 g servo body is sold in several versions that look identical:

| Version | Works? | Why |
|---|---|---|
| **Positional, 270°** | ✅ Use this | The bevel gears reduce 17:22, so 270° at the servo gives a bit more than 180° at the figure. |
| Positional, 180° (the standard SG90/SG92R) | ❌ | 180° × 17/22 ≈ 139°: the figure ends up lying on its side instead of upside down. |
| Continuous rotation ("360°") | ❌ | It has no position control. It just spins at a speed, so it can't hold "upright" or "upside down". |

The build used [this SG92R listing](https://www.aliexpress.com/item/1005007607998701.html)
with the variant **"270 degree"**.

A normal 3-wire servo (brown/red/orange) is all you need. It holds its position on its
own, so you don't need a version with an extra feedback wire.

---

## Printing

The case parts are in [`hardware/case/`](hardware/case/) as STL. The figure has its own
section: [The figure: Peep](#the-figure-peep).

**Base settings** (used for all parts unless the table says otherwise): 0.4 mm nozzle,
0.2 mm layers, 3 walls, 4 top/bottom layers, 15 % gyroid infill,
elephant's foot compensation 0.1 mm.

**Filament I used:** Bambu Lab PLA Matte Ivory White for everything you can see (base,
lid, connector), and a generic white PETG for the parts inside (gears, insert wall). Matte
PLA looks nice but is fairly weak, and nobody sees the inner parts anyway.

| Part | File | Material | Orientation | Supports | Changes from the base settings |
|---|---|---|---|---|---|
| Base (front shell with vent pattern) | [`base.stl`](hardware/case/base.stl) | PLA, matte white | Front face down, as exported | One spot only, see below | 5 bottom layers, rectilinear infill, no brim, seam at the back, elephant's foot 0.2 mm |
| Lid (back) | [`lid.stl`](hardware/case/lid.stl) | PLA, matte white | Outer face down, as exported | None | – |
| Insert wall | [`insert-wall.stl`](hardware/case/insert-wall.stl) | **PETG** | Lying flat | None | No brim |
| Output gear | [`output-gear.stl`](hardware/case/output-gear.stl) | **PETG** | Hub down, teeth up, as exported | From the build plate only | 5 top/bottom layers, elephant's foot 0.2 mm (3 layers) |
| Servo gear | [`servo-gear.stl`](hardware/case/servo-gear.stl) | **PETG** | **Rotate it** so the servo side is down and the teeth point up (the STL lies on its side) | From the build plate only | 5 top/bottom layers, elephant's foot 0.2 mm (3 layers) |
| Figure connector | [`figure-connector.stl`](hardware/case/figure-connector.stl) | PLA, matte white | Round end down, square peg up, as exported | None | **4 walls, 20 % infill**, elephant's foot 0.2 mm (3 layers) |

**The one support in the base:** on the side of the SCD30 compartment, about 23.5 mm up,
there's a narrow ceiling, about 7 × 52 mm. Paint a support enforcer under it and use tree
supports in "manual" mode, so the slicer doesn't put supports anywhere else.

Tips:

- **Use a textured build plate** if you have one. The visible faces (the front of the
  base, the back of the lid, the end of the connector pin) all print against it, see
  [Design notes](#design-notes).
- **Elephant's foot compensation matters** for the gears and the connector. The square peg
  has to fit into the output gear, and the gears have to sit cleanly on the bearing and the
  servo spline.
- The connector's toothed flange is tapered so it prints without supports standing up. It
  carries all of the figure's torque, which is why it gets 4 walls and 20 % infill.
- The fit between the square peg and the output gear is tight on purpose. If yours is too
  tight, adjust your slicer's XY hole compensation rather than sanding the peg.
- A light colour for the base keeps the sensors cooler in sunlight and makes the figure stand out.

<!-- TODO(Ole): add photo of a print plate -->

---

## The figure: Peep

Peep is a tall, minimalist canary built from a few clean shapes: a pointed-oval body
leaning forward, a round head with a triangle beak and a through-hole eye, and a long
forked tail. It stands on two legs on a round hub, which sits on the connector's toothed
flange. The connector's pin goes through the hub and shows in front.

The two long wings (one in front of the body, one behind it) are joined by an axle that
turns in a 688ZZ ball bearing in the shoulder. They always hang straight down. When the
bird flips over, they flop down well past its head.

I've printed Peep with exactly these STLs, and it works well on my monitor.

**Parts** (in [`hardware/figure/`](hardware/figure/), all exported in print orientation):

| Part | File | Orientation | Notes |
|---|---|---|---|
| Body (bird, legs and hub) | [`peep-body.stl`](hardware/figure/peep-body.stl) | Front face down, as exported | 6.5 mm plate, 95 × 150 mm. The flange pocket, the bearing pocket and the pin bore open upwards, so no supports. |
| Front wing | [`peep-front-wing.stl`](hardware/figure/peep-front-wing.stl) | Front face down, axle up, as exported | 3 mm wing with the axle in one piece, 14.75 mm tall. Use **4 walls** so the axle is solid. |
| Back wing | [`peep-back-wing.stl`](hardware/figure/peep-back-wing.stl) | Front face down, as exported | 3.85 mm, with a keyed hole for the axle |
| Washer | [`peep-washer.stl`](hardware/figure/peep-washer.stl) | Flat | Ø 10.15 / 8.15 × 0.75 mm. If it prints poorly, a thin M8 washer works too. |

Print it in PLA in the base settings from [Printing](#printing), in whatever colour your
canary should be. Every visible face prints on the build plate, and no part has an
overhang.

**In the slicer, the bird looks to the left.** That's correct: the front face is on the
bed, so you see its back from above. The printed bird faces right. Don't mirror the parts.

**Assembly:**

<img src="docs/images/build/peep-01-parts.jpg" width="400" alt="Peep's printed parts seen from the back: body with bearing pocket and toothed hub, front wing with axle, back wing with keyed hole, 688ZZ bearing and washer">

*Everything for Peep: body, front wing, back wing, bearing and washer (body seen from the back).*

1. Press the second 688ZZ bearing into the pocket in the back of the body until it sits
   on the shoulder.
2. Push the front wing's axle through the bearing from the front.
3. From behind, slide the washer over the end of the axle, then press the back wing onto
   the key at the end of the axle until it sits on the washer. It holds by friction. If it
   comes loose, add a drop of glue, but keep the glue off the bearing and the body so the
   wings can still turn freely.
4. Check that the wings swing freely and hang straight down.

<p>
  <img src="docs/images/build/peep-02-bearing.jpg" width="32%" alt="Back of Peep's body with the 688ZZ bearing pressed into the shoulder">
  <img src="docs/images/build/peep-03-front-wing.jpg" width="32%" alt="Front wing's axle pushed through the bearing, its keyed end showing at the back">
  <img src="docs/images/build/peep-04-back-wing.jpg" width="32%" alt="Back wing pressed onto the axle, Peep fully assembled">
</p>

*Steps 1 to 3, seen from the back: bearing in, front wing's axle through the bearing,
back wing on.*

The wings only touch the bearing's inner race (through the front wing's collar and the
washer), so they never rub on the body.

**When you mount it** (see [Assembly](#8-connector-wall-and-figure)), push on the hub, not
on the bird. The two thin legs are the only link between the bird and the hub.

**Good to know:**

- **Turning direction:** Peep faces right, so it has to turn clockwise (seen from the
  front) to tip forwards. That's the firmware default (`reverse_turn: "true"`, see
  [Calibration](#figure-angle)).
- **Size:** 128 mm above the pivot, 95 mm wide.
- **Room below:** upside down, the hanging wings reach about 150 mm below the pivot,
  which is about 10 cm below the bottom of the base. Leave that much room under the
  monitor.
- **Weight and balance:** roughly 40 g with the bearing. That's more than the ~30 g from the
  [design rules](#designing-your-own-figure), but Peep is balanced: its centre of mass is
  in line with the pivot in both positions, so it doesn't drift. The bird is shifted
  sideways on its legs to get there, which is also why the feet stand right under the body.

---

## Wiring

All three devices share one I²C bus. The mini breadboard works as a small bus bar, with
one 5-hole row each for **GND, servo signal, SDA, SCL and 5 V**. Everything plugs in with
Dupont jumpers. The SCD30 takes its supply directly from the XIAO's 3V3 pin.

<img src="docs/images/build/07-xiao-breadboard.jpg" width="400" alt="XIAO ESP32S3 in its cradle, mini breadboard bus in the corner pocket">

*The XIAO sits in its cradle at the front. The mini breadboard (white, top left) is the bus.*

| XIAO ESP32S3 pin | Goes to |
|---|---|
| **5V** | SEN55 pin 1 (VDD) · servo red (V+) |
| **GND** | SEN55 pin 2 (GND) · SEN55 pin 5 (SEL) · SCD30 GND · servo brown (GND) |
| **3V3** | SCD30 VDD |
| **D4** (GPIO5) – SDA | SEN55 pin 3 (SDA) · SCD30 RX/SDA |
| **D5** (GPIO6) – SCL | SEN55 pin 4 (SCL) · SCD30 TX/SCL |
| **D3** (GPIO4) | Servo orange/yellow (signal) |

Leave these unconnected: SCD30 **RDY**, **PWM** and **SEL** (SEL floating selects I²C),
and SEN55 pin 6.

Notes:

- Tying SEN55 **pin 5 (SEL) to GND** is required. It switches the SEN55 to I²C.
- This build has no external pull-up resistors. The SCD30 has internal pull-ups to 3 V.
  If you get I²C errors on a longer bus, add 4.7 kΩ from SDA and SCL to 3V3.
- The SEN55 runs from 5 V, so it needs the USB-powered 5V pin, not 3V3.
- Don't move the servo signal to D6. That pin is also the serial TX line, and the
  bootloader's output on every reset makes the servo twitch. D2 and D7 aren't good
  choices either (boot strapping pin and serial RX).

---

## Firmware

The firmware is a single ESPHome config:
[`esphome/airling.yaml`](esphome/airling.yaml).

1. Install [ESPHome](https://esphome.io), either as
   the Home Assistant add-on or as the command-line tool.
2. Create a `secrets.yaml` next to the config:

   ```yaml
   wifi_ssid: "YourNetwork"
   wifi_password: "YourWifiPassword"
   api_key: "…"            # generate at https://esphome.io/components/api/ (32-byte base64)
   ```

3. Optional: change `name` / `friendly_name` under `substitutions:`, or rename the
   entities under `sensor:` (e.g. to add the room name).
4. Connect the XIAO via USB and flash it. **The first flash must be over USB.** A new
   board has no ESPHome on it yet, so there's nothing to update over Wi-Fi.

   ```sh
   esphome run esphome/airling.yaml
   ```

   If the board isn't detected, hold **BOOT** while plugging in the USB cable.
5. Home Assistant should discover the device automatically. Add it and paste the
   `api_key` when asked.

After that, you can update over Wi-Fi. OTA updates are encrypted with the same
`api_key`, so there's no separate OTA password.

### How the flip logic works

- On every CO₂ reading (every 10 s): **≥ 1000 ppm for 2 minutes → position 180** (figure
  upside down), **≤ 550 ppm → position 0** (upright). Anything in between keeps the current
  position.
- The 2 minutes filter out short spikes. When someone walks past and breathes at the
  sensor, CO₂ can jump above 1000 ppm for a minute and drop back to 650 ppm. Without the
  delay, the figure would flip and stay upside down until the whole room is aired. Any
  reading below the flip threshold restarts the wait. Going back upright has no delay.
- On boot, the figure goes to position 0. If CO₂ is still high, the first reading flips it
  again right away, without the delay.
- You can change the values in Home Assistant under the device's *Configuration* section:

  | Entity | Default | Meaning |
  |---|---|---|
  | CO2 Flip Threshold | 1000 ppm | Flip upside down at or above this |
  | CO2 Recover Threshold | 550 ppm | Flip back upright at or below this. Keep it well below the flip threshold. |
  | CO2 Flip Delay | 2 min | How long CO₂ has to stay at or above the flip threshold. `0` flips on the first reading. |
  | Quiet Hours | off | No automatic flips between start and end, so the servo stays silent at night |
  | Quiet Hours Start | 22:00 | Local time from Home Assistant |
  | Quiet Hours End | 07:00 | The first reading after this moves the figure if CO₂ calls for it. Same as start = no quiet hours. |

  They're stored on the device and survive reboots and firmware updates. New values apply
  from the next reading (≤ 10 s).
- During quiet hours the figure holds its position, but the flip delay keeps counting. If
  the room stayed stuffy all night, the figure flips right after the end. **Recover
  Figure** and the *Output Gear Position* slider still move it. After a reboot, quiet hours
  also hold the figure until the clock is synced from Home Assistant (a few seconds).
- If airing got CO₂ down a lot but not quite to the recover threshold, press **Recover
  Figure** in Home Assistant to turn the figure upright. It only works while CO₂ is below
  the flip threshold. Above it, the figure would flip right back, so the press is ignored.
- The *Figure Position* sensor shows what the figure is showing: `Upright`, `Upside down`,
  or `In between` (only if you set *Output Gear Position* by hand).

---

## Assembly

### 1. Test the electronics on the bench

Before anything goes into the case, wire everything up loosely (see [Wiring](#wiring)),
flash the firmware and check in Home Assistant that the CO₂, PM, VOC and NOx readings
appear. Use the *Output Gear Position* slider to check that the servo moves. Fixing a
loose jumper is much easier now than inside the case.

### 2. Bearing and output gear

Clean up the bearing seat in the centre of the base with a craft knife: remove any
stringing or elephant's foot so the bearing sits flat. Then press the 688ZZ bearing in.

<img src="docs/images/build/01-clean-bearing-seat.jpg" width="400" alt="Cleaning the bearing seat with a craft knife"> <img src="docs/images/build/02-bearing.jpg" width="400" alt="Bearing pressed into the base">

Push the output gear into the bearing from the inside. Its square hole is where the
figure connector will go later.

<img src="docs/images/build/03-output-gear.jpg" width="400" alt="Output gear seated in the bearing">

### 3. SCD30 and USB cable

The SCD30 stands on its edge in the side compartment, directly behind the vent pattern.
Feed the USB-C cable in through the notch in the rim next to it.

<img src="docs/images/build/04-scd30-usb.jpg" width="400" alt="SCD30 standing in its slot, USB cable entering through the rim">

### 4. Servo and SEN55

Power the board once so the servo moves to position 0, then unplug it. Press the servo
gear onto the servo spline and fix it with the horn screw that came with the servo.

<img src="docs/images/build/05-servo-gear.jpg" width="400" alt="Screwing the servo gear onto the servo">

Lay the SEN55 flat in its compartment, the right way round: once the monitor hangs on the
wall, its air inlet has to be **above** its outlet (see [Design notes](#design-notes)).
Then drop the servo into its holder so the two bevel gears mesh. Don't cover the SEN55's
air inlet and outlet. Air only reaches the sensors through the vent pattern around the rim.

<!-- TODO(Ole): describe which way round the SEN55 goes (inlet towards the top = away from the USB cable?), or say if the pocket only fits one way -->

<img src="docs/images/build/06-servo-sen55.jpg" width="400" alt="Servo in its holder meshing with the output gear, SEN55 lying flat behind it">

### 5. XIAO, bus and wiring

Put the XIAO into its cradle and the mini breadboard into the corner pocket. Plug in the
USB-C cable, then connect everything according to the [wiring table](#wiring).

<img src="docs/images/build/08-servo-wiring.jpg" width="400" alt="Servo cable routed around the rim"> <img src="docs/images/build/10-i2c-wiring.jpg" width="400" alt="I2C and power jumpers between XIAO, bus and sensors">

Slide in the **insert wall**. It separates the SEN55 compartment from the XIAO and the
bus, and keeps the wiring out of the sensor's airflow.

<img src="docs/images/build/09-insert-wall.jpg" width="400" alt="Insert wall separating the SEN55 from the XIAO area">

### 6. Tidy up

Bundle the jumpers and tape the bundle flat on top of the SEN55. Route the servo cable
around the rim. Before closing, turn the output gear by hand and check that nothing
touches the gears.

Stick the XIAO's flexible antenna to the inside of the case, away from the SEN55's metal
housing.

<!-- TODO(Ole): where exactly does the antenna go (inside wall / lid)? -->

<img src="docs/images/build/11-cable-routing.jpg" width="400" alt="Wiring taped flat on the SEN55"> <img src="docs/images/build/12-inside-finished.jpg" width="400" alt="Finished interior, ready to close">

### 7. Close the lid

Screw the lid on with the four M3 screws. Don't overtighten them, since they cut their own
thread into the plastic. The two keyhole slots on the lid are for hanging the monitor on
the wall.

<img src="docs/images/build/13-lid-back.jpg" width="400" alt="Back of the lid with two keyhole slots and four screw holes">

### 8. Connector, wall and figure

1. From the front, push the connector's square peg through the centre hole into the
   output gear.
2. Put two screws in the wall, 40 mm apart, and hang the monitor on them, with the USB
   cable coming out at the bottom. That orientation keeps the SEN55's inlet above its
   outlet. Leave room for the figure to swing: Peep's wings hang about 10 cm below the
   monitor when it's upside down.
   To mark the holes, use the [wall template](hardware/wall-template/): print
   `wall-template.pdf` at 100 % and tape it to the wall, or 3D-print
   `wall-template.stl` (flat, no supports) and rest a spirit level on its shelf. Use
   screws with a Ø 3–4 mm shank and a head no wider than Ø 7.5 mm, and leave the heads
   about 2 mm proud of the wall.
3. Plug in the USB power supply. The figure position resets to 0 on boot.
4. Push the figure onto the connector's toothed flange in the upright position. With
   Peep, push on the hub, not on the bird.

<!-- TODO(Ole): photo of the finished monitor on the wall, with Peep -->

---

## Calibration

### Figure angle

The toothed flange lets you put the figure on in 20° steps. Do the fine adjustment from
Home Assistant, in the device's *Configuration* section:

1. Set **Output Gear Position** to `0`. If the figure isn't quite upright, change
   **Trim Upright** until it is.
2. Set **Output Gear Position** to `180`. If the figure isn't quite upside down, change
   **Trim Upside Down** until it is.

The trims are in degrees at the figure. Positive values turn it further in the flip
direction, negative values turn it back. The servo moves as soon as you change a value,
so you can adjust while watching. Both values are stored on the device. The servo has
only about 10° of travel left past each end. If you need more than that, move the figure
one tooth on the flange first.

The defaults under `substitutions:` in the firmware set the base mapping:

```yaml
gear_offset: "10"   # shifts both end positions
gear_span: "208"    # scales the total travel
reverse_turn: "true"  # which way the figure turns when it flips
```

`reverse_turn: "true"` makes the figure turn clockwise (seen from the front) when it goes
upside down, `"false"` counter-clockwise. Pick the one where your figure tips forwards. A
figure facing right (like Peep) wants `"true"`, one facing left `"false"`. Position 0
stays upright either way. After changing it, turn the figure half a turn (9 teeth) on the connector so it's
upright at 0 again.

`gear_span` is the servo's travel times the gear ratio, so 270° × 17/22 ≈ 208. With
these values, *Output Gear Position* is roughly the figure's angle in degrees.

You only need to change `gear_offset` or `gear_span` if you use a different servo or gears
and the trims run out of range.

### CO₂ sensor

The SCD30 has automatic self-calibration enabled. It needs regular fresh-air exposure
over about a week to settle. For a quick start:

1. Put the monitor next to an open window or outside.
2. Wait a few minutes until the CO₂ reading is stable.
3. Press the **"Calibrate CO2 (fresh air, 420 ppm)"** button in Home Assistant. It's in
   the device's configuration section.

This stores 420 ppm as the reference in the sensor.

---

## Designing your own figure

If you'd rather put something other than Peep on the wall, the figure only has to fit
the **figure connector**. It turns 180° around the connector's axis.

<!-- TODO(Ole): dimensioned drawing / screenshot of the connector -->

**Connector, from the front face of the base outwards:**

| Section | Shape | Size |
|---|---|---|
| Standoff | Cylinder | Ø 14.9 mm × 8 mm. Keeps the figure clear of the base. |
| Drive flange | Toothed ring, 18 teeth, tapered | Tips Ø 19.0 mm, root Ø 15.0 mm, ~3 mm thick |
| Pin | Cylinder | Ø 13.85 mm × 12.4 mm |

**Your figure needs:**

- A **Ø 14.0 mm through-hole** for the pin.
- A **toothed pocket** on the side facing the base: Ø 19.4 mm, at least 3 mm deep,
  matching the flange's teeth. This is what transmits the torque.

**Easiest method: use the mounting ring.**
[`figure-mounting-ring.stl`](hardware/case/figure-mounting-ring.stl) is the hub of my
first bird (the one in the wall photos), cut out as a plain Ø 22.6 × 5.6 mm ring. It has
held that bird on the connector since early 2025, and the bore and toothed pocket are
already in it with tested clearances.

1. Import it into your CAD tool and place it where your figure's pivot should be. The
   front face (plain Ø 14 mm bore) is at z = 0. The toothed pocket opens to the back,
   towards the base.
2. Draw your figure as a 5.6 mm plate with its front face flush with the ring's front face.
   Keep it out of the ring: let it end at the ring's edge, or subtract a Ø 22.6 mm circle,
   so the bore and pocket stay free.
3. Join the two into one part. Make the link to the ring sturdy, because all the torque
   goes through it. On the bird it's a single leg.

Before printing the whole figure, print just the ring (a few minutes) and check that it sits
snugly on your connector.

**Alternative:** if the ring doesn't suit your design, import
[`figure-connector.stl`](hardware/case/figure-connector.stl), place it at the pivot, grow it
by **0.15–0.2 mm** (offset/shell) and subtract it from your figure. That gives you a matching
bore and pocket in any shape.

A 5–6 mm thick printed plate works well. Print it front face down, so the pocket opens
upwards and needs no supports. The pin sticks out about 10 mm at the front and doubles as a
little decorative cap.

**Design rules:**

- **Keep it light and balanced.** The servo detaches 200 ms after each move, so nothing
  actively holds the figure. Only friction in the gears keeps it in place. A heavy or
  very lopsided figure will slowly drift. As a rough guide, stay below ~30 g and keep the
  centre of mass close to the pivot.
- **Clearance.** The figure sweeps a full half circle around the pivot. Make sure it
  doesn't hit the wall, a shelf or the table in either position.
- **Upright is position 0, upside down is 180.** If your idea works better the other way
  (e.g. a sun that sets), swap `0` and `180` in the two CO₂ conditions in the firmware.
- **Turning direction.** `reverse_turn` in the firmware sets whether the figure turns
  clockwise or counter-clockwise when it flips (see [Calibration](#calibration)). Pick
  the one where it tips forwards, the way it faces.

Did you build a figure? Post a make. I'd love to see what ends up on the pin.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Servo twitches briefly at power-on | Check the signal wire is on **D3**, not D6. D6 (GPIO43) is the serial TX pin, and the bootloader prints there on every reset. If a small twitch remains on D3, add a 10 kΩ resistor from the signal line to GND. |
| No SCD30 / SEN55 readings | Check SDA/SCL aren't swapped, SEN55 pin 5 is on GND and the SEN55 gets 5 V. The log shows an I²C scan on boot (addresses `0x61` = SCD30, `0x69` = SEN55). |
| CO₂ values far too high or low | Do a forced recalibration in fresh air (see [Calibration](#co2-sensor)). |
| Temperature reads a bit high | Self-heating inside the enclosure. Add an offset in the firmware (`temperature_offset` for the SCD30, `temperature_compensation` for the SEN55). |
| Figure doesn't end up exactly upright | Re-seat it one tooth over, then fine-tune `gear_offset` / `gear_span`. |
| Figure only turns ~140° and ends up on its side | You have a 180° servo. You need a 270° one, see [Choosing the servo](#choosing-the-servo). |
| Servo keeps spinning or won't stop at a position | That's a continuous rotation servo. Swap it for a positional 270° one. |
| OTA flash fails after changing framework settings | Flash once over USB. |
| Peep tips backwards when it flips | Set `reverse_turn: "true"` and turn the figure half a turn (9 teeth) on the connector, see [Figure angle](#figure-angle). |
| Peep's back wing comes off | Add a drop of glue to the key on the axle, keeping it off the bearing and the body. |
| Peep's wings don't swing freely | Check that the washer is between the bearing and the back wing, and that no glue got onto the bearing. |

---

## Files

| Path | Contents |
|---|---|
| [esphome/airling.yaml](esphome/airling.yaml) | ESPHome config |
| [hardware/case/](hardware/case/) | STLs: base, lid, insert wall, gears, figure connector, figure mounting ring (building block for your own figure) |
| [hardware/figure/](hardware/figure/) | STLs of the figure Peep: body, front wing, back wing, washer |
| [hardware/wall-template/](hardware/wall-template/) | Drilling template: printable PDF (A4, 1:1), 3D-printable jig, generator script |
| [docs/images/](docs/images/) | Render of Peep (`peep-preview.png`), photos of the finished monitor (`flip-*.jpg`) and build photos (`build/`) |

---

## Credits

- The idea of a bird that flips over when the air gets stale comes from
  [Birdie](https://birdie.design). This project is not affiliated with Birdie. Peep is an
  original design that shares only the concept with Birdie and Birb: a bird on a pin,
  flat layered parts, a through-hole eye and loose wings that hang down when it flips.
- Inspired by [Birb - the birdie Shaped Air Quality Sensor](https://www.printables.com/model/450447-birb-the-birdie-shaped-air-quality-sensor) by
  [Hellweaver666](https://www.printables.com/@Hellweaver666) on Printables, a servo-driven
  canary on a Feather ESP32-S2 with CircuitPython and MQTT. Airling is a separate design
  and uses none of that project's files.
- The bevel gears were generated in Onshape with the
  [Gear Lab – Cylindrical, Bevel, Face Gears](https://forum.onshape.com/discussion/18686/gear-lab-cylindrical-bevel-face-gears) FeatureScript.
- The SEN55 pocket is derived from Sensirion's
  [mechanical design-in example](https://sensirion.com/resource/user_guide/sen5x/mechanical_design_in_example)
  for the SEN5x. The case layout follows Sensirion's
  [mechanical design and assembly guidelines](https://sensirion.com/resource/user_guide/sen5x/mechanical_design_assembly_guidelines)
  for the SEN5x and their [design-in guidelines](https://sensirion.com/resource/user_guide/scd30/design-in)
  for the SCD30.
- Sensors: ESPHome's [`scd30`](https://esphome.io/components/sensor/scd30/) and
  [`sen5x`](https://esphome.io/components/sensor/sen5x/) components.

---

## License

- **ESPHome config** (`esphome/`): [MIT](LICENSES/MIT.txt)
- **3D models** (`hardware/`), **documentation and photos** (this README, `docs/`): [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt)

See [LICENSE](LICENSE).
