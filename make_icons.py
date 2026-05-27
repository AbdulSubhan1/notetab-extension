#!/usr/bin/env python3
"""
Generate NoteTab icons for the browser extension and web app favicon.

Run once from the notetab-extension/ folder:
    python make_icons.py

Creates:
    icon16.png, icon48.png, icon128.png  (extension icons)
    ../notetab/favicon.ico               (32x32 web app favicon)
"""
import struct, zlib, os

# ── Palette ───────────────────────────────────────────────────
BG     = (26,  26,  26)   # #1a1a1a
FG     = (255, 255, 255)  # #ffffff  (letter)
ACCENT = (91,  142, 240)  # #5b8ef0  (underline)
TRANS  = None             # marks transparent corner pixels

# ── 5×7 pixel glyph for "N" ──────────────────────────────────
N_GLYPH = [
    [1, 0, 0, 0, 1],
    [1, 1, 0, 0, 1],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
]
GLYPH_W, GLYPH_H = 5, 7

# ── PNG writer (no dependencies) ─────────────────────────────

def png_bytes(pixels):
    """Convert a 2-D list of (R,G,B,A) tuples to a PNG byte string."""
    h = len(pixels)
    w = len(pixels[0])
    raw = b''
    for row in pixels:
        raw += b'\x00'          # filter type: None
        for px in row:
            raw += bytes(px)    # R G B A
    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', crc)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)  # color type 6 = RGBA
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(raw))
            + chunk(b'IEND', b''))


def write_png(path, pixels):
    with open(path, 'wb') as f:
        f.write(png_bytes(pixels))


def write_ico(path, png32):
    """Wrap a 32×32 PNG in a minimal ICO container."""
    size = len(png32)
    # ICONDIR: reserved=0, type=1(icon), count=1
    header = struct.pack('<HHH', 0, 1, 1)
    # ICONDIRENTRY: w, h, colorCount, reserved, planes, bitCount, dataSize, dataOffset
    entry  = struct.pack('<BBBBHHII', 32, 32, 0, 0, 1, 32, size, 22)
    with open(path, 'wb') as f:
        f.write(header + entry + png32)

# ── Icon renderer ─────────────────────────────────────────────

def make_icon(size):
    """Build a size×size RGBA pixel grid with the NoteTab logo."""
    # Start with a fully transparent grid
    grid = [[(0, 0, 0, 0)] * size for _ in range(size)]

    # -- Rounded background square --
    radius = max(2, size // 6)
    for y in range(size):
        for x in range(size):
            # Distance from each corner
            cx = min(x, size - 1 - x)
            cy = min(y, size - 1 - y)
            if cx < radius and cy < radius:
                # Inside the corner zone — check circle
                dx = radius - cx - 1
                dy = radius - cy - 1
                if dx * dx + dy * dy > (radius - 1) * (radius - 1):
                    continue  # leave transparent
            grid[y][x] = BG + (255,)

    # -- Letter N --
    pad     = max(2, size // 8)
    ltr_h   = size - 2 * pad - max(2, size // 6)   # leave room for underline
    ltr_w   = int(ltr_h * GLYPH_W / GLYPH_H)
    sy      = ltr_h / GLYPH_H
    sx      = ltr_w / GLYPH_W
    off_x   = (size - ltr_w) // 2
    off_y   = pad

    for gy in range(GLYPH_H):
        for gx in range(GLYPH_W):
            if N_GLYPH[gy][gx]:
                py0 = off_y + int(gy * sy)
                py1 = off_y + int((gy + 1) * sy)
                px0 = off_x + int(gx * sx)
                px1 = off_x + int((gx + 1) * sx)
                for py in range(py0, min(py1 + 1, size)):
                    for px in range(px0, min(px1 + 1, size)):
                        if grid[py][px][3] > 0:   # only paint over bg
                            grid[py][px] = FG + (255,)

    # -- Accent underline --
    ul_h   = max(1, size // 10)
    ul_pad = max(2, size // 10)
    ul_top = size - ul_h - ul_pad
    for y in range(ul_top, min(ul_top + ul_h, size)):
        for x in range(ul_pad, size - ul_pad):
            if grid[y][x][3] > 0:
                grid[y][x] = ACCENT + (255,)

    return grid


# ── Generate files ────────────────────────────────────────────

here = os.path.dirname(os.path.abspath(__file__))
web_dir = os.path.join(here, '..', 'notetab')

# Extension icons
for size in (16, 48, 128):
    path = os.path.join(here, f'icon{size}.png')
    write_png(path, make_icon(size))
    print(f'  {path}')

# Web app favicon.ico (32x32)
ico_path = os.path.join(web_dir, 'favicon.ico')
png32 = png_bytes(make_icon(32))
write_ico(ico_path, png32)
print(f'  {ico_path}')

print('Done.')
