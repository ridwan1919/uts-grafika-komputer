"""Objek awan.

Bentuk awan dibangun dari beberapa segmen kurva Bezier kuadratik (manual),
lalu diisi memakai scanline fill poligon. Awan bergerak translasi dari kiri ke
kanan dan kembali ke awal (loop).

Karena awan hanya bertranslasi (bentuknya tidak berubah), hasil render bentuk
di-cache sebagai template piksel. Tiap frame template cukup digeser, sehingga
perhitungan kurva Bezier dan scanline tidak diulang terus-menerus.
"""

import numpy as np

from graphics import curve
from graphics.coordinate import SistemKoordinat
from graphics.framebuffer import Framebuffer
from graphics.renderer import Renderer


class Awan:
    layer = "background"

    def __init__(self, x, y, skala=1.0, kecepatan=18.0, z=20, fase=0.0,
                 warna=(248, 250, 253), tepi=(206, 216, 232)):
        self.x = x
        self.y = y
        self.skala = skala
        self.kecepatan = kecepatan
        self.z = z
        self.fase = fase
        self.warna = warna
        self.tepi = tepi
        self.bentuk = self._buat_bentuk(skala)
        self._templates = {}

    def _buat_bentuk(self, s):
        """Membangun siluet awan dari rangkaian Bezier kuadratik."""
        w2 = 90.0 * s
        h = 70.0 * s
        segmen = [
            ((-w2, 0.0), (-w2 * 0.95, h * 0.55), (-w2 * 0.55, h * 0.50)),
            ((-w2 * 0.55, h * 0.50), (-w2 * 0.50, h * 1.10), (-w2 * 0.10, h * 0.80)),
            ((-w2 * 0.10, h * 0.80), (w2 * 0.12, h * 1.45), (w2 * 0.34, h * 0.64)),
            ((w2 * 0.34, h * 0.64), (w2 * 0.62, h * 0.76), (w2 * 0.72, h * 0.26)),
            ((w2 * 0.72, h * 0.26), (w2 * 0.95, h * 0.18), (w2, 0.0)),
        ]
        titik = curve.gabung_segmen(segmen, segmen=10)
        # Tutup bagian bawah awan menjadi poligon tertutup.
        titik.append((-w2, 0.0))
        return titik

    def _buat_template(self, renderer):
        """Merender bentuk awan sekali ke template piksel kecil (per mode garis)."""
        koordinat = renderer.koordinat
        layar = [koordinat.ke_layar(px, py) for px, py in self.bentuk]

        margin = 2
        minx = min(p[0] for p in layar) - margin
        maxx = max(p[0] for p in layar) + margin
        miny = min(p[1] for p in layar) - margin
        maxy = max(p[1] for p in layar) + margin
        w = maxx - minx + 1
        h = maxy - miny + 1

        fb = Framebuffer(w, h)
        koord_lokal = SistemKoordinat(w, h, w, h)
        renderer_lokal = Renderer(fb, koord_lokal, renderer.mode_garis)

        # Petakan koordinat layar global menjadi koordinat lokal template.
        titik_lokal = [(sx - minx, h - 1 - (sy - miny)) for sx, sy in layar]
        renderer_lokal.polygon(titik_lokal, isi=self.warna, tepi=self.tepi)

        rgb = fb.buffer.copy()
        mask = np.any(rgb != 0, axis=2)
        return rgb, mask, minx, miny

    def draw(self, renderer, state):
        lebar = renderer.koordinat.lebar_dunia
        rentang = lebar + 400
        x = ((self.x + state.t * self.kecepatan + self.fase) % rentang) - 200

        template = self._templates.get(renderer.mode_garis)
        if template is None:
            template = self._buat_template(renderer)
            self._templates[renderer.mode_garis] = template

        rgb, mask, minx, miny = template
        koordinat = renderer.koordinat
        dest_x = int(round(minx + x * koordinat.skala_x))
        dest_y = int(round(miny - self.y * koordinat.skala_y))
        renderer.fb.tempel_mask(rgb, mask, dest_x, dest_y)
