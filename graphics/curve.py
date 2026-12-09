"""Kurva Bezier kuadratik dan kubik (implementasi manual).

Kurva dihitung dengan rumus polinomial Bernstein, lalu diambil sampel titik
sepanjang parameter t (0..1). Hasilnya berupa daftar titik yang bisa
digambar sebagai polyline memakai algoritma garis (DDA/Bresenham).
"""


def bezier_kuadratik(p0, p1, p2, segmen=24):
    """Menghasilkan sampel titik kurva Bezier kuadratik.

    B(t) = (1-t)^2 * P0 + 2(1-t)t * P1 + t^2 * P2
    """
    titik = []
    for i in range(segmen + 1):
        t = i / segmen
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        titik.append((x, y))
    return titik


def bezier_kubik(p0, p1, p2, p3, segmen=30):
    """Menghasilkan sampel titik kurva Bezier kubik.

    B(t) = (1-t)^3 P0 + 3(1-t)^2 t P1 + 3(1-t) t^2 P2 + t^3 P3
    """
    titik = []
    for i in range(segmen + 1):
        t = i / segmen
        u = 1.0 - t
        x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] \
            + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] \
            + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        titik.append((x, y))
    return titik


def gabung_segmen(daftar_segmen, segmen=20):
    """Menggabungkan beberapa segmen Bezier kuadratik menjadi satu polyline.

    `daftar_segmen` berisi tuple (p0, p1, p2). Titik sambung tidak diduplikasi.
    """
    hasil = []
    for i, (p0, p1, p2) in enumerate(daftar_segmen):
        bagian = bezier_kuadratik(p0, p1, p2, segmen)
        if i > 0:
            bagian = bagian[1:]
        hasil.extend(bagian)
    return hasil
