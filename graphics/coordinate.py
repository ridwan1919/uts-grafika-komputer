"""Sistem koordinat dunia -> layar.

Sistem koordinat dunia:
- Titik asal (0, 0) berada di KIRI BAWAH layar.
- Sumbu X ke kanan, sumbu Y ke ATAS (seperti matematika).
- Ukuran dunia default 800 x 600 sama dengan resolusi layar.

Konversi ke layar membalik sumbu Y karena layar pygame memiliki Y ke bawah.
"""


class SistemKoordinat:
    """Mengelola konversi koordinat dunia (Y ke atas) ke koordinat layar."""

    def __init__(self, lebar_dunia=800, tinggi_dunia=600,
                 lebar_layar=800, tinggi_layar=600):
        self.lebar_dunia = lebar_dunia
        self.tinggi_dunia = tinggi_dunia
        self.lebar_layar = lebar_layar
        self.tinggi_layar = tinggi_layar

        # Skala pemetaan dunia -> layar.
        self.skala_x = lebar_layar / lebar_dunia
        self.skala_y = tinggi_layar / tinggi_dunia

    def ke_layar(self, x, y):
        """Mengubah koordinat dunia (x, y) menjadi piksel layar (bulat)."""
        sx = int(round(x * self.skala_x))
        sy = int(round(self.tinggi_layar - 1 - y * self.skala_y))
        return (sx, sy)

    def ke_layar_float(self, x, y):
        """Seperti ke_layar, tetapi mengembalikan nilai pecahan."""
        return (x * self.skala_x, self.tinggi_layar - 1 - y * self.skala_y)

    def ke_dunia(self, sx, sy):
        """Mengubah koordinat piksel layar kembali ke koordinat dunia."""
        x = sx / self.skala_x
        y = (self.tinggi_layar - 1 - sy) / self.skala_y
        return (x, y)

    def skala_radius(self, radius):
        """Mengubah radius dunia menjadi radius layar."""
        return radius * (self.skala_x + self.skala_y) * 0.5

    # ------------------------------------------------------------------
    # Overlay grid dan sumbu koordinat (toggle tombol G)
    # ------------------------------------------------------------------
    def gambar_grid(self, renderer, jarak=50, warna=(60, 70, 95),
                    warna_sumbu=(200, 210, 230)):
        """Menggambar grid dan sumbu koordinat memakai algoritma garis manual."""
        # Garis vertikal (konstan x).
        x = 0
        while x <= self.lebar_dunia:
            renderer.line(x, 0, x, self.tinggi_dunia, warna)
            x += jarak

        # Garis horizontal (konstan y).
        y = 0
        while y <= self.tinggi_dunia:
            renderer.line(0, y, self.lebar_dunia, y, warna)
            y += jarak

        self.gambar_sumbu(renderer, warna_sumbu)

    def gambar_sumbu(self, renderer, warna=(230, 80, 80)):
        """Menggambar sumbu X (merah) dan sumbu Y (hijau) di titik asal."""
        renderer.line(0, 0, self.lebar_dunia, 0, (220, 90, 90))
        renderer.line(0, 0, 0, self.tinggi_dunia, (90, 220, 120))
