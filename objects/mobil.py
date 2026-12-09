"""Objek mobil dengan scene graph.

Struktur parent-child:
- root (translasi posisi mobil di jalan)
  |- roda_kiri  (translasi + rotasi, anak dari root)
  |- roda_kanan (translasi + rotasi, anak dari root)
  |- badan      (poligon bodi + jendela + lampu)

Translasi root adalah gerak utama (mobil melintas di jalan). Rotasi roda
dihitung dari jarak tempuh dibagi radius roda agar tampak menggelinding.
"""

import math

from graphics import transform as tr
from graphics.layer import Node, render_node


class Mobil:
    layer = "foreground"

    RADIUS_RODA = 14.0

    def __init__(self, jalur_y=52.0, kecepatan=95.0, offset=200.0, z=80):
        self.jalur_y = jalur_y
        self.kecepatan = kecepatan
        self.offset = offset
        self.z = z

        self.root = Node("mobil", lokal=tr.identitas(), z=z, layer="foreground")
        self.roda_kiri = Node("roda_kiri", gambar=self._gambar_roda,
                              z=z - 1, layer="foreground")
        self.roda_kanan = Node("roda_kanan", gambar=self._gambar_roda,
                               z=z - 1, layer="foreground")
        self.badan = Node("badan_mobil", gambar=self._gambar_badan,
                          z=z, layer="foreground")
        self.root.tambah(self.roda_kiri, self.roda_kanan, self.badan)

    # ------------------------------------------------------------------
    def draw(self, renderer, state):
        lebar = renderer.koordinat.lebar_dunia
        rentang = lebar + 320
        x = ((state.t * self.kecepatan + self.offset) % rentang) - 160
        # Sedikit pantulan halus saat melaju.
        y = self.jalur_y + 1.2 * math.sin(state.t * 9.0)

        self.root.lokal = tr.translasi(x, y)

        # Sudut roda = jarak tempuh / radius (radian) -> derajat.
        sudut = -math.degrees(x / self.RADIUS_RODA)
        # Posisi roda ditentukan relatif terhadap mobil.
        self.roda_kiri.lokal = tr.komposisi(tr.translasi(-34, 14),
                                            tr.rotasi(sudut))
        self.roda_kanan.lokal = tr.komposisi(tr.translasi(34, 14),
                                             tr.rotasi(sudut))

        render_node(self.root, renderer, state)

    # ------------------------------------------------------------------
    def _gambar_badan(self, renderer, dunia, state):
        # Badan bawah mobil.
        badan = [(-60, 18), (60, 18), (60, 38), (50, 46),
                 (-50, 46), (-60, 38)]
        renderer.polygon_transformasi(badan, dunia,
                                      isi=(200, 62, 55),
                                      tepi=(120, 36, 34))

        # Kabin atas.
        kabin = [(-34, 46), (32, 46), (24, 66), (-24, 66)]
        renderer.polygon_transformasi(kabin, dunia,
                                      isi=(184, 52, 48),
                                      tepi=(120, 36, 34))

        # Kaca depan dan belakang.
        kaca_depan = [(20, 48), (31, 48), (24, 63), (14, 63)]
        kaca_belakang = [(-30, 48), (-14, 48), (-14, 63), (-23, 63)]
        renderer.polygon_transformasi(kaca_depan, dunia,
                                      isi=(168, 220, 240),
                                      tepi=(90, 110, 120))
        renderer.polygon_transformasi(kaca_belakang, dunia,
                                      isi=(168, 220, 240),
                                      tepi=(90, 110, 120))

        # Lampu depan dan belakang.
        renderer.circle_transformasi(57, 30, 5, dunia,
                                     (255, 236, 140), terisi=True)
        renderer.circle_transformasi(-58, 30, 4, dunia,
                                     (255, 120, 110), terisi=True)

    # ------------------------------------------------------------------
    def _gambar_roda(self, renderer, dunia, state):
        r = self.RADIUS_RODA
        # Ban luar.
        renderer.circle_transformasi(0, 0, r, dunia,
                                     (34, 34, 40), terisi=True)
        # Velg.
        renderer.circle_transformasi(0, 0, r * 0.62, dunia,
                                     (150, 152, 162), terisi=True)
        renderer.circle_transformasi(0, 0, r * 0.62, dunia,
                                     (90, 92, 100))
        # Jari-jari velg (ikut berputar karena dunia sudah mengandung rotasi).
        pusat = tr.terapkan(dunia, (0, 0))
        segmen = []
        for i in range(6):
            a = math.radians(i * 60)
            ujung = tr.terapkan(dunia, (math.cos(a) * r * 0.58,
                                       math.sin(a) * r * 0.58))
            segmen.append((pusat[0], pusat[1], ujung[0], ujung[1]))
        renderer.segments(segmen, (70, 72, 82))
        # Poros roda.
        renderer.circle_transformasi(0, 0, 3.2, dunia,
                                     (220, 220, 230), terisi=True)
