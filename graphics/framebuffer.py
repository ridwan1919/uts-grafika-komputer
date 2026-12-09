"""Framebuffer berbasis NumPy.

Seluruh algoritma gambar (garis, lingkaran, poligon, kurva) menulis piksel ke
framebuffer ini, bukan memakai pygame.draw. Framebuffer berupa array NumPy
dengan bentuk (lebar, tinggi, 3) supaya cocok dengan pygame.surfarray yang
mengindeks piksel sebagai [x][y].

Penulisan per baris (hline) memakai slicing NumPy agar pengisian poligon dan
lingkaran tetap cepat walaupun ditulis dengan Python murni.
"""

import numpy as np


class Framebuffer:
    """Buffer piksel RGB 24-bit dengan sistem koordinat layar (0,0 di kiri atas)."""

    def __init__(self, lebar, tinggi):
        self.lebar = lebar
        self.tinggi = tinggi
        # Indexing [x, y, kanal] agar konsisten dengan pygame.surfarray.
        self.buffer = np.zeros((lebar, tinggi, 3), dtype=np.uint8)

    # ------------------------------------------------------------------
    # Operasi dasar
    # ------------------------------------------------------------------
    def isi(self, warna):
        """Mengisi seluruh layar dengan satu warna."""
        self.buffer[:, :, :] = warna

    def set_piksel(self, x, y, warna):
        """Menulis satu piksel dengan pengecekan batas layar."""
        if 0 <= x < self.lebar and 0 <= y < self.tinggi:
            self.buffer[x, y] = warna

    def set_piksel_banyak(self, xs, ys, warna):
        """Menulis banyak piksel sekaligus (batch) memakai NumPy fancy indexing.

        Dipakai oleh algoritma garis/lingkaran: koordinat piksel dikumpulkan
        lebih dulu dalam list Python, lalu satu operasi NumPy menuliskannya.
        Ini jauh lebih cepat daripada memanggil set_piksel per titik.
        """
        if len(xs) == 0 or len(ys) == 0:
            return
        ax = np.asarray(xs, dtype=np.int32).ravel()
        ay = np.asarray(ys, dtype=np.int32).ravel()
        if ax.size != ay.size:
            n = min(ax.size, ay.size)
            ax = ax[:n]
            ay = ay[:n]

        # Jalur cepat: bila semua titik di dalam layar, tulis langsung tanpa
        # membuat mask (mask boolean sangat mahal untuk array kecil).
        if (int(ax.min()) >= 0 and int(ax.max()) < self.lebar
                and int(ay.min()) >= 0 and int(ay.max()) < self.tinggi):
            self.buffer[ax, ay] = warna
            return

        mask = (ax >= 0) & (ax < self.lebar) & (ay >= 0) & (ay < self.tinggi)
        if mask.any():
            self.buffer[ax[mask], ay[mask]] = warna

    def ambil_piksel(self, x, y):
        """Membaca warna satu piksel."""
        if 0 <= x < self.lebar and 0 <= y < self.tinggi:
            return tuple(int(v) for v in self.buffer[x, y])
        return (0, 0, 0)

    def hline(self, x0, x1, y, warna):
        """Mengisi satu garis horizontal (dipakai untuk scanline fill)."""
        if y < 0 or y >= self.tinggi:
            return
        if x0 > x1:
            x0, x1 = x1, x0
        x0 = max(0, int(x0))
        x1 = min(self.lebar - 1, int(x1))
        if x0 <= x1:
            self.buffer[x0:x1 + 1, y] = warna

    def vline(self, y0, y1, x, warna):
        """Mengisi satu garis vertikal."""
        if x < 0 or x >= self.lebar:
            return
        if y0 > y1:
            y0, y1 = y1, y0
        y0 = max(0, int(y0))
        y1 = min(self.tinggi - 1, int(y1))
        if y0 <= y1:
            self.buffer[x, y0:y1 + 1] = warna

    def gradien_vertikal(self, warna_atas, warna_bawah):
        """Mengisi layar dengan gradien vertikal (langit).

        Dihitung vektor dengan NumPy: satu array per baris untuk tiap kanal,
        lalu disiarkan ke seluruh lebar layar sekaligus (jauh lebih cepat
        daripada loop Python per baris).
        """
        t = np.linspace(0.0, 1.0, self.tinggi, dtype=np.float32)
        grad = np.empty((self.tinggi, 3), dtype=np.uint8)
        for kanal in range(3):
            nilai = warna_atas[kanal] + (warna_bawah[kanal] - warna_atas[kanal]) * t
            grad[:, kanal] = np.clip(nilai, 0, 255).astype(np.uint8)
        self.buffer[:, :, :] = grad[None, :, :]

    # ------------------------------------------------------------------
    # Menempelkan surface (asset PNG) dengan alpha blending
    # ------------------------------------------------------------------
    def tempel_surface(self, surface, x, y, flip_horizontal=False):
        """Menempelkan pygame.Surface (RGBA) ke framebuffer dengan alpha blending.

        Parameter x, y adalah koordinat layar pojok kiri atas. Bila
        flip_horizontal=True, gambar dicerminkan mendatar (refleksi).
        """
        import pygame

        src = pygame.surfarray.array3d(surface)
        # array_alpha mengembalikan alpha per piksel (0-255).
        alpha = pygame.surfarray.array_alpha(surface)

        src = src.astype(np.float32)
        alpha = alpha.astype(np.float32) / 255.0

        if flip_horizontal:
            src = src[::-1, :, :]
            alpha = alpha[::-1, :]

        h, w = src.shape[1], src.shape[0]

        # Hitung area irisan dengan layar.
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.lebar, x + w)
        y1 = min(self.tinggi, y + h)
        if x0 >= x1 or y0 >= y1:
            return

        sx0 = x0 - x
        sy0 = y0 - y
        sx1 = sx0 + (x1 - x0)
        sy1 = sy0 + (y1 - y0)

        bagian_src = src[sx0:sx1, sy0:sy1, :]
        bagian_alpha = alpha[sx0:sx1, sy0:sy1][:, :, None]
        bagian_dst = self.buffer[x0:x1, y0:y1, :].astype(np.float32)

        campuran = bagian_src * bagian_alpha + bagian_dst * (1.0 - bagian_alpha)
        self.buffer[x0:x1, y0:y1, :] = campuran.astype(np.uint8)

    # ------------------------------------------------------------------
    # Menempelkan template piksel (hasil render yang sudah di-cache)
    # ------------------------------------------------------------------
    def tempel_mask(self, rgb, mask, x, y):
        """Menempelkan template RGB memakai mask boolean pada posisi (x, y).

        Dipakai untuk objek yang hanya bertranslasi (mis. awan): bentuknya
        dirender sekali, lalu tiap frame cukup digeser tanpa mengulang
        perhitungan kurva/scanline.
        """
        lebar, tinggi = mask.shape
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.lebar, x + lebar)
        y1 = min(self.tinggi, y + tinggi)
        if x0 >= x1 or y0 >= y1:
            return

        sx0 = x0 - x
        sy0 = y0 - y
        sx1 = sx0 + (x1 - x0)
        sy1 = sy0 + (y1 - y0)

        sub_mask = mask[sx0:sx1, sy0:sy1]
        if not sub_mask.any():
            return

        sub_rgb = rgb[sx0:sx1, sy0:sy1]
        self.buffer[x0:x1, y0:y1][sub_mask] = sub_rgb[sub_mask]

    # ------------------------------------------------------------------
    # Mengirim ke surface pygame
    # ------------------------------------------------------------------
    def tampilkan(self, surface):
        """Menyalin isi framebuffer ke pygame.Surface layar."""
        import pygame

        pygame.surfarray.blit_array(surface, self.buffer)
