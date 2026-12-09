"""Objek burung.

- `Burung`      : burung prosedural. Sayap kiri dibentuk dengan kurva Bezier
                  kuadratik, lalu sayap kanan dihasilkan lewat REFLEKSI
                  terhadap sumbu Y agar simetris. Kepakan mengubah posisi ujung
                  sayap (flapping). Lintasan memakai gelombang sinus.
- `BurungAset`  : burung yang memakai asset PNG hasil generate_assets.py
                  (imported asset) yang ditempel ke framebuffer.
"""

import math

from graphics import curve, transform as tr
from graphics.polygon import titik_elips


class Burung:
    layer = "foreground"

    def __init__(self, y=430.0, kecepatan=55.0, amplitudo=22.0, fase=0.0,
                 offset=0.0, ukuran=11.0, z=88):
        self.y = y
        self.kecepatan = kecepatan
        self.amplitudo = amplitudo
        self.fase = fase
        self.offset = offset
        self.ukuran = ukuran
        self.z = z

    def draw(self, renderer, state):
        lebar = renderer.koordinat.lebar_dunia
        rentang = lebar + 260
        x = ((state.t * self.kecepatan + self.offset) % rentang) - 130
        y = self.y + self.amplitudo * math.sin(state.t * 1.4 + self.fase)

        # Nilai kepakan -1..1 diubah menjadi sudut sayap.
        kepak = math.sin(state.t * 8.0 + self.fase)
        s = self.ukuran

        # Sayap kiri: kurva Bezier kuadratik dari badan ke ujung sayap.
        ujung_kiri = (-s, s * (0.15 + 0.65 * kepak))
        kontrol_kiri = (-s * 0.55, s * (0.55 + 0.25 * kepak))
        sayap_kiri = curve.bezier_kuadratik((0, 0), kontrol_kiri,
                                           ujung_kiri, 10)

        # Sayap kanan = refleksi sayap kiri terhadap sumbu Y.
        matriks_refleksi = tr.refleksi_y()
        sayap_kanan = [tr.terapkan(matriks_refleksi, p) for p in sayap_kiri]

        # Translasi ke posisi burung saat ini.
        matriks = tr.translasi(x, y)
        kiri_dunia = tr.terapkan_banyak(matriks, sayap_kiri)
        kanan_dunia = tr.terapkan_banyak(matriks, sayap_kanan)

        # Gambar sayap sebagai garis agak tebal (offset vertikal), satu batch.
        semua_sayap = []
        for off in (-1.0, 0.0, 1.0):
            semua_sayap.append([(px, py + off) for px, py in kiri_dunia])
            semua_sayap.append([(px, py + off) for px, py in kanan_dunia])
        renderer.polylines(semua_sayap, (46, 52, 70))

        # Badan burung (elips) dan paruh.
        renderer.polygon(titik_elips(x, y, 6.0, 3.0, 14), isi=(38, 44, 62))
        renderer.line(x + 5, y, x + 12, y, (232, 176, 64))
        renderer.line(x - 5, y, x - 11, y + 2, (38, 44, 62))


class BurungAset:
    """Burung dari asset PNG (imported asset)."""

    layer = "foreground"

    def __init__(self, surface, y=470.0, kecepatan=38.0, amplitudo=18.0,
                 fase=0.0, offset=120.0, z=95):
        self.surface = surface
        self.y = y
        self.kecepatan = kecepatan
        self.amplitudo = amplitudo
        self.fase = fase
        self.offset = offset
        self.z = z

    def draw(self, renderer, state):
        lebar = renderer.koordinat.lebar_dunia
        rentang = lebar + 200
        x = ((state.t * self.kecepatan + self.offset) % rentang) - 100
        y = self.y + self.amplitudo * math.sin(state.t * 0.9 + self.fase)
        # Asset menghadap kanan; tidak perlu dicerminkan saat bergerak ke kanan.
        renderer.sprite(self.surface, x, y, flip_horizontal=False)
