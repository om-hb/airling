# PeepPM: a CO₂ monitor that flips its figure when the air gets bad

PeepPM is a small, round, wall-mounted air quality monitor. A figure sits on a pin on the
front. When CO₂ rises above 1000 ppm, a hidden servo turns the figure upside down. When
you've aired the room and CO₂ is back under 550 ppm, the figure flips upright again. You
don't need an app or a display: one glance at the wall tells you whether to open a window.

Inside, it also measures particulate matter (PM1 / 2.5 / 4 / 10), VOC and NOx indexes,
temperature and humidity, and reports everything to **Home Assistant** via **ESPHome**.

**The figure is up to you.** This project publishes the base: enclosure, electronics,
drive train and firmware. Anything that fits the [connector](#designing-your-own-figure)
can sit on top: a canary, a fish that floats belly-up, a wilting flower, a fainting goat.

<!-- TODO(Ole): hero photo of the finished build, upright + flipped side by side -->

**Skill level:** no PCB and no soldering apart from the pin headers on the XIAO.
Everything else is plug-in Dupont jumpers.

> [!WARNING]
> **Disclaimer:** I'm a hobbyist, not an engineer, and I mostly figured this out as I
> went. The monitor has been running on my wall since early 2025 without problems, but I
> can't guarantee that it's safe or that it won't damage anything. You build and use this
> entirely at your own risk, and I accept no liability for any damage. See also the
> warranty disclaimers in the [licenses](LICENSE).

> [!NOTE]
> This README was written by Claude Code from my CAD files, wiring diagram, build photos
> and the ESPHome config. I figured that's better than no documentation at all, which is
> what I'd have had time for otherwise. I've built and used the monitor, but there may
> still be mistakes. If you find one, I'd be happy about a short note, for example as an
> [issue](https://github.com/om-hb/peeppm-air-quality-monitor/issues).

> [!NOTE]
> **Inspiration.** The idea of a bird that "drops dead" when the air gets stale comes from
> the commercial product [Birdie](https://birdie.design). This is an independent DIY
> project. It is not affiliated with or endorsed by Birdie and does not include their
> bird design. If you'd rather buy a finished product, check them out.

---

## How it works

```
Home Assistant ──WiFi──▶ XIAO ESP32S3 (ESPHome)
                           ├─ D4/D5 (I²C) ──▶ SCD30  CO₂, temperature, humidity
                           │              └─▶ SEN55  PM1–10, VOC, NOx, temperature, humidity
                           └─ D6 (PWM) ─────▶ servo ─▶ bevel gears ─▶ figure connector ─▶ figure

USB-C charger (5V) ──▶ XIAO ──5V pin──▶ SEN55 + servo
```

---

## Contents

1. [Features](#features)
2. [Bill of materials](#bill-of-materials)
3. [Printing](#printing)
4. [Wiring](#wiring)
5. [Firmware](#firmware)
6. [Assembly](#assembly)
7. [Calibration](#calibration)
8. [Designing your own figure](#designing-your-own-figure)
9. [Troubleshooting](#troubleshooting)
10. [Files](#files)
11. [Credits](#credits)
12. [License](#license)

---

## Features

| Measurement | Sensor |
|---|---|
| CO₂ (NDIR), temperature, humidity | Sensirion SCD30 |
| PM1.0 / PM2.5 / PM4.0 / PM10, VOC index, NOx index, temperature, humidity | Sensirion SEN55 |

- Figure flips at **≥ 1000 ppm CO₂** and returns at **≤ 550 ppm**. The hysteresis stops it
  from flapping back and forth around a single threshold.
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
| 1 | Seeed Studio **XIAO ESP32S3** with pin headers soldered on | The firmware targets the S3. Other XIAOs need pin changes. Use the external antenna that comes with the board, because the enclosure dampens Wi-Fi. |
| 1 | Sensirion **SCD30** | CO₂ / temperature / humidity |
| 1 | Sensirion **SEN55** | PM / VOC / NOx / temperature / humidity |
| 1 | Cable for the SEN55 | 6-pin JST GHR (1.25 mm pitch) to Dupont. Usually sold with the sensor or as "SEN5x jumper cable". |
| 1 | **SG92R** micro servo | The prototype uses an SG92R. An SG90 has the same footprint and should fit too. Keep the small horn screw that comes with it. |
| 1 | **Mini breadboard, 25 tie points** (5 × 5) | Sits in a pocket in the base and acts as the power/I²C bus. No soldering needed. |
| – | Dupont jumper wires (female–female, female–male) | |
| 1 | USB-C cable + 5 V USB power supply (≥ 1 A) | The servo and the SEN55 fan run from USB 5 V. |
| – | Clear tape | To hold the wiring flat on top of the SEN55. |

### Hardware

| Qty | Part | Notes |
|---|---|---|
| 1 | Ball bearing **688ZZ** (8 × 16 × 5 mm) | Sits in the pocket in the centre of the base and supports the output gear. |
| 4 | **M2.5** screws | Lid to base. The lid has Ø 2.9 mm clearance holes and Ø 5.2 mm head pockets. The base has Ø 2.5 mm pilot holes. |
| 2 | Wall screws (+ plugs) | The lid has two keyhole slots, 40 mm apart. Leave the screw heads ~3 mm proud of the wall and hang the monitor on them. |

<!-- TODO(Ole): confirm screw size/length/type (self-tapping into Ø2.5 mm pilot holes?) -->

---

## Printing

All parts are in [`hardware/case/`](hardware/case/) as STL.

| Part | File | Qty |
|---|---|---|
| Base (front shell with vent pattern) | [`base.stl`](hardware/case/base.stl) | 1 |
| Lid (back) | [`lid.stl`](hardware/case/lid.stl) | 1 |
| Insert wall | [`insert-wall.stl`](hardware/case/insert-wall.stl) | 1 |
| Output gear | [`output-gear.stl`](hardware/case/output-gear.stl) | 1 |
| Servo gear | [`servo-gear.stl`](hardware/case/servo-gear.stl) | 1 |
| Figure connector | [`figure-connector.stl`](hardware/case/figure-connector.stl) | 1 |

**Settings used for the prototype:** PETG, 0.4 mm nozzle, 0.2 mm layers, 3 walls,
4 top/bottom layers, 15 % gyroid infill, no supports.

Tips:

- **Base and lid:** print the outer face down. The STLs are already oriented that way.
- **Connector:** print it standing on its round end with the small square peg pointing up.
  The toothed flange is tapered so it prints without supports in this orientation. The
  connector carries all of the figure's torque, so give it more walls or more infill.
- **Gears:** print them with 100 % infill or 4+ walls. The fit between the square peg and
  the output gear is tight on purpose. If yours is too tight, adjust your slicer's
  XY hole compensation rather than sanding the peg.
- A light colour for the base keeps the sensors cooler in sunlight and makes the figure stand out.

<!-- TODO(Ole): confirm print orientation for the servo gear; add photo of a print plate -->

---

## Wiring

All three devices share one I²C bus. The mini breadboard serves as a small bus bar with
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
| **D6** (GPIO43) | Servo orange/yellow (signal) |

Leave these unconnected: SCD30 **RDY**, **PWM** and **SEL** (SEL floating selects I²C),
and SEN55 pin 6.

Notes:

- Tying SEN55 **pin 5 (SEL) to GND** is required. It switches the SEN55 to I²C.
- This build has no external pull-up resistors. The SCD30 has internal pull-ups to 3 V.
  If you get I²C errors on a longer bus, add 4.7 kΩ from SDA and SCL to 3V3.
- The SEN55 runs from 5 V, so it needs the USB-powered 5V pin, not 3V3.

---

## Firmware

The firmware is a single ESPHome config:
[`esphome/peeppm.yaml`](esphome/peeppm.yaml).

1. Install [ESPHome](https://esphome.io), either as
   the Home Assistant add-on or as the command-line tool.
2. Create a `secrets.yaml` next to the config:

   ```yaml
   wifi_ssid: "YourNetwork"
   wifi_password: "YourWifiPassword"
   api_key: "…"            # generate at https://esphome.io/components/api/ (32-byte base64)
   esphome_ota_password: "pick-a-password"
   ```

3. Optional: change `name` / `friendly_name` under `substitutions:`, or rename the
   entities under `sensor:` (e.g. to add the room name).
4. Connect the XIAO via USB and flash it. **The first flash must be over USB.** The
   config uses the ESP-IDF framework and changes bootloader settings, and OTA can't
   replace the bootloader.

   ```sh
   esphome run esphome/peeppm.yaml
   ```

   If the board isn't detected, hold **BOOT** while plugging in the USB cable.
5. Home Assistant should discover the device automatically. Add it and paste the
   `api_key` when asked.

After that, you can update over Wi-Fi.

### How the flip logic works

- On every CO₂ reading (every 10 s): **≥ 1000 ppm → position 180** (figure upside down),
  **≤ 550 ppm → position 0** (upright). Anything in between keeps the current position.
- On boot, the figure goes to position 0. If CO₂ is still high, the first reading flips it
  again.
- To change the thresholds, edit the two `lambda` conditions under the `scd30` sensor.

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

Lay the SEN55 flat in its compartment and drop the servo into its holder so the two
bevel gears mesh. Don't cover the SEN55's air inlet and outlet: the vent pattern around
the rim is how air gets to the sensors.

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

Screw the lid on with the four M2.5 screws. The two keyhole slots on the lid are for
hanging the monitor on the wall.

<img src="docs/images/build/13-lid-back.jpg" width="400" alt="Back of the lid with two keyhole slots and four screw holes">

### 8. Connector, wall and figure

1. From the front, push the connector's square peg through the centre hole into the
   output gear.
2. Put two screws in the wall, 40 mm apart, and hang the monitor on them. Leave room
   for the figure to swing (see [clearance](#designing-your-own-figure)).
   To mark the holes, use the [wall template](hardware/wall-template/): print
   `wall-template.pdf` at 100 % and tape it to the wall, or 3D-print
   `wall-template.stl` (flat, no supports) and rest a spirit level on its shelf. Use
   screws with a Ø 3–4 mm shank and a head no wider than Ø 7.5 mm, and leave the heads
   about 2 mm proud of the wall.
3. Plug in the USB power supply. The figure position resets to 0 on boot.
4. Push your figure onto the connector's toothed flange in the upright position.

<!-- TODO(Ole): photo of the finished monitor on the wall, with your own figure -->

---

## Calibration

### Figure angle

The toothed flange lets you put the figure on in 20° steps. For the fine adjustment, use
the two values under `substitutions:` in the firmware:

```yaml
gear_offset: "10"   # shifts both end positions
gear_span: "208"    # scales the total travel
```

In Home Assistant, set **Output Gear Position** to `0` and `180` and watch the figure.

- Is it tilted the same way at both ends? Change `gear_offset`.
- Is it right at one end but over- or under-rotated at the other? Change `gear_span`.

Flash the firmware again (OTA works) and repeat until the figure is upright at 0 and
upside down at 180.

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

The figure only has to fit the **figure connector**. It turns 180° around the
connector's axis.

<!-- TODO(Ole): dimensioned drawing / screenshot of the connector -->

**Connector, from the front face of the base outwards:**

| Section | Shape | Size |
|---|---|---|
| Standoff | Cylinder | Ø 14.9 mm × 8 mm. Keeps the figure clear of the base. |
| Drive flange | Toothed ring, 18 teeth, tapered | Tips Ø 19.0 mm, root Ø 15.0 mm, ~3 mm thick |
| Pin | Cylinder | Ø 13.85 mm × 12.4 mm |

**Your figure needs:**

- A **Ø 14.0 mm through-hole** for the pin.
- A **toothed pocket** on the side facing the base: Ø 19.3 mm, at least 3 mm deep,
  matching the flange's teeth. This is what transmits the torque.

**Easiest method:** import [`figure-connector.stl`](hardware/case/figure-connector.stl) into your CAD tool,
place it where your figure's pivot should be, grow it by **0.15–0.2 mm** (offset/shell)
and subtract it from your figure. That gives you a matching bore and pocket.

A 5–6 mm thick printed plate with a ring around the pivot works well. The pin sticking
out at the front doubles as a little decorative cap.

**Design rules:**

- **Keep it light and balanced.** The servo detaches 200 ms after each move, so nothing
  actively holds the figure. Only friction in the gears keeps it in place. A heavy or
  very lopsided figure will slowly drift. As a rough guide, stay below ~30 g and keep the
  centre of mass close to the pivot.
- **Clearance.** The figure sweeps a full half circle around the pivot. Make sure it
  doesn't hit the wall, a shelf or the table in either position.
- **Upright is position 0, upside down is 180.** If your idea works better the other way
  (e.g. a sun that sets), swap `0` and `180` in the two CO₂ conditions in the firmware.

Did you build a figure? Post a make. I'd love to see what ends up on the pin.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Servo twitches briefly at power-on | Known quirk: GPIO43 is also the UART TX pin and the ROM bootloader briefly prints there. The firmware already suppresses everything it can. The remaining twitch is harmless. |
| No SCD30 / SEN55 readings | Check SDA/SCL aren't swapped, SEN55 pin 5 is on GND and the SEN55 gets 5 V. The log shows an I²C scan on boot (addresses `0x61` = SCD30, `0x69` = SEN55). |
| CO₂ values far too high or low | Do a forced recalibration in fresh air (see [Calibration](#co2-sensor)). |
| Temperature reads a bit high | Self-heating inside the enclosure. Add an offset in the firmware (`temperature_offset` for the SCD30, `temperature_compensation` for the SEN55). |
| Figure doesn't end up exactly upright | Re-seat it one tooth over, then fine-tune `gear_offset` / `gear_span`. |
| OTA flash fails after changing framework settings | Flash once over USB. |

---

## Files

| Path | Contents |
|---|---|
| [esphome/peeppm.yaml](esphome/peeppm.yaml) | ESPHome config |
| [hardware/case/](hardware/case/) | STLs: base, lid, insert wall, gears, figure connector |
| [hardware/wall-template/](hardware/wall-template/) | Drilling template: printable PDF (A4, 1:1), 3D-printable jig, generator script |
| [docs/images/build/](docs/images/build/) | Build photos |

---

## Credits

- The idea of a bird that flips over when the air gets stale comes from
  [Birdie](https://birdie.design). This project is not affiliated with Birdie.
- Sensors: ESPHome's [`scd30`](https://esphome.io/components/sensor/scd30/) and
  [`sen5x`](https://esphome.io/components/sensor/sen5x/) components.

---

## License

- **ESPHome config** (`esphome/`): [MIT](LICENSES/MIT.txt)
- **3D models** (`hardware/`), **documentation and photos** (this README, `docs/`): [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt)

See [LICENSE](LICENSE).
