# HaLow tripod cup

This prototype encloses the Seeed XIAO ESP32-S3 and Wio-WM6180 HaLow carrier, both antennas and a compact USB power bank in a tapered, inverted cup. It measures **Ø110 mm × 176 mm assembled**. The deck screws directly onto the tripod via a printed thread. A continuous crown, low drip edge and overlapping deck joint shield the underside connections for upright use in rain. Water resistance and tripod load capacity still need physical testing.

![Assembled, cutaway and underside views of the AuMaNET tripod cup](tripod-cup.png)

## Research and design basis

- Carlos Sancho's Karman's Tube Solar puts a Meshtastic radio, battery and antenna inside a capped PVC tube. It informed the single-shell layout and internal antenna placement. [Karman's Tube Solar build](https://meshtastic.es/docs/guias-diy/guia-tubo-solar-karman/)
- Emlid's Reach RS3 packages the radio and battery in a round outdoor housing with a central pole or tripod mount and underside I/O. It uses a 5/8-inch survey mount. [Emlid Reach RS3 specification](https://docs.emlid.com/reachrs3/specifications/specs/)
- The approximately 9.6 mm male tripod stud is consistent with **3/8″-16 UNC** (9.525 mm nominal major diameter, 1.5875 mm pitch). The Ø38 mm boss extends 16 mm below the skirt and contains a **38 mm-deep blind socket** for the measured ~35 mm stud. The right-hand helix has a chamfered entry, 0.24 mm radial printing allowance and a relief at the blind end. The extra 3 mm lets the deck seat flat against the tripod shoulder before the stud bottoms. [ISO 1222 tripod connections](https://www.iso.org/standard/55918.html) · [NIST Unified thread form](https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook28supp1957pt1.pdf)
- The radio fit uses the original Seeed 42 × 25 mm carrier and the project's measured 43.71 × 25 × 14.60 mm provisional stack. The four stepped M2 seats follow the slightly asymmetric STEP hole pattern used in the previous cradle. The new sled rotates the carrier length vertically so the XIAO's USB-C faces down. [Seeed carrier](https://www.seeedstudio.com/Wio-WM6180-Wi-Fi-HaLow-Module-for-XIAO-p-6395.html) · [Local board references](../../reference/seeed-xiao-esp32s3-halow/README.md) · [Previous cradle screw mounts](../screw-mounts.md)

## Fit and assembly

| Feature | Prototype allowance |
| --- | --- |
| Rain path | The skirt extends 20 mm below the deck edge. An inner rib overlaps a groove in the deck, with three downward drains. The crown and sidewall are continuous. |
| USB-C | The receptacle is about 48.3 mm above the skirt edge and points at a 12 × 18 mm opening under the deck. Use a slim plug (up to 10 × 14 mm overmould cross-section in the checked envelope). A removable TPU plug closes the opening when using internal power. Feed the cable before mounting on a broad tripod plate and form a drip loop below the skirt. |
| Power | The back of the sled has slots for two 10 mm straps and space for a USB bank up to 70 × 44 × 22 mm plus a thin grip pad. Point the power bank's port up and route its lead down through the centre window to the XIAO. Allow extra cable bend room at the port. The bay is a mechanical allowance, and the actual power bank and lead still need a fit check. |
| Antennas | Two vertical, flat pads at the top of the sled move with the electronics when the cover lifts. The HaLow reference is a 38 × 10 mm flex antenna with a 100 mm lead. The opposite pad has a 30 × 12 mm allowance for 2.4 GHz. Confirm connector, lead length and permitted operating profile for the actual pair. Seeed's 195 mm SMA HaLow whip exceeds the cup height. [Molex 2111400100 mechanical reference](https://www.molex.com/en-us/products/part-detail/2111400100) · [Seeed 195 mm antenna](https://www.seeedstudio.com/External-Antenna-915MHZ-2-6dBi-SMA-L195mm-p-5047.html) |

| Quantity | Hardware |
| --- | --- |
| 5 | M3 × 8 mm socket-head screws. Three thread into printed M3 holes in the cup, and two thread into printed M3 holes in the deck to secure the sled. |
| 4 each | M2 × 10 mm screws and standard M2 hex nuts. The sled provides Ø2.3 mm clearance holes and 4.25 mm across-flats nut pockets at the back. |
| 2 | 10 mm hook-and-loop straps and a thin non-slip pad for the power bank |

1. Check the actual stud's pitch with a known 3/8″-16 UNC nut or gauge. Thread the empty deck on by hand and check that it runs freely to the tripod shoulder and seats flat.
2. With the sled loose, insert its captive M2 nuts and fasten the HaLow board to the four seats. Fasten the sled to the deck, strap in the power bank and attach the antennas and leads. Use the small holes beside the centre window for a cable tie if needed.
3. Seat the TPU plug from above for internal power. Lower the cup over the sled, align the three bosses with the deck screws and fasten it from underneath. The three screws let the shell lift clear for service, with the antennas remaining attached to the sled.

## Files and printing

- [Assembled STEP](AuMaNET-tripod-cup.step) contains the four printable solids and named hardware references. Hide the cup to inspect the assembly. The Seeed models retain their attribution and CC BY-SA 4.0 terms. [Seeed model provenance](../../reference/seeed-xiao-esp32s3-halow/README.md)
- Print-ready STLs are oriented on their flat faces. Import the [cup](../../../docs/assets/models/ties1887-v2/AuMaNET%20Tripod%20Cup%20-%20Cup.STL) crown-down, the [deck](../../../docs/assets/models/ties1887-v2/AuMaNET%20Tripod%20Cup%20-%20Deck.STL) inside face down and the [sled](../../../docs/assets/models/ties1887-v2/AuMaNET%20Tripod%20Cup%20-%20Sled.STL) back face down on a rigid-material plate. Put the [TPU plug](../../../docs/assets/models/ties1887-v2/AuMaNET%20Tripod%20Cup%20-%20TPU%20USB%20plug.STL) on a separate plate with its flange down.
- The [canonical print bundle](../../print/AuMaNET-parts.3mf) includes all four parts. In Bambu Studio, select the four HaLow tripod cup objects and arrange them for the chosen printer. Use unfilled ASA for the first outdoor shell. The verified slicing setup used 0.12 mm layers, five walls and a 5 mm outer brim on the rigid plate to resolve the threads. The plug used 95A TPU at 0.20 mm. Both plates sliced with supports disabled.

The editable CadQuery model is in [export-tripod-cup.py](../../../scripts/export-tripod-cup.py). Run from the repository root with CadQuery 2.6.1 and then rebuild the canonical bundle.

```powershell
python scripts/export-tripod-cup.py
powershell -NoProfile -File hardware/print/Update-3MF.ps1 -Once
```

## Verification

CAD checks passed for the three rigid parts and the Seeed STEP, antenna and power-bank envelopes. The thread geometry was checked for pitch and handedness, and the tripod socket retains a solid blind roof. All four released STLs are single, closed meshes. Bambu Studio 2.9.1.70 sliced the rigid and TPU plates on a P1S with a 0.4 mm nozzle and textured PEI, with return code 0 and zero plate warnings.

On the first physical build, confirm the board's mounting holes, cable and pack dimensions, stud engagement and loaded stability. Check for water ingress with the electronics removed, including spray from the side and condensation drainage. Compare RF and operating temperature with the cover on and off using the actual antennas and pack. The shell and plug are prototype rain shielding and carry no IP rating.
