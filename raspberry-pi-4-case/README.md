# Raspberry Pi 4 case

A rounded, airy case for the Raspberry Pi 4 Model B. No screws: the Pi clicks into the base and the lid snaps on. One base fits every lid.

![Classic, GPIO, Fan and HAT editions](images/editions.png)

> **Status:** checked in CAD and sliced without warnings, but not test-printed yet. Print the base first and try your Pi in it.

## Files

| Path | Contents |
|---|---|
| [`pi4_case_bambu_P1S.3mf`](pi4_case_bambu_P1S.3mf) | Bambu Studio project for the P1S (0.4 mm nozzle), one plate per lid |
| [`stl/`](stl/) | Print files for any slicer, already in print orientation |
| [`step/`](step/) | Assembled CAD models |
| [`source/pi4_case.py`](source/pi4_case.py) | Parametric source ([build123d](https://github.com/gumyr/build123d)) |

## Lids

You need [`pi4_case_base.stl`](stl/pi4_case_base.stl) plus one lid. The case is 93.9 x 65.0 mm. Times and weights are Bambu Studio estimates for the P1S in PETG and include any spacers. The base takes 53 min and 16 g.

| Lid | File | Height | Time | Filament | Spacers |
|---|---|---|---|---|---|
| Classic | [`lid_classic`](stl/pi4_case_lid_classic.stl) | 28.4 mm | 76 min | 22 g | - |
| GPIO: slot for jumper wires | [`lid_gpio`](stl/pi4_case_lid_gpio.stl) | 28.4 mm | 72 min | 21 g | - |
| Fan: 40 x 40 x 10 mm fan clips in | [`lid_fan`](stl/pi4_case_lid_fan.stl) | 32.8 mm | 80 min | 26 g | - |
| HAT Standard | [`lid_hat`](stl/pi4_case_lid_hat.stl) | 39.8 mm | 96 min | 29 g | 4 x 11 mm |
| HAT+ | [`lid_hat_plus`](stl/pi4_case_lid_hat_plus.stl) | 44.8 mm | 103 min | 32 g | 4 x 16 mm |
| HAT PoE: vents over the PoE+ HAT fan | [`lid_hat_poe`](stl/pi4_case_lid_hat_poe.stl) | 39.8 mm | 96 min | 29 g | 4 x 11 mm |
| HAT Sense: LED window and joystick | [`lid_hat_sense`](stl/pi4_case_lid_hat_sense.stl) | 28.4 mm | 64 min | 20 g | 4 x 11 mm |
| HAT Open-top: small screens, LED panels | [`lid_hat_open`](stl/pi4_case_lid_hat_open.stl) | 28.4 mm | 60 min | 18 g | 4 x 11 mm |
| HAT Connector: jacks and terminals at the front | [`lid_hat_io`](stl/pi4_case_lid_hat_io.stl) | 39.8 mm | 91 min | 26 g | 4 x 11 mm |
| pHAT: 65 x 30 mm boards | [`lid_hat_phat`](stl/pi4_case_lid_hat_phat.stl) | 28.4 mm | 75 min | 22 g | 2 x 11 mm |

Spacers: [11 mm](stl/pi4_case_hat_spacers_11mm.stl), [16 mm](stl/pi4_case_hat_spacers_16mm.stl). Measure the gap between your Pi and HAT first, as headers vary.

![The seven HAT lids](images/hat_lids.png)

> **Low voltage only.** Do not use these vented lids with a relay HAT that switches mains power: fingers could reach live terminals.

85 x 56 mm screens and stacked HATs do not fit.

## Printing

- PETG, 0.20 mm layers, 0.4 mm nozzle
- **No supports.** They can fuse to the clips.
- Keep the parts in the orientation supplied

## Assembly

1. Take out the SD card. Tuck that end of the Pi under the two fixed hooks and press the USB end down until both clips click.
2. For a HAT, put the pegged spacers in the Pi's mounting holes and plug the HAT on. For a fan, press it up into the lid.
3. Hook the lid on at the SD card end, tilted slightly, and press the USB end down until it snaps.
4. Add four 8 mm stick-on rubber feet underneath, so air can reach the floor vents.

To open it, lift the lid at the small notch at the front, near the USB end.

![How it clicks together](images/how_it_clicks.png)

## What you can and can't do

> [!TIP]
> **You may**
>
> ✅ Download and print the models for yourself<br>
> ✅ Give prints away for free<br>
> ✅ Share the original, unchanged files, as long as you credit **TheRealBatBro**, link to this repository and mention the license

> [!CAUTION]
> **You may not**
>
> ❌ Sell the files<br>
> ❌ Sell prints, or offer them as part of a paid product or service<br>
> ❌ Use the models commercially in any other way<br>
> ❌ Share or publish modified versions or remixes

This is a summary of the [CC BY-NC-ND 4.0 license](../LICENSE), and the license text is what applies.

Raspberry Pi is a trademark of Raspberry Pi Ltd. This is an unofficial design.
