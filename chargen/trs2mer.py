import argparse
import sys

TRS_GLYPH_COUNT = 128
TRS_GLYPH_BYTES = 8
TRS_ROM_SIZE = 1024

MERITUM_GLYPH_BYTES = 16
MERITUM_ROM_SIZE = 4096


def convert_glyphs(data: bytes) -> bytes:
    output: bytes = b''
    for c in range(TRS_GLYPH_COUNT):
        glyph = data[c * TRS_GLYPH_BYTES:(c + 1) * TRS_GLYPH_BYTES]
        for b in glyph:
            output += bytes(((b ^ 0xFF) | 0xE0,))
        output += b'\xFF' * (MERITUM_GLYPH_BYTES - len(glyph))

    return output


def generate_semigraphics() -> bytes:
    output = b''
    for i in range(64):
        for row in range(3):
            b = ((i & 1) * 0x38 + ((i & 2) >> 1) * 0x07) ^ 0xFF
            i = i >> 2
            output += 4 * bytes((b,))
        output += b'\xFF' * 4

    return output


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trs_rom", help="character generator ROM dump from TRS (input)")
    ap.add_argument("meritum_rom", help="output ROM file for Meritum")
    args = ap.parse_args(argv)

    try:
        with open(args.trs_rom, "rb") as f:
            inp_bytes = f.read(TRS_ROM_SIZE)
    except IOError:
        print("Error: Unable to open input file.")
        sys.exit(1)

    if len(inp_bytes) != TRS_ROM_SIZE:
        print("Error: Input file is not the correct size.")
        sys.exit(1)

    data = convert_glyphs(inp_bytes)
    data += generate_semigraphics()
    data += b'\xFF' * (MERITUM_ROM_SIZE - len(data))

    try:
        with open(args.meritum_rom, "wb") as f:
            f.write(data)
    except IOError:
        print("Error: Unable to open output file.")
        sys.exit(1)


if __name__ == '__main__':
    main()
