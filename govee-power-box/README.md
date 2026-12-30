# Govee power box

A wall box that keeps the power bricks for two sets of Govee Permanent Outdoor Lights (Lights 2 and Pro) together, with a mains splitter above them. One mains cable goes in and two light cables come out.

![The box closed, open, from the back and from below](images/box.png)

> [!WARNING]
> **Status:** checked in CAD and sliced for the P1S, but not test-printed and not tested in rain. The brick, splitter and cable sizes are placeholders, because Govee doesn't publish them. [Measure yours first](#measure-first).

## Safety

This box holds mains power outdoors. If you are unsure about any of this, ask an electrician.

- **Check the label on your power bricks.** Govee lists some of these adapters for indoor use only. This box keeps rain off them, but it doesn't make them outdoor-rated.
- Use an outlet with a residual current device (RCD).
- The box is designed to be rainproof, not waterproof. Mount it upright, ideally under a roof edge, with the cables coming out at the bottom. Never aim a hose or pressure washer at it.
- Test it before you connect power: put dry kitchen paper inside, close it, sprinkle water over it for 10 minutes and check that the paper is still dry.
- Keep the vents clear and don't coil the mains cable inside. Only coil the low-voltage light cables.
- PETG and ASA burn. Feel the bricks after an hour at full brightness and stop using the box if they are too hot to hold.

## Files

| Path | Contents |
|---|---|
| [`govee_power_box_bambu_P1S.3mf`](govee_power_box_bambu_P1S.3mf) | Bambu Studio project for the P1S (0.4 mm nozzle), nine plates |
| [`stl/`](stl/) | Print files for any slicer, already in print orientation |
| [`step/`](step/) | CAD models |
| [`source/govee_power_box.py`](source/govee_power_box.py) | Parametric source ([build123d](https://github.com/gumyr/build123d)) |

The box is 224 x 234 x 112 mm. With hinges and padlock ears it is 245 mm wide, so it needs a 256 x 256 mm print bed.

## Measure first

| Measure | The files assume | If yours is different |
|---|---|---|
| Pro brick, height x depth | 60 x 36 mm | Make your own clip or use the velcro brackets |
| Lights 2 brick, height x depth | 54 x 33 mm | Make your own clip or use the velcro brackets |
| Brick length | up to about 175 mm | Longer bricks don't fit |
| Splitter with plugs in it | up to 46 mm deep | Deeper ones need a longer bracket |
| Light cable | 6 mm | Make your own plug |
| Mains cable | 8 mm | Make your own plug |
| Connectors | light cable up to 21 mm, mains plug up to 41 mm across | Larger ones don't go through the glands |

To make parts for your own sizes:

```
pip install build123d
python source/govee_power_box.py --clip 62 38       # brick 62 mm high, 38 mm deep
python source/govee_power_box.py --plug small 7     # light cable, 7 mm
python source/govee_power_box.py --plug mains 9     # mains cable, 9 mm
```

The velcro brackets fit any brick up to 46 mm deep, so you can start with those.

## Printing

![The nine print plates](images/plates.png)

Times and weights are Bambu Studio estimates for the P1S. No plate needs supports, and each plate uses one filament, so you don't need an AMS.

| Plate | Material | Colour in the pictures | Time | Filament |
|---|---|---|---|---|
| 1 Body | PETG or ASA | Dark green | 12.8 h | 464 g |
| 2 Door | PETG or ASA | White | 5.2 h | 202 g |
| 3 Wall plate | PETG or ASA | Dark green | 2.5 h | 92 g |
| 4 Pegboard | PETG | White | 2.8 h | 96 g |
| 5 Latches and cable glands | PETG or ASA | Orange | 4.5 h | 106 g |
| 6 Pins, vent frames, splitter brackets | PETG or ASA | Orange | 1.5 h | 42 g |
| 7 Click clips | PETG | Orange | 1.3 h | 41 g |
| 8 Velcro brackets, instead of plate 7 | PETG | Orange | 1.6 h | 48 g |
| 9 Seal, plugs and washers | TPU 95A | Black | 2.7 h | 35 g |

- Print plate 6 first. It is small, and it shows whether the pins and brackets fit on your printer.
- The project is set up for PETG with 0.20 mm layers and 3 walls. ASA handles sun better. If you use it, change the filament in Bambu Studio and add a brim to the body and door.
- Bambu Studio warns that the bed is warm for PETG. Open the printer door or lid while printing.

You also need:

- Stainless insect mesh with holes of about 0.5 mm, roughly 100 x 200 mm
- 4 countersunk screws, 4 mm, with wall plugs (or outdoor velcro pads)
- 20 mm velcro strap for the brackets
- Optional: a padlock with a 6 mm shackle

## Assembly

1. **Wall plate.** Hold it with the four hooks at the front pointing up and the long tab at the bottom. Screw it to the wall. Outdoor velcro also works on a smooth wall in a sheltered spot. Use screws where it gets windy.
2. **Vents.** Put mesh over the slots in the bottom of the box and press the slotted frame on top. Fold mesh over the two narrow frames and push them up into the openings of the rain traps.
3. **Cable glands.** Slide a rubber washer onto each gland, push the gland through from inside and screw on a cap from below.
4. **Pegboard.** Press it onto the four posts until the split pins click. To remove it, pinch the pins and pull.
5. **Seal.** Press the rubber seal into the groove around the opening, with the thin lip facing inwards.
6. **Door.** Hold it in place and push the two long pins into the hinges from above.
7. **Latches.** Put a short pin through each latch and press it into the hole in the side of the box. Press the other two short pins into the side of the door. A drop of glue keeps them there.
8. **Hang the box.** Place it on the hooks, slide it down and push the lock pin through the tab at the bottom. The box can't lift off while the pin is in.
9. **Bricks.** Push the clips into the slots and slide them down. Use two per brick. Then click the bricks in. The splitter sits on the two brackets at the top, held by velcro.
10. **Cables.** Feed each cable through its gland, wrap the slit rubber plug around it, push the plug in and tighten the cap. Leave a low loop outside so water drips off before it reaches the box. Use the blank plugs in the spare glands.

There is 25 mm behind the pegboard with two posts for winding up spare light cable. Two more glands are ready for extra cables.

## How it keeps water and insects out

![Section through a rain trap](images/rain_trap.png)

- **Side vents:** the slots slope outwards. Behind them is an inner wall that air has to climb over, and a sloped floor that drains water back out. Mesh covers the inside opening.
- **Bottom vent:** faces down and is covered with mesh. Cool air comes in here and warm air leaves at the sides.
- **Door:** overlaps the box, and the latches pull it against a rubber lip.
- **Cables:** a tapered rubber plug is squeezed around each cable.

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

Making clips and plugs in your own sizes for private use is fine.

This is a summary of the [CC BY-NC-ND 4.0 license](../LICENSE), and the license text is what applies.

Govee is a trademark of its owner. This is an unofficial design.
