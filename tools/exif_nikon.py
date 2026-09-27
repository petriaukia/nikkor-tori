"""Read the EXIF fields the site needs, including lens data from the Nikon maker note.

The D7000 does not write EXIF LensModel. The Nikon maker note tag 0x0084 holds
the lens's min/max focal length and max aperture at each end, which is enough
to tell these six lenses apart. Non-CPU lenses (Samyang) report all zeros.
"""
import struct

from PIL import Image

EXIF_IFD = 0x8769
MAKERNOTE = 0x927C
TYPE_SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 10: 8}


def _nikon_tags(makernote):
    if not makernote or not makernote.startswith(b"Nikon\0"):
        return {}
    tiff = makernote[10:]
    endian = "<" if tiff[:2] == b"II" else ">"
    offset = struct.unpack(endian + "I", tiff[4:8])[0]
    count = struct.unpack(endian + "H", tiff[offset:offset + 2])[0]
    tags = {}
    for i in range(count):
        entry = tiff[offset + 2 + 12 * i: offset + 14 + 12 * i]
        tag, typ, n, raw = struct.unpack(endian + "HHI4s", entry)
        size = TYPE_SIZES.get(typ, 1) * n
        if size > 4:
            start = struct.unpack(endian + "I", raw)[0]
            raw = tiff[start:start + size]
        tags[tag] = (typ, n, raw[:size], endian)
    return tags


def _rationals(typ, n, raw, endian):
    vals = [struct.unpack(endian + "II", raw[i * 8:i * 8 + 8]) for i in range(n)]
    return [round(a / b, 1) if b else 0.0 for a, b in vals]


def read(path):
    exif = Image.open(path).getexif()
    sub = exif.get_ifd(EXIF_IFD)
    nikon = _nikon_tags(sub.get(MAKERNOTE))
    exposure = sub.get(0x829A)
    return {
        "model": exif.get(0x0110),
        "datetime": sub.get(0x9003),
        "focal": float(sub.get(0x920A) or 0),
        "aperture": float(sub.get(0x829D) or 0),
        "exposure": float(exposure) if exposure else None,
        "iso": sub.get(0x8827),
        "orientation": exif.get(0x0112, 1),
        "lens": _rationals(*nikon[0x84]) if 0x84 in nikon else None,
        "lens_type": nikon[0x83][2][0] if 0x83 in nikon else None,
    }


def shutter_text(seconds):
    if not seconds:
        return ""
    if seconds >= 1:
        return f"{seconds:g} s"
    return f"1/{round(1 / seconds)} s"
