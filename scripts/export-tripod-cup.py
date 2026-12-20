"""Export the HaLow tripod cup in print orientation and as an assembled STEP."""

import hashlib
import json
import math
import struct
from itertools import combinations
from pathlib import Path

import cadquery as cq


ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "hardware/cad/tripod-cup"
STL = ROOT / "docs/assets/models/ties1887-v2"
SEEED = ROOT / "hardware/reference/seeed-xiao-esp32s3-halow"
SOURCE = "scripts/export-tripod-cup.py"

# Assembled coordinates in mm. Z=0 is the lip, with the tripod below it.
CROWN = 160.0
DECK_TOP = 26.0
DECK_UNDERSIDE = 20.0
TRIPOD_FACE = -16.0
TRIPOD_DIAMETER = 9.525
TRIPOD_PITCH = 25.4 / 16
TRIPOD_STUD_LENGTH = 35.0
TRIPOD_SOCKET_DEPTH = 38.0
TRIPOD_TIP_RELIEF = 2.5
TRIPOD_THREAD_CLEARANCE = 0.24
M3_THREAD_DEPTH = 6.7
PCB_SEAT = 15.0
PCB_USB_DATUM = 50.0
SLED_BACK = 6.0
ANTENNA_FACE = 8.4
ANTENNA_TAB_TOP = 154.0
USB_SLOT = (26.0, 0.115)
USB_SLOT_SIZE = (12.0, 18.0)
SHELL_SCREWS = [(39.5, 0.0), (-19.75, 34.208), (-19.75, -34.208)]
SLED_SCREWS = [(13.0, -20.0), (13.0, 20.0)]


def cylinder(radius, z, length, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(radius, length, (x, y, z))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, (x0, y0, z0))


def revolve(profile):
    return cq.Workplane("XZ").polyline(profile).close().revolve(
        360, (0, 0), (0, 1)
    ).val()


def thread_radii(diameter, pitch, radial_clearance):
    major = diameter / 2 + radial_clearance
    minor = major - 5 / 8 * math.sqrt(3) / 2 * pitch
    return minor, major


def female_thread(diameter, pitch, depth, radial_clearance, entry, tip_relief):
    """Make a right-hand, 60-degree blind thread cutter along positive Z."""
    minor, major = thread_radii(diameter, pitch, radial_clearance)
    # Truncate the tooth and overlap the core so the swept groove joins it.
    inner = minor - 0.10 * pitch
    outer_half_width = pitch / 16
    inner_half_width = outer_half_width + (major - inner) / math.sqrt(3)
    start = -pitch
    groove_end = depth - tip_relief + inner_half_width
    profile = cq.Workplane("XZ", origin=(0, 0, start)).polyline([
        (inner, -inner_half_width), (major, -outer_half_width),
        (major, outer_half_width), (inner, inner_half_width),
    ]).close().val()
    path = cq.Wire.makeHelix(pitch, groove_end - start, (minor + major) / 2, center=(0, 0, start))
    groove = cq.Solid.sweep(profile, [], path, isFrenet=True)
    core = cylinder(minor, -0.05, depth + 0.05)
    mouth = cq.Solid.makeCone(major + 0.13, minor - 0.03, entry + 0.05, (0, 0, -0.05))
    relief = cylinder(major + 0.05, depth - tip_relief, tip_relief)
    return core.fuse(groove, mouth, relief).clean()


def m3_thread():
    return female_thread(3, 0.5, M3_THREAD_DEPTH, 0.09, 0.42, 0.65)


def rounded_slot(x, y, width, length, radius, z, depth):
    return cq.Workplane("XY", origin=(x, y, z)).rect(width, length).extrude(
        depth
    ).edges("|Z").fillet(radius).val()


