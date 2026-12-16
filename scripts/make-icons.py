"""Render the app icon (striped eighth note on a dark rounded tile) to build/icon.png, build/icon.ico
and build/drag.png. Pure numpy + zlib; run with the engine venv: engine/.venv/Scripts/python scripts/make-icons.py"""

import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "build"
# Stripe centers and vertical extents on the same 64-unit grid as LogoMark.
BARS = json.loads((OUT.parent / "src/renderer/src/components/note.json").read_text())


def render(size: int, tile: bool = True) -> np.ndarray:
    ss = 4
    n = size * ss
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n + 0.5 / n
    rgba = np.zeros((n, n, 4), np.float32)
    if tile:
        r = 0.2
        dx = np.maximum(np.abs(x - 0.5) - (0.5 - r), 0)
        dy = np.maximum(np.abs(y - 0.5) - (0.5 - r), 0)
        inside = (dx**2 + dy**2) <= r**2
        top = np.array([0.13, 0.095, 0.07])
        bottom = np.array([0.055, 0.04, 0.03])
        col = top[None, None] * (1 - y[..., None]) + bottom[None, None] * y[..., None]
        rgba[inside, :3] = col[inside]
        rgba[inside, 3] = 1.0
        rim = inside & ((dx**2 + dy**2) > (r - 0.012) ** 2)
        rgba[rim, :3] = [0.35, 0.18, 0.08]
    # Fewer stripes keep the gaps open at taskbar sizes.
    bars, width = BARS, 3.6
    if size <= 24:
        bars = [(10, 43, 54), (18, 38, 56), (26, 36, 54), (34, 7, 50),
                (42, 12, 27), (50, 17, 33)]
        width = 5.8
    x, y = x * 64, y * 64
    radius = width / 2
    distance = np.full_like(x, 64)
    for cx, top_y, bottom_y in bars:
        dy = y - np.clip(y, top_y + radius, bottom_y - radius)
        np.minimum(distance, np.hypot(x - cx, dy) - radius, out=distance)
    bar = distance <= 0
    if tile:
        glow = np.exp(-np.maximum(distance, 0) / 3.5) * rgba[..., 3]
        rgba[..., :3] += glow[..., None] * np.array([0.21, 0.065, 0.008])
    t = np.clip((y[bar] - 8) / 48, 0, 1)
    rgba[bar, 0] = 1
    rgba[bar, 1] = (193 - 105 * t) / 255
    rgba[bar, 2] = (103 - 84 * t) / 255
    rgba[bar, 3] = 1
    rgba = np.clip(rgba, 0, 1)
    rgba = rgba.reshape(size, ss, size, ss, 4).mean(axis=(1, 3))
    return (rgba * 255).round().astype(np.uint8)


def png(img: np.ndarray) -> bytes:
    h, w, _ = img.shape
    raw = b"".join(b"\x00" + img[row].tobytes() for row in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def ico(images: list[bytes], sizes: list[int]) -> bytes:
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries, blobs = b"", b""
    for data, s in zip(images, sizes):
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(data), offset)
        blobs += data
        offset += len(data)
    return header + entries + blobs


def main() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "icon.png").write_bytes(png(render(512)))
    sizes = [16, 24, 32, 48, 64, 128, 256]
    (OUT / "icon.ico").write_bytes(ico([png(render(s)) for s in sizes], sizes))
    (OUT / "drag.png").write_bytes(png(render(48)))
    print("wrote", ", ".join(p.name for p in OUT.iterdir()), file=sys.stderr)


if __name__ == "__main__":
    main()
