"""Renderer: jembatan antara koordinat dunia dan algoritma gambar manual.

Renderer menyimpan pilihan algoritma garis (DDA/Bresenham) dan menyediakan
method menggambar dalam KOORDINAT DUNIA. Semua method tetap memakai algoritma
manual dari modul line/circle/polygon/curve; pygame hanya dipakai untuk
menyimpan hasil akhir ke layar.
"""

from . import line as garis
from . import circle as lingkaran
from . import polygon as poligon
from . import curve as kurva
from . import transform as tr

MODE_DDA = "dda"
MODE_BRESENHAM = "bresenham"


class Renderer:
    def __init__(self, framebuffer, sistem_koordinat, mode_garis=MODE_BRESENHAM):
        self.fb = framebuffer
        self.koordinat = sistem_koordinat
        self.mode_garis = mode_garis

    # ------------------------------------------------------------------
    # Pengaturan algoritma garis
    # ------------------------------------------------------------------
    def ganti_mode_garis(self, mode):
        if mode in (MODE_DDA, MODE_BRESENHAM):
            self.mode_garis = mode

    def _titik_layar(self, x0, y0, x1, y1):
        """Menghitung koordinat piksel sebuah garis sesuai mode terpilih."""
        if self.mode_garis == MODE_DDA:
            return garis.titik_dda(x0, y0, x1, y1)
        return garis.titik_bresenham(x0, y0, x1, y1)

    def _garis_layar(self, x0, y0, x1, y1, warna):
        """Menggambar garis pada koordinat layar memakai algoritma terpilih."""
        xs, ys = self._titik_layar(x0, y0, x1, y1)
        self.fb.set_piksel_banyak(xs, ys, warna)

    # ------------------------------------------------------------------
    # Primitif dalam koordinat dunia
    # ------------------------------------------------------------------
    def line(self, x0, y0, x1, y1, warna):
        """Garis lurus dua titik koordinat dunia."""
        sx0, sy0 = self.koordinat.ke_layar(x0, y0)
        sx1, sy1 = self.koordinat.ke_layar(x1, y1)
        self._garis_layar(sx0, sy0, sx1, sy1, warna)

    def polyline(self, titik, warna):
        """Menghubungkan daftar titik dunia; piksel digabung dalam satu batch."""
        self.polylines([titik], warna)

    def polylines(self, daftar_polyline, warna):
        """Menggambar beberapa polyline sekaligus dalam satu batch piksel.

        Berguna untuk objek seperti sayap burung (banyak kurva) agar hanya ada
        satu operasi penulisan NumPy per objek.
        """
        xs_semua = []
        ys_semua = []
        for titik in daftar_polyline:
            if len(titik) < 2:
                continue
            for i in range(len(titik) - 1):
                sx0, sy0 = self.koordinat.ke_layar(*titik[i])
                sx1, sy1 = self.koordinat.ke_layar(*titik[i + 1])
                xs, ys = self._titik_layar(sx0, sy0, sx1, sy1)
                xs_semua.extend(xs)
                ys_semua.extend(ys)
        self.fb.set_piksel_banyak(xs_semua, ys_semua, warna)

    def segments(self, daftar_segmen, warna):
        """Menggambar banyak segmen garis terpisah dalam satu batch."""
        xs_semua = []
        ys_semua = []
        for (x0, y0, x1, y1) in daftar_segmen:
            sx0, sy0 = self.koordinat.ke_layar(x0, y0)
            sx1, sy1 = self.koordinat.ke_layar(x1, y1)
            xs, ys = self._titik_layar(sx0, sy0, sx1, sy1)
            xs_semua.extend(xs)
            ys_semua.extend(ys)
        self.fb.set_piksel_banyak(xs_semua, ys_semua, warna)

    def circle(self, cx, cy, radius, warna, terisi=False):
        """Lingkaran dunia (garis tepi Midpoint atau versi terisi)."""
        scx, scy = self.koordinat.ke_layar(cx, cy)
        sr = int(round(self.koordinat.skala_radius(radius)))
        if terisi:
            lingkaran.lingkaran_terisi(self.fb, scx, scy, sr, warna)
        else:
            lingkaran.lingkaran_midpoint(self.fb, scx, scy, sr, warna)

    def polygon(self, titik_dunia, isi=None, tepi=None):
        """Poligon dunia: isi dengan scanline dan/atau garis tepi manual.

        `isi` dan `tepi` adalah warna; beri None bila tidak ingin digambar.
        """
        titik_layar = [self.koordinat.ke_layar(x, y) for (x, y) in titik_dunia]
        if isi is not None:
            poligon.isi_scanline(self.fb, titik_layar, isi)
        if tepi is not None:
            # Gabungkan semua tepi poligon dalam satu batch penulisan piksel.
            xs_semua = []
            ys_semua = []
            n = len(titik_layar)
            for i in range(n):
                x0, y0 = titik_layar[i]
                x1, y1 = titik_layar[(i + 1) % n]
                xs, ys = self._titik_layar(x0, y0, x1, y1)
                xs_semua.extend(xs)
                ys_semua.extend(ys)
            self.fb.set_piksel_banyak(xs_semua, ys_semua, tepi)

    def bezier_kuadratik(self, p0, p1, p2, warna, segmen=24):
        """Kurva Bezier kuadratik dunia, digambar sebagai polyline manual."""
        titik = kurva.bezier_kuadratik(p0, p1, p2, segmen)
        self.polyline(titik, warna)

    def bezier_kubik(self, p0, p1, p2, p3, warna, segmen=30):
        """Kurva Bezier kubik dunia, digambar sebagai polyline manual."""
        titik = kurva.bezier_kubik(p0, p1, p2, p3, segmen)
        self.polyline(titik, warna)

    def isi_bezier_kuadratik(self, p0, p1, p2, isi, segmen=24):
        """Mengisi area di bawah kurva Bezier kuadratik memakai scanline."""
        titik = kurva.bezier_kuadratik(p0, p1, p2, segmen)
        # Tutup kurva ke garis dasar supaya membentuk poligon tertutup.
        titik = titik + [(p2[0], p0[1]), (p0[0], p0[1])]
        self.polygon(titik, isi=isi)

    def polygon_transformasi(self, titik_lokal, matriks, isi=None, tepi=None):
        """Menggambar poligon lokal setelah ditransformasi matriks 3x3."""
        titik_dunia = tr.terapkan_banyak(matriks, titik_lokal)
        self.polygon(titik_dunia, isi=isi, tepi=tepi)

    def circle_transformasi(self, cx, cy, radius, matriks, warna, terisi=False):
        """Menggambar lingkaran lokal setelah ditransformasi (pusat saja).

        Skala radius dihitung dari panjang kolom matriks agar scaling tetap
        terlihat. Rotasi + translasi tidak mengubah radius.
        """
        pusat = tr.terapkan(matriks, (cx, cy))
        skala = (abs(matriks[0, 0]) + abs(matriks[1, 1])) * 0.5
        if skala < 1e-6:
            skala = 1.0
        self.circle(pusat[0], pusat[1], radius * skala, warna, terisi=terisi)

    # ------------------------------------------------------------------
    # Asset (imported PNG)
    # ------------------------------------------------------------------
    def sprite(self, surface, x, y, flip_horizontal=False):
        """Menempelkan asset PNG pada posisi dunia (titik tengah sprite)."""
        if surface is None:
            return
        sx, sy = self.koordinat.ke_layar(x, y)
        lebar, tinggi = surface.get_width(), surface.get_height()
        kiri = sx - lebar // 2
        atas = sy - tinggi // 2
        self.fb.tempel_surface(surface, kiri, atas, flip_horizontal)
