"""Objek kincir angin memakai scene graph.

Struktur parent-child:
- root (translasi ke posisi kincir)
  |- menara  (badan menara + atap)
  |- baling  (baling-baling, berputar terhadap poros)

Karena baling-baling adalah anak dari root, ia otomatis ikut posisi kincir,
dan rotasinya diterapkan secara lokal. Ini mendemonstrasikan komposisi matriks.
"""

import math

from graphics import transform as tr
from graphics.layer import Node, LatarStatis
from graphics.polygon import titik_elips


class _MenaraCache:
    """Pembungkus agar menara statis bisa di-cache oleh LatarStatis."""

    def __init__(self, induk):
        self.induk = induk

    def draw(self, renderer, state):
        self.induk._gambar_menara(renderer, self.induk._dunia_root, state)


class Kincir:
    layer = "midground"

    def __init__(self, x, basis_y=150.0, z=70):
        self.x = x
        self.basis_y = basis_y
        self.z = z
        self._dunia_root = tr.translasi(x, basis_y)

        self.root = Node("kincir", lokal=self._dunia_root,
                         z=z, layer="midground")
        self.menara = Node("menara", gambar=self._gambar_menara,
                           z=z, layer="midground")
        self.baling = Node("baling-baling", gambar=self._gambar_baling,
                           z=z + 1, layer="midground")
        self.root.tambah(self.menara, self.baling)

        # Menara tidak bergerak -> cache. Baling-baling tetap dinamis.
        self._cache_menara = LatarStatis([_MenaraCache(self)],
                                         layer="midground", z=z)

    # ------------------------------------------------------------------
    def draw(self, renderer, state):
        # Menara dari cache (dirender ulang hanya jika mode garis berubah).
        self._cache_menara.draw(renderer, state)

        # Rotasi baling-baling terhadap poros (translasi poros @ rotasi).
        sudut = state.t * 72.0
        self.baling.lokal = tr.komposisi(tr.translasi(0, 232),
                                         tr.rotasi(sudut))

        # Susun matriks dunia baling-baling lewat scene graph (parent -> anak).
        kumpulan = self.baling.kumpulkan(self.root.lokal)
        kumpulan.sort(key=lambda item: (item[0], item[1]))
        for _urutan, _z, fungsi, dunia, _simpul in kumpulan:
            fungsi(renderer, dunia, state)

    # ------------------------------------------------------------------
    def _gambar_menara(self, renderer, dunia, state):
        # Bayangan.
        renderer.polygon(titik_elips(self.x, self.basis_y + 3, 40, 7, 24),
                         isi=(70, 126, 76))

        # Badan menara (trapesium).
        menara = [(-30, 0), (30, 0), (14, 220), (-14, 220)]
        renderer.polygon_transformasi(menara, dunia,
                                      isi=(224, 210, 186),
                                      tepi=(132, 116, 92))

        # Garis-garis papan menara.
        for y in (40, 80, 120, 160, 200):
            setengah = 30 - (30 - 14) * (y / 220.0)
            p0 = tr.terapkan(dunia, (-setengah, y))
            p1 = tr.terapkan(dunia, (setengah, y))
            renderer.line(p0[0], p0[1], p1[0], p1[1], (170, 152, 124))

        # Pintu kecil di bawah.
        pintu = [(-12, 0), (12, 0), (12, 34), (-12, 34)]
        renderer.polygon_transformasi(pintu, dunia,
                                      isi=(120, 82, 52),
                                      tepi=(80, 52, 32))

        # Poros/atap kincir.
        renderer.circle_transformasi(0, 232, 17, dunia,
                                     (120, 96, 74), terisi=True)

    # ------------------------------------------------------------------
    def _gambar_baling(self, renderer, dunia, state):
        # Satu bilah dasar mengarah ke sumbu +x.
        bilah_dasar = [(6, -4), (74, -9), (86, 0), (74, 9), (6, 4)]

        for i in range(4):
            rotasi = tr.rotasi(i * 90.0)
            bilah = tr.terapkan_banyak(rotasi, bilah_dasar)
            renderer.polygon_transformasi(bilah, dunia,
                                          isi=(232, 224, 204),
                                          tepi=(150, 128, 98))

            # Rangka bilah (garis tengah).
            tengah0 = tr.terapkan(dunia, tr.terapkan(rotasi, (8, 0)))
            tengah1 = tr.terapkan(dunia, tr.terapkan(rotasi, (82, 0)))
            renderer.line(tengah0[0], tengah0[1],
                          tengah1[0], tengah1[1], (168, 144, 110))

        # Hub baling-baling.
        renderer.circle_transformasi(0, 0, 10, dunia,
                                     (130, 100, 70), terisi=True)
