"""Algoritma poligon: garis tepi dan scanline fill.

`isi_scanline` mengisi poligon dengan aturan even-odd. Titik boleh diberikan
dalam urutan searah jarum jam maupun berlawanan. Penulisan piksel dilakukan
per garis horizontal memakai slice NumPy agar cepat.
"""


def garis_tepi_poligon(titik, warna, fungsi_garis):
    """Menggambar garis tepi poligon dengan menghubungkan titik berurutan.

    `fungsi_garis` adalah fungsi/closure dengan tanda tangan
    (x0, y0, x1, y1, warna). Renderer meneruskan metode yang sudah terikat ke
    framebuffer sehingga pilihan algoritma (DDA/Bresenham) tetap berlaku.
    """
    n = len(titik)
    if n < 2:
        return
    for i in range(n):
        x0, y0 = titik[i]
        x1, y1 = titik[(i + 1) % n]
        fungsi_garis(x0, y0, x1, y1, warna)


def isi_scanline(fb, titik, warna):
    """Mengisi poligon dengan algoritma scanline (even-odd rule).

    Versi vektor: titik potong semua sisi untuk semua baris pindai dihitung
    sekaligus dengan NumPy, diurutkan per baris, lalu pasangan kiri-kanan
    diisi sebagai garis horizontal. Ini jauh lebih cepat daripada loop
    Python baris x sisi, terutama untuk poligon dengan banyak titik (awan).
    """
    import math
    import numpy as np

    n = len(titik)
    if n < 3:
        return

    daftar_x = []
    daftar_baris = []

    for i in range(n):
        x1, y1 = titik[i]
        x2, y2 = titik[(i + 1) % n]
        if y1 == y2:
            continue

        lo = min(y1, y2)
        hi = max(y1, y2)

        # Baris pindai y memakai titik tengah y + 0.5.
        r0 = int(math.ceil(lo - 0.5))
        r1 = int(math.ceil(hi - 0.5)) - 1
        if r1 < r0:
            continue

        baris = np.arange(r0, r1 + 1, dtype=np.float64)
        y_tengah = baris + 0.5
        t = (y_tengah - y1) / (y2 - y1)
        x_potong = x1 + t * (x2 - x1)

        daftar_x.append(x_potong)
        daftar_baris.append(baris.astype(np.int32))

    if not daftar_x:
        return

    xs = np.concatenate(daftar_x)
    baris = np.concatenate(daftar_baris)

    # Urutkan berdasarkan baris lalu x.
    indeks = np.lexsort((xs, baris))
    xs = xs[indeks]
    baris = baris[indeks]

    # Jumlah titik potong per baris harus genap (poligon tertutup), sehingga
    # pasangan (0,1), (2,3), ... adalah rentang isi.
    if len(xs) % 2 != 0:
        xs = xs[:-1]
        baris = baris[:-1]

    x_kiri = np.round(xs[0::2]).astype(np.int32)
    x_kanan = np.round(xs[1::2]).astype(np.int32)
    y_baris = baris[0::2]

    # Batasi ke area layar.
    mask = (y_baris >= 0) & (y_baris < fb.tinggi)
    x_kiri = x_kiri[mask]
    x_kanan = x_kanan[mask]
    y_baris = y_baris[mask]

    for a, b, y in zip(x_kiri, x_kanan, y_baris):
        fb.hline(int(a), int(b), int(y), warna)


def titik_elips(cx, cy, rx, ry, segmen=32):
    """Menghasilkan titik-titik elips (dipakai untuk bayangan objek).

    Elips adalah hasil scaling dari lingkaran, sehingga cocok untuk
    mendemonstrasikan transformasi scaling.
    """
    import math

    titik = []
    for i in range(segmen):
        sudut = 2.0 * math.pi * i / segmen
        titik.append((cx + rx * math.cos(sudut), cy + ry * math.sin(sudut)))
    return titik