def make_cup():
    # Crown and wall are continuous. The second lip drops into a groove in
    # the deck. Its upper root ramps inwards for printing with the crown down.
    cup = revolve([
        (0, CROWN), (37.0, CROWN), (44.5, CROWN - 8.0),
        (54.1, 9.0), (55.0, 2.5), (54.6, 0.0),
        (51.7, 0.0), (51.3, 5.0), (49.85, 18.0), (49.4, 29.0),
        (44.8, 29.0), (44.8, 23.0), (43.05, 23.0), (43.05, 30.5),
        (48.4, 37.5), (41.9, CROWN - 9.0), (35.8, CROWN - 2.6),
        (0, CROWN - 2.6),
    ])
    thread = m3_thread()
    for x, y in SHELL_SCREWS:
        angle = math.degrees(math.atan2(y, x))
        gusset = cq.Workplane("XZ").polyline([
            (34.8, DECK_TOP), (51.0, DECK_TOP), (49.5, 47.0), (34.8, 31.0),
        ]).close().extrude(2.8, both=True).val()
        gusset = gusset.rotate((0, 0, 0), (0, 0, 1), angle)
        boss = cylinder(4.5, DECK_TOP, 8.0, x, y)
        cup = cup.fuse(gusset, boss)
        # The thread opens into the sheltered underside of the deck.
        cup = cup.cut(thread.translate((x, y, DECK_TOP)))
    return cup.clean()


def make_deck():
    # The steep underside stiffens the flat deck and brings the flat tripod
    # bearing face below the drip edge. This part prints with its inside down.
    deck = revolve([
        (0, TRIPOD_FACE), (18.4, TRIPOD_FACE), (19.0, TRIPOD_FACE + 0.6),
        (19.0, 0.0), (28.0, DECK_UNDERSIDE), (48.1, DECK_UNDERSIDE),
        (48.8, 20.7), (48.8, 25.4), (48.2, DECK_TOP), (0, DECK_TOP),
    ])
    tripod_thread = female_thread(
        TRIPOD_DIAMETER, TRIPOD_PITCH, TRIPOD_SOCKET_DEPTH,
        TRIPOD_THREAD_CLEARANCE, 1.35, TRIPOD_TIP_RELIEF,
    ).translate((0, 0, TRIPOD_FACE))
    groove_floor = 22.35
    groove = cylinder(45.4, groove_floor, DECK_TOP - groove_floor + 0.1).cut(
        cylinder(42.45, groove_floor - 0.1, DECK_TOP - groove_floor + 0.3)
    )
    usb = rounded_slot(*USB_SLOT, *USB_SLOT_SIZE, 2.0, 0.0, DECK_TOP + 0.1)
    cuts = [tripod_thread, groove, usb]
    for x, y in SHELL_SCREWS:
        cuts.extend([
            cylinder(1.7, DECK_UNDERSIDE - 0.1, DECK_TOP - DECK_UNDERSIDE + 0.2, x, y),
            cylinder(3.05, DECK_UNDERSIDE - 0.1, 2.7, x, y),
        ])
    # Rotate the thread so it opens from above. Rotation keeps the right-hand form.
    thread = m3_thread().rotate((0, 0, 0), (1, 0, 0), 180)
    for x, y in SLED_SCREWS:
        cuts.append(thread.translate((x, y, DECK_TOP)))
    # Drain outwards from the bottom of the groove without piercing its inner wall.
    for angle in (60, 180, 300):
        x, y = (43.925 * fn(math.radians(angle)) for fn in (math.cos, math.sin))
        cuts.append(cylinder(1.05, DECK_UNDERSIDE - 0.1, groove_floor - DECK_UNDERSIDE + 0.2, x, y))
    return deck.cut(*cuts).clean()


def board_screws():
    measurements = json.loads((SEEED / "measurements.json").read_text(encoding="utf-8"))
    holes = measurements["halow"]["mounting_holes_model_centres_xy"]
    return [(12.5 - y, PCB_USB_DATUM + x) for x, y in holes]


def hex_nut_pocket(y, z):
    across_flats = 4.25
    return cq.Workplane("YZ", origin=(SLED_BACK - 0.1, y, z)).polygon(
        6, 2 * across_flats / math.sqrt(3)
    ).extrude(2.35).val()


