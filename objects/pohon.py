"""Objek pohon: batang (poligon) dan tajuk (kumpulan lingkaran terisi).

Tajuk bergoyang memakai komposisi matriks rotasi + scaling terhadap titik
pusatnya, mendemonstrasikan transformasi geometri gabungan.
"""

import math

from graphics import transform as tr
from graphics.polygon import titik_elips


class Pohon:
    layer = "midground"

    # (offset_x, offset_y, radius, warna) relatif terhadap pusat tajuk.
    BLOBS = [
        (-18.0, 0.0, 27.0, (54, 128, 70)),
        (2.0, 12.0, 31.0, (68, 148, 82)),
        (21.0, -1.0, 24.0, (58, 136, 74)),
        (-2.0, -17.0, 23.0, (84, 168, 96)),
    ]

    def __init__(self, x, basis_y=150.0, skala=1.0, z=65, fase=0.0,
                 bagian="semua"):
        self.x = x
        self.basis_y = basis_y
        self.skala = skala
        self.z = z
        self.fase = fase
        self.bagian = bagian

    def draw(self, renderer, state):
        if self.bagian in ("semua", "batang"):
            self.gambar_batang(renderer, state)
        if self.bagian in ("semua", "tajuk"):
            self.gambar_tajuk(renderer, state)

    def gambar_batang(self, renderer, state):
        """Menggambar bayangan dan batang pohon (bagian statis)."""
        x = self.x
        base = self.basis_y
        s = self.skala

        # Bayangan pohon.
        renderer.polygon(titik_elips(x, base + 3, 30 * s, 6 * s, 24),
                         isi=(70, 126, 76))

        # Batang pohon (poligon).
        batang = [(x - 7 * s, base), (x + 7 * s, base),
                  (x + 4 * s, base + 64 * s), (x - 4 * s, base + 64 * s)]
        renderer.polygon(batang, isi=(122, 86, 54),
                         tepi=(88, 58, 38))
        renderer.line(x, base + 8, x, base + 58 * s, (96, 66, 44))

    def gambar_tajuk(self, renderer, state):
        """Menggambar tajuk yang bergoyang (bagian dinamis)."""
        x = self.x
        base = self.basis_y
        s = self.skala

        # Pusat tajuk dan matriks goyangan (rotasi + scaling kecil).
        pusat = (x, base + 98 * s)
        goyang = math.sin(state.t * 1.5 + self.fase)
        matriks = tr.komposisi(
            tr.translasi(pusat[0], pusat[1]),
            tr.rotasi(goyang * 3.0),
            tr.scaling(1.0 + 0.035 * goyang, 1.0 - 0.015 * goyang),
            tr.translasi(-pusat[0], -pusat[1]),
        )

        for ox, oy, radius, warna in self.BLOBS:
            titik = tr.terapkan(matriks, (x + ox * s, pusat[1] + oy * s))
            renderer.circle(titik[0], titik[1], radius * s,
                            warna, terisi=True)
