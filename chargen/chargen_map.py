#!/usr/bin/env python3
"""Render a character generator EPROM dump as a 16x16 PNG character map."""

import argparse
import os
import sys
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

HEX = "0123456789ABCDEF"

@dataclass
class Format:
    # highest bit in the glyph data
    msb: int
    width: int
    height: int
    stride: int
    semigraphics: bool = False


F_MERITUM = Format(msb=5, width=6, height=12, stride=16, semigraphics=True)
F_TRS80 = Format(msb=4, width=5, height=8, stride=8, semigraphics=False)


def read_glyph(data, code, stride, height):
    """Return the `height` scan line bytes of character `code`."""
    base = code * stride
    return list(data[base:base + height])


def pick_font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10
        return ImageFont.load_default()


def render(data, format: Format, scale, invert: bool):
    fg, bg = (255, 0) if invert else (0, 255)
    grid = 0xB0
    label_col = 0x00

    cell_w, cell_h = format.width * scale, format.height * scale
    gutter = 4
    font = pick_font(max(10, scale * 3))

    # room for the labels on the left / on top
    margin = 6
    left = cell_w // 2 + margin
    top = cell_h // 2 + margin

    rows = 16 if format.semigraphics else 8
    img_w = left + 16 * (cell_w + gutter) + gutter + margin
    img_h = top + rows * (cell_h + gutter) + gutter + margin

    img = Image.new("L", (img_w, img_h), 255)
    draw = ImageDraw.Draw(img)

    def cell_origin(col, row):
        return (left + gutter + col * (cell_w + gutter),
                top + gutter + row * (cell_h + gutter))


    # column headers (low nibble) and row labels (high nibble)
    for i in range(16):
        x, _ = cell_origin(i, 0)
        draw.text((x + cell_w / 2, top / 2), HEX[i], font=font, fill=label_col, anchor="mm")

    for i in range(rows):
        _, y = cell_origin(0, i)
        draw.text((left / 2, y + cell_h / 2), HEX[i], font=font, fill=label_col, anchor="mm")

    chars = 256 if format.semigraphics else 128
    for code in range(chars):
        col, row = code & 0x0F, code >> 4
        ox, oy = cell_origin(col, row)

        # frame, so that blank glyphs are still visible as cells
        draw.rectangle([ox - 1, oy - 1, ox + cell_w, oy + cell_h], outline=grid)

        glyph = Image.new("L", (format.width, format.height), bg)
        px = glyph.load()
        for y, byte in enumerate(read_glyph(data, code, format.stride, format.height)):
            for x in range(format.width):
                # 0...7 -> 1<<7 ..  1<<0
                if byte & (1 << (format.msb - x)):
                    px[x, y] = fg
        img.paste(glyph.resize((cell_w, cell_h), Image.NEAREST), (ox, oy))

    return img


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom", nargs="?", default=os.path.join(here, "Mer2Chars.bin"),
                    help="character generator ROM dump (default: %(default)s)")
    ap.add_argument("-o", "--output", help="output PNG (default: <rom>.png)")
    ap.add_argument("--scale", type=int, default=4, help="pixel magnification")
    ap.add_argument("--invert", action="store_true", help="render white glyphs on black")
    ap.add_argument("--meritum", action="store_true", help="assume Meritum format")
    ap.add_argument("--trs", action="store_true", help="assume TRS-80 format")
    args = ap.parse_args(argv)

    if args.meritum == args.trs:
        sys.exit("You must specify one --meritum or --trs")

    if args.meritum:
        format = F_MERITUM
    else:
        format = F_TRS80

    with open(args.rom, "rb") as f:
        data = f.read()

    needed = (256 if format.semigraphics else 128) * format.stride
    if len(data) < needed:
        sys.exit("%s is %d bytes, need %d (256 x %d)"
                 % (args.rom, len(data), needed, args.stride))

    out = args.output or os.path.splitext(args.rom)[0] + ".png"
    img = render(data, format, args.scale, args.invert)
    img.save(out)
    print("%s: %dx%d" % (out, img.width, img.height))


if __name__ == "__main__":
    main()