def make_sled(pcb_screws):
    outline = [
        (-25, DECK_TOP), (25, DECK_TOP), (30, 36), (30, 100),
        (28.5, 109), (14.5, 114), (-14.5, 114), (-28.5, 109),
        (-30, 100), (-30, 36),
    ]
    sled = cq.Workplane("YZ", origin=(SLED_BACK, 0, 0)).polyline(outline).close().extrude(4).val()
    for y in (-21.5, 21.5):
        sled = sled.fuse(box(SLED_BACK, ANTENNA_FACE, y - 7, y + 7, 108, ANTENNA_TAB_TOP))
    cuts = []
    for x, y in SLED_SCREWS:
        foot = box(SLED_BACK, 18.0, y - 6, y + 6, DECK_TOP, DECK_TOP + 4)
        # Root the feet and the screw counterforce into the back plate.
        ribs = [
            cq.Workplane("XZ", origin=(0, y + side * 4.25, 0)).polyline([
                (9.6, DECK_TOP + 3.8), (18.0, DECK_TOP + 3.8),
                (9.6, DECK_TOP + 12.0),
            ]).close().extrude(0.9, both=True).val()
            for side in (-1, 1)
        ]
        sled = sled.fuse(foot, *ribs)
        cuts.append(cylinder(1.7, DECK_TOP - 0.1, 4.2, x, y))
    for y, z in pcb_screws:
        axis = (1, 0, 0)
        base = cq.Solid.makeCylinder(3.3, 3.0, (9.9, y, z), axis)
        seat = cq.Solid.makeCylinder(2.3, PCB_SEAT - 12.8, (12.8, y, z), axis)
        sled = sled.fuse(base, seat)
        cuts.extend([
            cq.Solid.makeCylinder(1.15, PCB_SEAT - SLED_BACK + 0.2, (SLED_BACK - 0.1, y, z), axis),
            hex_nut_pocket(y, z),
        ])
    # A 10 mm strap at each height keeps the pack behind the carrier. The
    # centre window routes its USB lead under the board without a sharp kink.
    for y in (-25.5, 25.5):
        for z in (46.0, 95.0):
            cuts.append(box(SLED_BACK - 0.1, 10.1, y - 2.5, y + 2.5, z, z + 11.5))
    cuts.append(box(SLED_BACK - 0.1, 10.1, -9, 9, 29, 43))
    # Two small holes accept a cable tie below the PCB for strain relief.
    for z in (34.5, 41.0):
        cuts.append(cq.Solid.makeCylinder(1.45, 4.2, (SLED_BACK - 0.1, 10.8, z), (1, 0, 0)))
    return sled.cut(*cuts).clean()


def make_usb_plug():
    x, y = USB_SLOT
    width, length = USB_SLOT_SIZE
    head = rounded_slot(x, y, width + 4, length + 4, 3.0, DECK_TOP - 0.05, 1.65)
    stem = rounded_slot(x, y, width + 0.2, length + 0.2, 2.1, DECK_TOP - 2.8, 2.85)
    return head.fuse(stem).clean()


def seeed_stack():
    placed = cq.importers.importStep(str(SEEED / "stack-provisional.step")).val()
    # Map the carrier's length to height, its width to -Y and its normal to +X.
    return placed.rotate((0, 0, 0), (1, 0, 1), 180).translate(
        (PCB_SEAT, 12.5, PCB_USB_DATUM)
    )


def component_references():
    return {
        "Seeed HaLow + XIAO ESP32-S3 (provisional stack)": seeed_stack(),
        "USB power pack allowance (70 x 44 x 22 mm, plus grip pad)": box(-17.5, 4.5, -22, 22, 35, 105),
        "HaLow antenna allowance (38 x 10 mm)": box(ANTENNA_FACE, 8.8, 16.5, 26.5, 115, 153),
        "2.4 GHz antenna allowance": box(ANTENNA_FACE, 8.8, -27.5, -15.5, 119, 149),
    }


