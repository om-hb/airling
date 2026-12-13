# Airling: a CO₂ monitor that flips its figure when the air gets bad

Airling is a small, wall-mounted air quality monitor. A figure sits on a pin on the
front. When CO₂ gets too high, a hidden servo turns the figure upside down. When you've
aired the room, the figure flips upright again. Anything that fits the
[connector](#designing-your-own-figure) can be the figure, like a bird whose wings flop
down past its head, a fish that floats belly-up, a wilting flower or a fainting goat.
There's no app and no display. One glance at the wall tells you whether to open a window.

Besides CO₂, it measures particulate matter (PM1 / 2.5 / 4 / 10), VOC and NOx indexes,
temperature and humidity, and reports everything to Home Assistant via ESPHome.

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
> project. It is not affiliated with or endorsed by Birdie. If you'd rather buy a finished
> product, check them out.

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
10. [Design notes](#design-notes)
11. [Troubleshooting](#troubleshooting)
12. [Files](#files)
13. [Credits](#credits)
14. [License](#license)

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
- All sensors are exposed in Home Assistant (native ESPHome API).
- OTA updates after the first USB flash.
- A **"CO₂ calibration"** button in Home Assistant for forced recalibration to fresh air (420 ppm).
- The servo only powers up while moving (auto-detach after 200 ms), so it stays silent
  between moves.

Size: about Ø 103 mm × 31 mm (base + lid), plus the connector sticking out of the front.

### How it works

```
Home Assistant ──WiFi──▶ XIAO ESP32S3 (ESPHome)
                           ├─ D4/D5 (I²C) ──▶ SCD30  CO₂, temperature, humidity
                           │              └─▶ SEN55  PM1–10, VOC, NOx, temperature, humidity
                           └─ D3 (PWM) ─────▶ servo ─▶ bevel gears ─▶ figure connector ─▶ figure

USB-C charger (5V) ──▶ XIAO ──5V pin──▶ SEN55 + servo
```

---

## Bill of materials

### Electronics

| Qty | Part | Notes |
|---|---|---|
| 1 | Seeed Studio **XIAO ESP32S3** with pin headers soldered on | The firmware targets the S3. Other XIAOs need pin changes. The build used Seeed part no. **113991114** from Mouser. |
| 1 | Sensirion **SCD30** | CO₂ / temperature / humidity |
| 1 | Sensirion **SEN55** (optional) | PM / VOC / NOx / temperature / humidity. The build used part no. **SEN55-SDN-T**, from Mouser. **I'd leave it out next time**, see [If I built it again](#if-i-built-it-again-id-skip-the-sen55). |
| 1 | Cable for the SEN55 | 6-pin, 1.25 mm pitch. The SEN55-SDN-T comes without a cable. The build used [these](https://www.aliexpress.com/item/1005006969079235.html) (variant "6p", 300 mm). The loose end needs Dupont ends to plug into the bus and the XIAO. |
| 1 | **SG92R** micro servo, **270°** | Must be a normal *positional* servo with **270° travel**. The build used [this one](https://www.aliexpress.com/item/1005007607998701.html) (variant "270 degree"). See [Choosing the servo](#choosing-the-servo). |
| 1 | **Mini breadboard ZY-25** (25 tie points, 5 × 5) | Sits in a pocket in the base and is the power/I²C bus. The build used [this pack](https://www.aliexpress.com/item/1005006302227025.html). |
| – | Dupont jumper wires (female–female, female–male) | – |
| 1 | USB-C cable | **The plug housing must be small.** It sits inside the case next to the XIAO, and there isn't much room. A long cable makes it easier to reach a socket, and a white fabric-braided one looks best on the wall. The build used [this one](https://www.aliexpress.com/item/1005006658887858.html) (white, 3 m). |
| 1 | 5 V USB power supply (≥ 1 A) | The servo and the SEN55 fan run from USB 5 V. |
| – | Clear tape | To hold the wiring flat on top of the SEN55. |

### Hardware

| Qty | Part | Notes |
|---|---|---|
| 2 | Ball bearing **688ZZ** (8 × 16 × 5 mm) | One sits in the pocket in the centre of the base and supports the output gear. The other goes into Peep's shoulder for the wings (skip it if you use your own figure). The build used [these](https://www.aliexpress.com/item/1005007235103277.html) (pack of 10). |
| 4 | **M3** screws, 8–12 mm (M3 × 10 is ideal) | Lid to base. The head pockets in the lid are Ø 5.2 mm and 3.3 mm deep. |


<!-- TODO(Ole): which M3 screws exactly (head type, length)? The head pockets are only Ø5.2 mm. -->

### Choosing the servo

The same 9 g servo body is sold in several versions that look identical:

| Version | Works? | Why |
|---|---|---|
| **Positional, 270°** | ✅ | The bevel gears reduce 17:22, so 270° at the servo gives a bit more than 180° at the figure. |
| Positional, 180° (the standard SG90/SG92R) | ❌ | 180° × 17/22 ≈ 139°: the figure ends up lying on its side instead of upside down. |
| Continuous rotation ("360°") | ❌ | It has no position control. It just spins at a speed, so it can't hold "upright" or "upside down". |

The build used [this SG92R listing](https://www.aliexpress.com/item/1005007607998701.html)
with the variant **"270 degree"**.

A normal 3-wire servo (brown/red/orange) is all you need. It holds its position on its
own, so you don't need a version with an extra feedback wire.

---

## Printing

**Base settings** (used for all parts unless the tables say otherwise): 0.4 mm nozzle,
0.2 mm layers, 3 walls, 4 top/bottom layers, 15 % gyroid infill, elephant's foot
compensation 0.2 mm.

**Filament I used:** Bambu Lab PLA Matte Ivory White for everything you can see (base,
lid, connector), and a generic white PETG for the parts inside (gears, insert wall). Matte
PLA looks nice but is fairly weak, and nobody sees the inner parts anyway.

### Case

The case parts are in [`hardware/case/`](hardware/case/) as STL.

| Part | File | Material | Orientation | Supports | Changes from the base settings |
|---|---|---|---|---|---|
| Base (front shell with vent pattern) | [`base.stl`](hardware/case/base.stl) | PLA, matte white | Front face down | On the top of the SEN55 compartment. Add a support enforcer. | Only one wall on the first layer, 5 bottom layers |
| Lid (back) | [`lid.stl`](hardware/case/lid.stl) | PLA, matte white | Outer face down | None | – |
| Insert wall | [`insert-wall.stl`](hardware/case/insert-wall.stl) | **PETG** | Standing up, on its head, so the larger cut-outs are at the top | None | – |
| Output gear | [`output-gear.stl`](hardware/case/output-gear.stl) | **PETG** | Hub down, teeth up | From the build plate only | – |
| Servo gear | [`servo-gear.stl`](hardware/case/servo-gear.stl) | **PETG** | The servo side is down and the teeth point up | From the build plate only | – |
| Figure connector | [`figure-connector.stl`](hardware/case/figure-connector.stl) | PLA, matte white | Round end down, square peg up | None | – |

Tips:

- **Use a textured build plate** if you have one. The visible faces (the front of the
  base, the back of the lid, the end of the connector pin) all print against it, see
  [Design notes](#design-notes).
- **Elephant's foot compensation matters** for the gears and the connector. The square peg
  has to fit into the output gear, and the gears have to sit cleanly on the bearing and the
  servo spline.

### Figure

The parts of the figure [Peep](#the-figure-peep) are in [`hardware/figure/`](hardware/figure/),
all exported in print orientation.

| Part | File | Orientation | Changes from the base settings |
|---|---|---|---|
| Body (bird, legs and hub) | [`peep-body.stl`](hardware/figure/peep-body.stl) | Front face down | Only one wall on the first layer |
| Front wing | [`peep-front-wing.stl`](hardware/figure/peep-front-wing.stl) | Front face down | Only one wall on the first layer |
| Back wing | [`peep-back-wing.stl`](hardware/figure/peep-back-wing.stl) | Front face down | – |
| Washer | [`peep-washer.stl`](hardware/figure/peep-washer.stl) | Flat | – |

---

## The figure: Peep

Peep is a tall, minimalist canary with wings that hang straight down. When the
bird flips over, they flop down well past its head.

I've printed Peep with exactly these STLs (see [Printing](#figure)), and it works well on
my monitor.

**Assembly:**

<img src="docs/images/build/peep-01-parts.jpg" width="400" alt="Peep's printed parts seen from the back: body with bearing pocket and toothed hub, front wing with axle, back wing with keyed hole, 688ZZ bearing and washer">

*Everything for Peep: body, front wing, back wing, bearing and washer (body seen from the back).*

1. Press the 688ZZ bearing into the pocket in the back of the body until it sits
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
washer and back wing on.*

The wings only touch the bearing's inner race (through the front wing's collar and the
washer), so they never rub on the body.

---

## Wiring

All three devices share one I²C bus. The mini breadboard works as a small bus bar, with
one 5-hole row each for **GND, servo signal, SDA, SCL and 5 V**. Everything plugs in with
Dupont jumpers. The SCD30 takes its supply directly from the XIAO's 3V3 pin.

<img src="docs/images/build/07-xiao-breadboard.jpg" width="400" alt="XIAO ESP32S3 in its cradle, mini breadboard bus in the corner pocket">

*The XIAO sits in its cradle at the front. The mini breadboard is the bus.*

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
5. Home Assistant should discover the device automatically. Add it and paste the
   `api_key` when asked.

After that, you can update over Wi-Fi.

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

### 2. Clean out the SEN55 pocket

With a craft knife, remove the leftover first layers of the support from the SEN55
pocket. Don't skip this: the pocket is a tight fit, and the SEN55 won't slip in
otherwise.

<img src="docs/images/build/01-clean-sen55-pocket.jpg" width="400" alt="Removing the leftover support layers in the SEN55 pocket with a craft knife">

### 3. Bearing and output gear

Press the 688ZZ bearing into the seat in the centre of the base.

<img src="docs/images/build/02-bearing.jpg" width="400" alt="Bearing pressed into the base">

Remove the support from the output gear, then push the gear into the bearing from the
inside. Its square hole is where the figure connector will go later.

<img src="docs/images/build/03-output-gear.jpg" width="400" alt="Output gear seated in the bearing">

### 4. XIAO, bus and USB cable

Put the XIAO into its cradle and the mini breadboard into the corner pocket. Plug in the USB-C cable and lead it out
through the notch in the rim.

<img src="docs/images/build/03a-xiao-usb.jpg" width="400" alt="XIAO in its cradle with the USB-C cable plugged in and leaving through the notch in the rim">

### 5. SCD30

1. Put the SCD30 into its compartment, standing on its edge behind the vent pattern, and
   line up its pins with the pass-through.
2. Slide the Dupont connector in through the pass-through and push it onto the sensor's
   pin header.
3. Pull on the cable to draw the sensor inwards, so the USB cable can be routed behind it.

<img src="docs/images/build/04a-scd30-connector.jpg" width="32%" alt="SCD30 Dupont connector pushed through the pass-through"> <img src="docs/images/build/04-scd30-usb.jpg" width="32%" alt="SCD30 standing in its slot with the connector on its pin header"> <img src="docs/images/build/04b-scd30-usb-routed.jpg" width="32%" alt="SCD30 pulled inwards, USB cable routed behind it">

### 6. SEN55

The SEN55 has to go in at an angle to clear the output gear: push it into its pocket while
also pushing down on it.

Route the cables the SEN55 needs across the top of the sensor and through the pass-through
at the top of the wall. Bundle the extra wire and the unused connectors and store them in
the main compartment.

<img src="docs/images/build/06a-sen55.jpg" width="400" alt="SEN55 seated in its pocket above the output gear, next to the XIAO and the SCD30">

### 7. Servo

Press the servo gear onto the servo spline and fix it with the screw that came with the
servo. Then drop the servo into its holder so the two bevel gears mesh.

<img src="docs/images/build/05-servo-gear.jpg" width="400" alt="Screwing the servo gear onto the servo"> <img src="docs/images/build/06-servo-sen55.jpg" width="400" alt="Servo in its holder meshing with the output gear, SEN55 lying flat behind it">

### 8. Wiring and insert wall

Connect everything according to the [wiring table](#wiring).

<img src="docs/images/build/08-servo-wiring.jpg" width="400" alt="Servo cable routed around the rim"> <img src="docs/images/build/10-i2c-wiring.jpg" width="400" alt="I2C and power jumpers between XIAO, bus and sensors">

Slide in the **insert wall**. The SCD30 and servo cables go through the lower cut-out in
the wall.

<img src="docs/images/build/09a-insert-wall-cables.jpg" width="300" alt="SCD30 and servo cables running through the lower cut-out of the insert wall"> <img src="docs/images/build/09-insert-wall.jpg" width="400" alt="Insert wall separating the SEN55 from the XIAO area">

### 9. Tidy up

Stuff the jumper cables into the compartment so the lid can be put on. Stick the XIAO's
flexible antenna to the inside of the case.

<img src="docs/images/build/12-inside-finished.jpg" width="400" alt="Finished interior, ready to close">

### 10. Close the lid

Screw the lid on with the four M3 screws. Don't overtighten them, since they cut their own
thread into the plastic. The two keyhole slots on the lid are for hanging the monitor on
the wall.

<img src="docs/images/build/13-lid-back.jpg" width="400" alt="Back of the lid with two keyhole slots and four screw holes">

### 11. Connector, wall and figure

1. From the front, push the connector's square peg through the centre hole into the
   output gear.
2. Put two screws or nails in the wall, 40 mm apart, and hang the monitor on them, with the USB
   cable coming out at the bottom. That orientation keeps the SEN55's inlet above its
   outlet. Leave room for the figure to swing: Peep's wings hang about 10 cm below the
   monitor when it's upside down.
   To mark the holes, use the [wall template](hardware/wall-template/): print
   `wall-template.pdf` at 100 % and tape it to the wall, or 3D-print
   `wall-template.stl` (flat, no supports) and rest a spirit level on its shelf. Use
   screws or nails with a Ø 3–4 mm shank and a head no wider than Ø 7.5 mm, and leave the heads
   about 2 mm proud of the wall.
3. Plug in the USB power supply. The figure position resets to 0 on boot.
4. Push the figure onto the connector's toothed flange in the upright position.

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

**Easiest method: use the mounting ring.**
[`figure-mounting-ring.stl`](hardware/case/figure-mounting-ring.stl) is the hub that
matches the connector. Import it into your CAD tool and place it where your figure's pivot
should be.

**Alternative:** if the ring doesn't suit your design, import
[`figure-connector.stl`](hardware/case/figure-connector.stl), place it at the pivot, grow it
by **0.15–0.2 mm** (offset/shell) and subtract it from your figure. That gives you a matching
bore and pocket in any shape.

**Important: Keep your figure light and balanced.** The servo detaches 200 ms after each
move, so nothing actively holds the figure. Only friction in the gears keeps it in place.
A heavy or very lopsided figure will slowly drift.

---

## Design notes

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
  warmth of the servo and the SEN55 away from the SCD30. In practice, this didn't really
  work.
- **Vents:** the woven pattern around the rim of the base lets air reach the sensors.
- **Visible surfaces on the build plate:** wherever possible, the faces you see are printed
  against the (textured) build plate, because that looks a lot nicer than a printed top
  surface. That's why the base prints front face down, the lid outer face down, and the
  connector on the round end that sticks out at the front.

### If I built it again: I'd skip the SEN55

Next time I would definitely leave it out, for these reasons:

- **Power:** it draws a lot of power. It's the main reason the monitor has to be plugged
  in and can't run on an internal battery. That said, I don't think the SCD30 alone would
  allow battery operation either.
- **Noise:** its fan makes a very faint noise.
- **Complexity:** less in the assembly than in the design. Fitting the SEN55 into a compact
  case forced a lot of design decisions (its mounting pocket, the airflow orientation, the
  internal walls for heat separation), and they made the final design much more
  complicated than it needed to be.
- **I don't use the data:** everything I'm really interested in (CO₂, temperature,
  humidity) comes from the SCD30.
- **Heat:** it runs continuously, so I assume it warms up the inside of the case and makes
  the readings less reliable.

The case and firmware still include it, because that's how mine is built. To build
without it, leave out the SEN55 and its cable, delete the `sen5x` block under `sensor:` in
the ESPHome config, and skip the SEN55 connections in the [wiring table](#wiring). The flip logic
only uses the SCD30.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Temperature reads a bit high | Self-heating inside the enclosure. Add an offset in the firmware (`temperature_offset` for the SCD30, `temperature_compensation` for the SEN55). |
| Figure doesn't end up exactly upright | Re-seat it one tooth over, then fine-tune `gear_offset` / `gear_span`. |
| Figure only turns ~140° and ends up on its side | You have a 180° servo. You need a 270° one, see [Choosing the servo](#choosing-the-servo). |
| Servo keeps spinning or won't stop at a position | That's a continuous rotation servo. Swap it for a positional 270° one. |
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
  original design that shares only the concept with Birdie and Birb.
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
