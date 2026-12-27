# Synchronous Boost Converter with LM5122 (12 V to 24 V, 240 W)

> **Purpose:** independent project, done on my own initiative to improve my skills in power electronics. It is not part of a course or a funded programme.

Design of a synchronous boost DC/DC converter that supplies a 24 V bus for an RS775 DC motor from a 12 V source. It covers the calculations, control design, simulation, schematic and PCB component placement.

> **Status:** calculations, simulation, schematic and component placement are done. The PCB has not been routed, manufactured or tested, so the values below are design values, not measurements.

![Schematic](docs/images/schematic.png)

## Specifications

| Parameter | Value |
|---|---|
| Input voltage | 12 V nominal, 10 V minimum |
| Output voltage | 24 V |
| Output current | 10 A nominal, 15 A peak at 12 V input |
| Output power | 240 W |
| Controller | TI LM5122, peak current mode, forced PWM |
| Switching frequency | about 200 kHz (100 kHz in the first simulation) |
| Inductor | 6.8 µH, saturation current 49.8 A at 10 % inductance drop |
| MOSFETs | 2 x IPB014N06N, 60 V, 1.4 mΩ |
| Current limit | 37.5 A typical, 32.75 A minimum (peak inductor current) |

## Design steps

1. **Requirements and calculations:** duty cycle, inductor, capacitors and semiconductor ratings.
2. **Control design:** cascaded current and voltage loops with target crossover frequencies of 10 kHz and 1 kHz and a phase margin of about 60°.
3. **Simulation:** MATLAB/Simulink model of the converter and the motor.
4. **Schematic:** the first version used discrete parts (gate driver, Schottky diode, current sense amplifier). I then moved to the LM5122 for synchronous rectification and cycle-by-cycle current limiting.
5. **PCB:** component placement in Altium Designer. Routing has not been done.
6. **Design review:** the LM5122 schematic was checked against the datasheet and corrected (see below).

| Placement | 3D view |
|---|---|
| ![PCB placement](docs/images/pcb-2d.png) | ![PCB 3D view](docs/images/pcb-3d.png) |

The fuse, input terminal, bootstrap diode and controller are shown as simple blocks in the 3D view. The output terminal has no 3D model.

## Design review (December 2026)

The first LM5122 schematic had connection errors and some parts that were too small for the current. These were corrected before routing:

| Item | First version | Corrected version | Reason |
|---|---|---|---|
| VIN pin | connected only through a capacitor | connected to the input after the fuse | the controller had no supply |
| Compensation network | COMP to ground | COMP to FB | the error amplifier needs it as feedback |
| Soft-start capacitor | on the RT line | SS to ground | wrong pin |
| Bootstrap diode | missing | ES1B from VCC to BST | the high-side driver had no supply |
| SLOPE resistor | 8.06 kΩ with a series capacitor | 147 kΩ to ground | value from the datasheet equation |
| Exposed pad | not in the symbol or footprint | pad 21, connected to ground | thermal and ground connection |
| Inductor | 15 µH, about 22 A saturation (10 % drop) | 6.8 µH, 49.8 A | the peak current is about 23 A at 10 A load and 33 A at 15 A |
| MOSFETs | IPB017N06N3 G, 206 nC gate charge | IPB014N06N, 106 nC | the VCC regulator could not supply the gate current |
| Switching frequency | about 250 kHz | about 200 kHz | same reason |
| BST and RES capacitors | 100 nF | 0.47 µF | the RES value was below the minimum |
| VCC capacitor | 1 µF | 10 µF | must be at least ten times the BST capacitor |
| Input protection | NTC rated for 8 A | 40 A fuse | the input current is above 20 A |
| Input terminal | 17.5 A | 76 A | same reason |

After the corrections, the Altium project compiles without errors and the PCB netlist matches the schematic. The design rule check shows no clearance or short-circuit violations. The 0.3 mm clearance rule does not apply between pads of the same footprint, because the controller package has a 0.2 mm gap between its pins. The unrouted connections remain, together with small silkscreen and solder mask spacing warnings that come from the footprints.

## Simulation results

### First version (Simulink)

This model is the asynchronous version with cascaded PI control at 100 kHz. It does not model the LM5122 circuit.

| Result | Value |
|---|---|
| Output voltage in steady state | 24 V |
| Voltage drop at a sudden motor load | 5.02 V |
| Recovery time | about 150 ms |
| Maximum MOSFET voltage | about 25.5 V |

![Simulink model](docs/images/simulink-model.jpeg)

The voltage drop is larger than the 2.4 V limit set at the start of the design.

### LM5122 version (Python)

`simulation/lm5122_loop_check.py` checks the compensation and the load steps of the corrected circuit with an idealised model of the peak current mode control.

| Result | Value |
|---|---|
| Crossover frequency, 10 to 14 V input and 2 to 15 A load | 2.4 to 3.4 kHz |
| Phase margin | 69° to 80° |
| Load step 1 A to 10 A at 12 V | 0.93 V drop, about 2 ms |
| Load step 10 A to 15 A at 12 V | 0.53 V drop, 33.1 A peak inductor current |
| Load step 10 A to 15 A at 10 V | the current limit is reached and the output falls to about 22 V |

The model does not include parasitics, switching noise, dead time or temperature, and it uses an assumed capacitance for the ceramic capacitors under DC bias.

## Known limits

- The 15 A peak is only reached with the typical current limit at 12 V input. It is not available at 10 V.
- There is no inrush current limiter. The source needs a soft start, or a hot-swap circuit must be added.
- A boost converter cannot disconnect its output in a short circuit. Only the input fuse breaks that path.
- The power stage still needs copper areas and thermal vias, which belong to the routing stage.

## Repository contents

| Folder | Contents |
|---|---|
| `docs/` | Design report (in Turkish) and images. The report describes the first version, before the design review |
| `hardware/` | Altium project, schematic, PCB component placement, added footprints and bill of materials |
| `simulation/` | Simulink model and the Python loop check |

## Tools

MATLAB/Simulink, Altium Designer, Python (NumPy)
