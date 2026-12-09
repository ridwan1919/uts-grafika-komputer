"""Objek bukit dan gunung.

Keduanya adalah poligon yang diisi dengan scanline fill dan diberi garis tepi
memakai algoritma garis manual. Bukit dibentuk dari beberapa gelombang sinus,
gunung berupa poligon segitiga dengan tutup salju.
"""

import math

from graphics.color import gelapkan


class Bukit:
    layer = "background"

    def __init__(self, basis_y=150.0, amplitudo=50.0, warna=(86, 148, 104),
                 z=30, fase=0.0, jumlah=14):
        self.basis_y = basis_y
        self.amplitudo = amplitudo
        self.warna = warna
        self.z = z
        self.fase = fase
        self.jumlah = jumlah

    def _buat_titik(self, lebar):
        titik = []
        for i in range(self.jumlah + 1):
            x = lebar * i / self.jumlah
            gelombang = math.sin(i * 0.85 + self.fase)
            gelombang += 0.45 * math.sin(i * 2.1 + self.fase * 1.7)
            y = self.basis_y + self.amplitudo * (0.55 + 0.45 * gelombang)
            titik.append((x, y))
        # Tutup poligon ke bawah layar supaya area terisi penuh.
        titik.append((lebar, 0.0))
        titik.append((0.0, 0.0))
        return titik

    def draw(self, renderer, state):
        lebar = renderer.koordinat.lebar_dunia
        titik = self._buat_titik(lebar)
        renderer.polygon(titik, isi=self.warna, tepi=gelapkan(self.warna, 0.7))


class Gunung:
    layer = "background"

    def __init__(self, x, basis_y=150.0, tinggi=140.0, lebar=260.0,
                 warna=(120, 142, 172), z=25):
        self.x = x
        self.basis_y = basis_y
        self.tinggi = tinggi
        self.lebar = lebar
        self.warna = warna
        self.z = z

    @staticmethod
    def _interpolasi(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def draw(self, renderer, state):
        kiri = (self.x - self.lebar / 2, self.basis_y)
        kanan = (self.x + self.lebar / 2, self.basis_y)
        puncak = (self.x, self.basis_y + self.tinggi)

        renderer.polygon([kiri, kanan, puncak], isi=self.warna,
                         tepi=gelapkan(self.warna, 0.65))

        # Tutup salju: potongan atas gunung diwarnai putih.
        kiri_salju = self._interpolasi(kiri, puncak, 0.68)
        kanan_salju = self._interpolasi(kanan, puncak, 0.68)
        tengah_kiri = self._interpolasi(kiri, puncak, 0.80)
        tengah_kanan = self._interpolasi(kanan, puncak, 0.80)
        salju = [
            kiri_salju,
            puncak,
            kanan_salju,
            tengah_kanan,
            (self.x + 8, self.basis_y + self.tinggi * 0.82),
            (self.x, self.basis_y + self.tinggi * 0.72),
            (self.x - 10, self.basis_y + self.tinggi * 0.84),
            tengah_kiri,
        ]
        renderer.polygon(salju, isi=(245, 249, 255),
                         tepi=(210, 220, 235))
