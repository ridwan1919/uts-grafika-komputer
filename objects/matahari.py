"""Objek matahari.

Menggunakan:
- Midpoint Circle (terisi) untuk badan matahari.
- Rotasi matriks 3x3 untuk memutar sinar.
- Scaling (denyut) untuk radius matahari.
- Garis DDA/Bresenham untuk sinar.
"""

import math

from graphics import transform as tr


class Matahari:
    layer = "background"
    z = 10

    WARNA_SINAR = (255, 214, 96)
    WARNA_BADAN = (255, 205, 60)
    WARNA_INTI = (255, 240, 150)

    def draw(self, renderer, state):
        lebar = renderer.koordinat.lebar_dunia
        p = state.progress

        # Posisi menempuh busur dari kiri ke kanan; sin(pi*p) membuat
        # matahari naik lalu turun seperti gerak harian.
        cx = 70 + (lebar - 140) * p
        cy = 205 + 250 * math.sin(math.pi * p)

        # Scaling berdenyut: radius membesar-mengecil sedikit.
        denyut = 1.0 + 0.06 * math.sin(state.t * 3.0)
        radius = 40.0 * denyut

        # Cincin cahaya (glow) memakai garis tepi lingkaran.
        renderer.circle(cx, cy, radius * 1.9, (255, 226, 150))
        renderer.circle(cx, cy, radius * 1.55, (255, 232, 170))

        # Sinar berputar: titik dasar sinar dirotasi dengan matriks rotasi.
        sudut = state.t * 35.0
        segmen = []
        for i in range(12):
            matriks = tr.rotasi(sudut + i * 30.0)
            panjang = radius * (1.6 + 0.12 * math.sin(state.t * 2.0 + i))
            dasar = tr.terapkan(matriks, (0, radius * 1.12))
            ujung = tr.terapkan(matriks, (0, panjang))
            segmen.append((cx + dasar[0], cy + dasar[1],
                           cx + ujung[0], cy + ujung[1]))
        renderer.segments(segmen, self.WARNA_SINAR)

        # Badan matahari terisi (Midpoint Circle + garis horizontal).
        renderer.circle(cx, cy, radius, self.WARNA_BADAN, terisi=True)
        renderer.circle(cx, cy, radius * 0.7, self.WARNA_INTI, terisi=True)
        renderer.circle(cx, cy, radius, (255, 230, 120))