def check_assembly(parts, references, pcb_screws):
    for name, shape in parts.items():
        if not shape.isValid() or len(shape.Solids()) != 1:
            raise ValueError(f"{name} is not one valid solid")
    for (first, a), (second, b) in combinations(parts.items(), 2):
        if a.intersect(b).Volume() > 0.01:
            raise ValueError(f"{first} overlaps {second}")
    for name, reference in references.items():
        for part, shape in parts.items():
            if shape.intersect(reference).Volume() > 0.01:
                raise ValueError(f"{part} overlaps the {name}")
    cup, deck, sled = parts["Cup"], parts["Deck"], parts["Sled"]
    # Check the stud core and tip clearance through the blind socket.
    stud_core, _ = thread_radii(TRIPOD_DIAMETER, TRIPOD_PITCH, 0)
    if deck.intersect(cylinder(stud_core, TRIPOD_FACE, TRIPOD_STUD_LENGTH)).Volume() > 0.01:
        raise ValueError("Tripod stud core is obstructed")
    roof = cylinder(TRIPOD_DIAMETER / 2, TRIPOD_FACE + TRIPOD_SOCKET_DEPTH + 0.1, 2)
    if deck.intersect(roof).Volume() < roof.Volume() - 0.01:
        raise ValueError("Tripod socket breaks through the deck")
    plug = rounded_slot(*USB_SLOT, 10.0, 14.0, 1.7, 0, PCB_USB_DATUM - 2.1)
    for shape in (cup, deck, sled):
        if shape.intersect(plug).Volume() > 0.01:
            raise ValueError("USB plug route is obstructed")
    for y, z in pcb_screws:
        screw = cq.Solid.makeCylinder(0.98, PCB_SEAT + 2 - SLED_BACK, (SLED_BACK, y, z), (1, 0, 0))
        if sled.intersect(screw).Volume() > 0.01:
            raise ValueError("Sled screw path is obstructed")


def print_orientation(name, shape):
    if name == "Cup":
        return shape.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, CROWN))
    if name == "Deck":
        return shape.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, DECK_TOP))
    if name == "Sled":
        return shape.rotate((0, 0, 0), (0, 1, 0), -90).translate((ANTENNA_TAB_TOP, 0, -SLED_BACK))
    return shape.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, DECK_TOP + 1.6))


def export_stl(name, shape):
    filename = f"AuMaNET Tripod Cup - {name}.STL"
    path = STL / filename
    print_orientation(name, shape).exportStl(str(path), tolerance=0.025, angularTolerance=0.08)
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    if not count or len(data) != 84 + 50 * count:
        raise ValueError(f"Invalid binary STL: {filename}")
    points = [
        struct.unpack_from("<3f", data, 84 + 50 * i + 12 + 12 * j)
        for i in range(count) for j in range(3)
    ]
    bounds = [[min(v[i] for v in points), max(v[i] for v in points)] for i in range(3)]
    print(f"{name}: {count:,} triangles")
    return {
        "id": f"tripod-cup-{name.lower()}",
        "label": f"HaLow tripod cup - {name}",
        "hardware": False,
        "filename": filename,
        "source": SOURCE,
        "sha256": hashlib.sha256(data).hexdigest(),
        "triangles": count,
        "bounds": bounds,
    }


def main():
    pcb_screws = board_screws()
    parts = {"Cup": make_cup(), "Deck": make_deck(), "Sled": make_sled(pcb_screws)}
    references = component_references()
    check_assembly(parts, references, pcb_screws)
    plug = make_usb_plug()
    if not plug.isValid() or len(plug.Solids()) != 1:
        raise ValueError("TPU plug is not one valid solid")

    CAD.mkdir(parents=True, exist_ok=True)
    assembly = cq.Assembly(name="AuMaNET HaLow Tripod Cup")
    assembly.add(parts["Cup"], name="Cup", color=cq.Color(0.68, 0.76, 0.80, 0.38))
    assembly.add(parts["Deck"], name="Deck", color=cq.Color(0.24, 0.31, 0.37))
    assembly.add(parts["Sled"], name="Sled", color=cq.Color(0.91, 0.49, 0.19))
    assembly.add(plug, name="TPU USB slot plug", color=cq.Color(0.17, 0.19, 0.23))
    for name, shape in references.items():
        color = cq.Color(0.20, 0.44, 0.30) if name.startswith("Seeed") else cq.Color(0.29, 0.41, 0.55)
        assembly.add(shape, name=name, color=color)
    assembly.export(str(CAD / "AuMaNET-tripod-cup.step"))

    manifest_path = STL / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    other_parts = [p for p in manifest.get("localParts", []) if p["source"] != SOURCE]
    print_parts = {**parts, "TPU USB plug": plug}
    manifest["localParts"] = other_parts + [export_stl(name, shape) for name, shape in print_parts.items()]
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
