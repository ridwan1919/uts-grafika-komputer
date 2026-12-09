"""Objek rumah: persegi (badan) + segitiga (atap) + jendela dan pintu.

Semua bentuk adalah poligon yang diisi dengan scanline fill; garis tepi dan
detail jendela memakai algoritma garis manual.
"""

from graphics.color import gelapkan
from graphics.polygon import titik_elips


class Rumah:
    layer = "midground"

    def __init__(self, x, basis_y=150.0, z=60):
        self.x = x
        self.basis_y = basis_y
        self.z = z

    def draw(self, renderer, state):
        x = self.x
        base = self.basis_y
        kiri = x - 58
        kanan = x + 58
        atas_badan = base + 78

        # Bayangan di tanah (elips = lingkaran yang di-scaling).
        renderer.polygon(titik_elips(x, base + 4, 74, 9, 28),
                         isi=(70, 128, 76))

        # Badan rumah (persegi panjang).
        badan = [(kiri, base), (kanan, base), (kanan, atas_badan),
                 (kiri, atas_badan)]
        renderer.polygon(badan, isi=(233, 214, 170),
                         tepi=(122, 100, 70))

        # Atap (segitiga).
        atap = [(kiri - 12, atas_badan), (kanan + 12, atas_badan),
                (x, atas_badan + 58)]
        renderer.polygon(atap, isi=(188, 78, 60), tepi=(118, 46, 38))

        # Cerobong asap.
        cerobong = [(x + 26, atas_badan + 34), (x + 42, atas_badan + 34),
                    (x + 42, atas_badan + 62), (x + 26, atas_badan + 62)]
        renderer.polygon(cerobong, isi=(150, 92, 70),
                         tepi=gelapkan((150, 92, 70), 0.7))

        # Pintu.
        pintu = [(x - 15, base), (x + 15, base), (x + 15, base + 42),
                 (x - 15, base + 42)]
        renderer.polygon(pintu, isi=(126, 84, 52), tepi=(84, 54, 34))
        renderer.circle(x + 9, base + 20, 2.2, (238, 214, 120), terisi=True)

        # Dua jendela dengan garis silang.
        for wx in (kiri + 18, kanan - 36):
            jendela = [(wx, base + 30), (wx + 22, base + 30),
                       (wx + 22, base + 58), (wx, base + 58)]
            renderer.polygon(jendela, isi=(168, 220, 240),
                             tepi=(92, 92, 100))
            renderer.line(wx + 11, base + 30, wx + 11, base + 58, (92, 92, 100))
            renderer.line(wx, base + 44, wx + 22, base + 44, (92, 92, 100))
