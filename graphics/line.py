"""Algoritma pembangkitan garis: DDA dan Bresenham.

Kedua fungsi bekerja pada koordinat PIKsel layar (bukan koordinat dunia).
Fungsi-fungsi ini adalah implementasi manual, tidak memakai pygame.draw.line.

Untuk performa, koordinat piksel dikumpulkan lebih dulu lewat `titik_dda` /
`titik_bresenham`, lalu Renderer bisa menggabungkan beberapa segmen menjadi
satu operasi penulisan NumPy (`set_piksel_banyak`).
"""


def titik_dda(x0, y0, x1, y1):
    """Menghitung daftar koordinat piksel garis dengan algoritma DDA.

    DDA menghitung jumlah langkah berdasarkan selisih koordinat terbesar,
    lalu menambahkan inkremen pecahan setiap langkah.
    """
    dx = x1 - x0
    dy = y1 - y0
    langkah = int(max(abs(dx), abs(dy)))

    if langkah == 0:
        return [int(round(x0))], [int(round(y0))]

    x_inc = dx / langkah
    y_inc = dy / langkah

    xs = []
    ys = []
    x = float(x0)
    y = float(y0)
    for _ in range(langkah + 1):
        xs.append(int(round(x)))
        ys.append(int(round(y)))
        x += x_inc
        y += y_inc
    return xs, ys


def titik_bresenham(x0, y0, x1, y1):
    """Menghitung daftar koordinat piksel garis dengan algoritma Bresenham.

    Memakai variabel error (integer) untuk menentukan piksel berikutnya tanpa
    operasi bilangan pecahan, sehingga cepat dan bebas pembulatan.
    """
    x0 = int(round(x0))
    y0 = int(round(y0))
    x1 = int(round(x1))
    y1 = int(round(y1))

    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    galat = dx + dy

    xs = []
    ys = []
    while True:
        xs.append(x0)
        ys.append(y0)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * galat
        if e2 >= dy:
            galat += dy
            x0 += sx
        if e2 <= dx:
            galat += dx
            y0 += sy
    return xs, ys


def garis_dda(fb, x0, y0, x1, y1, warna):
    """Menggambar garis DDA langsung ke framebuffer."""
    xs, ys = titik_dda(x0, y0, x1, y1)
    fb.set_piksel_banyak(xs, ys, warna)


def garis_bresenham(fb, x0, y0, x1, y1, warna):
    """Menggambar garis Bresenham langsung ke framebuffer."""
    xs, ys = titik_bresenham(x0, y0, x1, y1)
    fb.set_piksel_banyak(xs, ys, warna)
