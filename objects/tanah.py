"""Objek tanah/rumput dan jalan.

Tanah berupa poligon terisi (scanline), rumput dan jalan digambar dengan
algoritma garis manual. Jalan memakai poligon + garis putus-putus.
"""

from graphics.color import gelapkan


class Tanah:
    layer = "midground"
    z = 50

    def __init__(self, tinggi_tanah=150.0, warna=(90, 162, 92)):
        self.tinggi_tanah = tinggi_tanah
        self.warna = warna

    def draw(self, renderer, state):
        lebar = renderer.koordinat.lebar_dunia
        h = self.tinggi_tanah

        # Poligon tanah/rumput.
        titik = [(0, 0), (lebar, 0), (lebar, h), (0, h)]
        renderer.polygon(titik, isi=self.warna, tepi=gelapkan(self.warna, 0.7))

        # Tekstur rumput: garis-garis pendek dengan pola deterministik.
        for i in range(140):
            gx = (i * 53 + 17) % lebar
            gy = 8 + (i * 37) % int(h - 12)
            panjang = 4 + (i * 7) % 7
            renderer.line(gx, gy, gx + 2, gy + panjang, (66, 138, 74))

        # Bunga kecil: tangkai + lingkaran terisi.
        for i in range(24):
            fx = (i * 97 + 40) % lebar
            fy = 12 + (i * 61) % int(h - 24)
            renderer.line(fx, fy, fx, fy + 6, (70, 140, 80))
            warna_bunga = [(240, 120, 150), (250, 210, 90), (245, 245, 245)][i % 3]
            renderer.circle(fx, fy + 7, 3, warna_bunga, terisi=True)


class Jalan:
    layer = "midground"
    z = 55

    def __init__(self, bawah=40.0, atas=108.0, warna=(72, 74, 84)):
        self.bawah = bawah
        self.atas = atas
        self.warna = warna

    def draw(self, renderer, state):
        lebar = renderer.koordinat.lebar_dunia

        # Badan jalan (poligon terisi).
        badan = [(0, self.bawah), (lebar, self.bawah),
                 (lebar, self.atas), (0, self.atas)]
        renderer.polygon(badan, isi=self.warna, tepi=(48, 50, 58))

        # Marka tengah putus-putus memakai algoritma garis.
        y_tengah = (self.bawah + self.atas) / 2
        x = 0
        while x < lebar:
            renderer.line(x, y_tengah, x + 32, y_tengah, (232, 224, 130))
            x += 58

        # Garis tepi jalan.
        renderer.line(0, self.bawah + 3, lebar, self.bawah + 3, (210, 210, 214))
        renderer.line(0, self.atas - 3, lebar, self.atas - 3, (210, 210, 214))
