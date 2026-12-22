"""Draw the app icons: a 3 x 3 grid of rounded squares in the nine arc colours on black.

Writes icons/icon-192.png, icons/icon-512.png, icons/icon-maskable-512.png and
icons/apple-touch-icon.png (180 px). Pure Python, no image library needed.

Usage: python3 tools/make_icons.py
"""
import struct
import zlib
from pathlib import Path

ARC_COLORS = ["#7d93b2", "#e0283a", "#3b82f6", "#14b8c8", "#22c55e", "#8b5cf6", "#f97316", "#f43f5e", "#d946ef"]
OUT = Path(__file__).resolve().parent.parent / "icons"
SS = 3  # samples per pixel edge, for smooth corners


def rgb(hex_color):
    return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))


def inside_rounded(x, y, x0, y0, size, radius):
    if not (x0 <= x <= x0 + size and y0 <= y <= y0 + size):
        return False
    cx = min(max(x, x0 + radius), x0 + size - radius)
    cy = min(max(y, y0 + radius), y0 + size - radius)
    return (x - cx) ** 2 + (y - cy) ** 2 <= radius ** 2


def draw(px, inset):
    """inset: share of the icon left empty around the grid (larger for maskable icons)."""
    grid = px * (1 - 2 * inset)
    gap = grid * 0.07
    cell = (grid - 2 * gap) / 3
    radius = cell * 0.24
    cells = [(px * inset + col * (cell + gap), px * inset + row * (cell + gap), rgb(ARC_COLORS[row * 3 + col]))
             for row in range(3) for col in range(3)]
    rows = []
    for y in range(px):
        row = bytearray([0])  # PNG filter type 0
        for x in range(px):
            acc = [0, 0, 0]
            for sy in range(SS):
                for sx in range(SS):
                    fx, fy = x + (sx + 0.5) / SS, y + (sy + 0.5) / SS
                    for x0, y0, color in cells:
                        if inside_rounded(fx, fy, x0, y0, cell, radius):
                            acc[0] += color[0]; acc[1] += color[1]; acc[2] += color[2]
                            break
            row += bytes(round(v / (SS * SS)) for v in acc)
        rows.append(bytes(row))
    return b"".join(rows)


def png(px, raw):
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    header = struct.pack(">IIBBBBB", px, px, 8, 2, 0, 0, 0)  # 8-bit RGB, no alpha
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def main():
    OUT.mkdir(exist_ok=True)
    for name, px, inset in [("icon-192.png", 192, 0.16), ("icon-512.png", 512, 0.16),
                            ("icon-maskable-512.png", 512, 0.24), ("apple-touch-icon.png", 180, 0.16)]:
        (OUT / name).write_bytes(png(px, draw(px, inset)))
        print("wrote", name)


if __name__ == "__main__":
    main()
