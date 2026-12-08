# REI-CS10 | Bidirectional DC Current Sensor

**Rootcastle Engineering & Innovation — Revision B**

REI-CS10 is a high-side current measurement prototype for low-voltage DC systems. It uses the INA240A1 current-sense amplifier and a four-terminal Kelvin shunt. It provides an analog output for a 3.3 V microcontroller ADC.

![REI-CS10 assembled PCB render](images/assembled.png)

*KiCad 3D visualization of the routed board with approximate component models. This is not a photograph of manufactured hardware.*

## Design specifications

| Parameter | Nominal design target |
|---|---|
| Current range | −10 A to +10 A |
| DC bus voltage | 6–36 V |
| Analog supply | External regulated 3.3 V |
| Amplifier | INA240A1D, SOIC-8, gain 20 V/V |
| Shunt | Vishay WSK2512, 5 mΩ, 1 W at 70°C |
| Output | 0.65–2.65 V at nominal ±10 A |
| ADC resolution | Approximately 8.06 mA per count, ideal 12-bit ADC |
| Output filter | 1 kΩ / 100 nF; 1.59 kHz nominal cutoff |
| PCB | 61 × 40 mm, two copper layers |
| Power trace width | 2.5 mm nominal |
| Copper assumption | 2 oz; actual fabrication stackup not verified |

## Circuit architecture

```mermaid
flowchart LR
    B[DC bus] --> F[Fuse]
    F --> S[Kelvin shunt]
    S --> L[Load]
    S -. Differential voltage .-> A[INA240A1]
    A --> R[RC filter]
    R --> D[3.3 V ADC]
```

The shunt develops 5 mV per ampere. The amplifier multiplies that differential voltage by 20. Reference pins set the output midpoint to half the supply voltage.

At a nominal 3.3 V supply:

```
Vout = 1.65 + 0.1 * I
I = 10 * (Vout - 1.65)
Pshunt = I^2 * 0.005
```

At 10 A, the calculated shunt drop is 50 mV and the power dissipation is 0.5 W. This does not establish thermal suitability for continuous 10 A operation.

| Current | Ideal output | Ideal 12-bit ADC count |
|---:|---:|---:|
| -10 A | 0.650 V | 807 |
| -5 A | 1.150 V | 1427 |
| 0 A | 1.650 V | 2048 |
| +5 A | 2.150 V | 2668 |
| +10 A | 2.650 V | 3288 |

## PCB layout

![REI-CS10 top view](images/top.png)

The board uses separate Kelvin sense connections and wide nominal power traces. The decoupling capacitor is near the amplifier. The analog output includes an RC filter.

| Connector | Pin 1 | Pin 2 | Pin 3 |
|---|---|---|---|
| J1 | BUS+ | GND | — |
| J2 | LOAD+ | GND | — |
| J3 | 3.3 V | GND | ADC |

The bus, load and microcontroller share a ground reference. The circuit has no galvanic isolation.

## Repository contents

- [Native KiCad PCB](pcb/REI_CS10_RevB.kicad_pcb) and project file
- [Bill of materials](pcb/BOM.csv)
- PCB generation and approximate visualization model scripts in `pcb/`
- [KiCad DRC report](validation/drc.txt)
- Idealized SPICE transfer model and Python calculation tests in `validation/`
- Board render images in `images/`

Open the KiCad project with KiCad 10.0.8 or a compatible version. Keep the models directory beside the PCB file.

## Verification status

| Check | Status |
|---|---|
| KiCad board DRC | PASS — 0 reported violations |
| Unconnected pads | PASS — 0 reported |
| Nominal transfer calculations | PASS |
| Native schematic ERC and PCB parity | NOT VERIFIED |
| Manufacturer model and mechanical fit | NOT VERIFIED |
| Continuous 10 A thermal performance | NOT VERIFIED |
| EMC, transient and electrical bench tests | NOT VERIFIED |
| SPICE execution | NOT RUN |

Run the idealized calculation test with:

```bash
python validation/test.py
```

Run board DRC with:

```bash
kicad-cli pcb drc --output drc.txt pcb/REI_CS10_RevB.kicad_pcb
```

## Safety and release boundary

**Engineering prototype only. Not a production-qualified design.**

Use only an appropriate low-voltage DC source. Do not connect the board to mains voltage. Use a current-limited supply for initial testing.

The fuse is provisional. Select a DC fuse rated for at least 36 V and the prospective fault current. A standard 32 V automotive blade fuse is not suitable for a 36 V circuit. Confirm the fuse, connector, PCB stackup, shunt derating and temperature rise before operation at the target current.

Revision B uses a 1 W shunt footprint rather than the proposed 3 W part in Revision A. Validate this choice with thermal measurements. Do not infer continuous-current capability from the nominal design targets or a clean DRC report.

The native schematic and manufacturing release are pending. No Gerber production release or physical certification is claimed.

## References

- [Texas Instruments INA240 datasheet](https://www.ti.com/lit/ds/symlink/ina240.pdf)
- [Vishay WSK2512 datasheet](https://www.vishay.com/docs/30108/wsk2512.pdf)

**Rootcastle Engineering & Innovation** · [rootcastle.com](https://rootcastle.com)
