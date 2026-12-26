# Synchronous Boost Converter with LM5122 (12 V to 24 V, 240 W)

> **Purpose:** independent project, done on my own initiative to improve my skills in power electronics. It is not part of a course or a funded programme.

Design of a synchronous boost DC/DC converter that supplies a 24 V bus for an RS775 DC motor from a 12 V source. It covers the calculations, control design, simulation, schematic and PCB component placement.

> **Status:** calculations, simulation, schematic and component placement are done. The PCB has not been routed, manufactured or tested.

![Schematic](docs/images/schematic.png)

## Specifications

| Parameter | Value |
|---|---|
| Input voltage | 12 V nominal (10 V minimum in the calculations) |
| Output voltage | 24 V |
| Output current | 10 A nominal, 15 A peak |
| Output power | 240 W |
| Inductor | 15 µH |
| Switching frequency | 100 kHz in simulation, about 250 kHz in the LM5122 design |
| Controller | TI LM5122, peak current mode |

## Design steps

1. **Requirements and calculations:** duty cycle, inductor, capacitors and semiconductor ratings.
2. **Control design:** cascaded current and voltage loops with target crossover frequencies of 10 kHz and 1 kHz and a phase margin of about 60°.
3. **Simulation:** MATLAB/Simulink model of the converter and the motor.
4. **Schematic:** the first version used discrete parts (gate driver, Schottky diode, current sense amplifier). I then moved to the LM5122 for synchronous rectification and cycle-by-cycle current limiting.
5. **PCB:** component placement in Altium Designer. Routing has not been done.

| Placement | 3D view |
|---|---|
| ![PCB placement](docs/images/pcb-2d.png) | ![PCB 3D view](docs/images/pcb-3d.png) |

## Simulation results

The simulation models the first, asynchronous version with cascaded PI control at 100 kHz. It does not model the LM5122 circuit.

| Result | Value |
|---|---|
| Output voltage in steady state | 24 V |
| Voltage drop at a sudden motor load | 5.02 V |
| Recovery time | about 150 ms |
| Maximum MOSFET voltage | about 25.5 V |

![Simulink model](docs/images/simulink-model.jpeg)

The voltage drop is larger than the 2.4 V limit set at the start of the design, so the load transient response still needs improvement.

## Repository contents

| Folder | Contents |
|---|---|
| `docs/` | Design report (in Turkish) and images |
| `hardware/` | Altium schematic, PCB component placement and bill of materials |
| `simulation/` | Simulink model |

## Tools

MATLAB/Simulink, Altium Designer
