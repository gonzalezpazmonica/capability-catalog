# Cost a 3D print

Reads the G-code of a print and gives the metres, volume and grams of filament of its extrusion moves, the time from the slicer or from the moves, the energy and the cost, per part and in total. Use it to quote a print or to know what it uses, from PrusaSlicer, OrcaSlicer, Bambu Studio or Cura (filament, grams, price).

```bash
python3 tool.py FILE... [--density G_CM3] [--price PER_KG] [--watts W] [--kwh PRICE] [--hourly PRICE] [--copies N]
```

For the [sample](sample/), a frame sliced in PrusaSlicer and a hook sliced in Cura, `python3 ../tool.py frame.gcode hook.gcode --density 1.27 --price 30 --watts 120 --kwh 0.25` prints:

```text
frame.gcode, PrusaSlicer: 2.02 m of 1.75 mm filament, 4.9 cm³, 6.0 g at 1.24 g/cm³ (the file); 34 min by the slicer
  0.17 of filament at 27.99 a kg (the file), 0.02 of energy, 0.068 kWh at 120 W: 0.19
  the slicer counted 2.02 m: the same
hook.gcode, Cura: 0.53 m of 1.75 mm filament (diameter assumed), 1.3 cm³, 1.6 g at 1.27 g/cm³ (--density); 10 min by the slicer
  0.05 of filament at 30 a kg (--price), 0.01 of energy, 0.020 kWh at 120 W: 0.05
  the slicer counted 0.53 m: the same
2 prints: 2.55 m, 7.6 g, 44 min, 0.089 kWh; cost 0.24
```

- **Gives:** for each file, the filament it pushes, its volume and mass, the time, the energy and the cost; and the total, times `--copies`. It also says whether its count agrees with the one the slicer wrote, and by how much it differs when the file was edited after slicing.
- **Not for:** slicing, or reading binary G-code, which has to be exported as text.
- **Where each figure comes from:** what the slicer wrote in the file first, the diameter, density and price of each filament, and then the options, for whatever a file does not say. Each line says which. Without a diameter it assumes 1.75 mm and says so. Without a density there is no mass: take it from the data sheet of the spool. Prices and the result are in the same currency.
- **How it counts:** it follows absolute and relative extrusion (`M82`, `M83`, `G90`, `G91`), resets (`G92`), arcs, inches, tool changes and volumetric extrusion (`M200`). Retractions cancel out with the filament pushed back. The time is the slicer's estimate. Without one, it is the lower bound of the moves at their own feed rate, without acceleration, and says so.
- **Keep in mind:**
  - Energy is the average power you give times the time: measure it with a meter at the plug, heating included.
  - `--hourly` is the cost of an hour of the machine: wear, nozzles, plates, failed prints. Without it the total leaves it out.
  - A purge, a wipe tower or a brim are filament too: they are in the moves, so they are counted.
- It only reads and uses no network. `python3 tool.py --help` lists its options. Exit 1 if a file cannot be read or holds no extrusion.
