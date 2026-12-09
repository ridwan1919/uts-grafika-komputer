"""Algoritma lingkaran Midpoint.

- `lingkaran_midpoint`  : garis tepi lingkaran dengan simetri 8 titik.
- `lingkaran_terisi`    : versi terisi memakai garis horizontal (scanline).

Semua koordinat adalah koordinat layar.
"""

import math


def _kumpulkan_8(cx, cy, x, y, xs, ys):
    """Menambahkan 8 titik simetri dari satu titik oktan ke daftar koordinat."""
    xs.extend((cx + x, cx - x, cx + x, cx - x,
               cx + y, cx - y, cx + y, cx - y))
    ys.extend((cy + y, cy + y, cy - y, cy - y,
               cy + x, cy + x, cy - x, cy - x))


def lingkaran_midpoint(fb, cx, cy, radius, warna):
    """Menggambar garis tepi lingkaran dengan algoritma Midpoint Circle.

    Memanfaatkan simetri 8 arah sehingga hanya perlu menghitung satu oktan.
    """
    cx = int(round(cx))
    cy = int(round(cy))
    r = int(round(radius))
    if r < 0:
        return
    if r == 0:
        fb.set_piksel(cx, cy, warna)
        return

    x = 0
    y = r
    d = 1 - r  # parameter keputusan (decision parameter)

    xs = []
    ys = []
    _kumpulkan_8(cx, cy, x, y, xs, ys)
    while x < y:
        x += 1
        if d < 0:
            d += 2 * x + 1
        else:
            y -= 1
            d += 2 * (x - y) + 1
        _kumpulkan_8(cx, cy, x, y, xs, ys)

    fb.set_piksel_banyak(xs, ys, warna)


def lingkaran_terisi(fb, cx, cy, radius, warna):
    """Menggambar lingkaran terisi memakai garis horizontal per baris pindai.

    Untuk setiap baris dy, lebar setengah dx dihitung dari persamaan
    lingkaran x^2 + y^2 = r^2, lalu satu garis horizontal diisi sekaligus.
    Teknik ini cepat karena penulisan piksel dilakukan per slice NumPy.
    """
    cx = int(round(cx))
    cy = int(round(cy))
    r = int(round(radius))
    if r < 0:
        return
    if r == 0:
        fb.set_piksel(cx, cy, warna)
        return

    # Hitung seluruh setengah-lebar per baris, lalu tulis tiap baris.
    for dy in range(-r, r + 1):
        dx = int(math.isqrt(max(0, r * r - dy * dy)))
        fb.hline(cx - dx, cx + dx, cy + dy, warna)
