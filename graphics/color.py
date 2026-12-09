"""Utilitas warna sederhana (RGB 0-255).

Modul ini hanya berisi operasi matematis warna, tidak menggambar apa pun.
"""


def clamp(nilai, minimum=0, maksimum=255):
    """Membatasi sebuah bilangan agar berada di antara minimum dan maksimum."""
    if nilai < minimum:
        return minimum
    if nilai > maksimum:
        return maksimum
    return nilai


def lerp(a, b, t):
    """Interpolasi linear antara a dan b berdasarkan t (0..1)."""
    return a + (b - a) * t


def lerp_warna(warna_a, warna_b, t):
    """Interpolasi linear dua warna RGB.

    t = 0 menghasilkan warna_a, t = 1 menghasilkan warna_b.
    """
    t = max(0.0, min(1.0, t))
    return (
        int(clamp(lerp(warna_a[0], warna_b[0], t))),
        int(clamp(lerp(warna_a[1], warna_b[1], t))),
        int(clamp(lerp(warna_a[2], warna_b[2], t))),
    )


def gelapkan(warna, faktor=0.75):
    """Mengembalikan versi warna yang lebih gelap."""
    return (
        int(clamp(warna[0] * faktor)),
        int(clamp(warna[1] * faktor)),
        int(clamp(warna[2] * faktor)),
    )


def terangkan(warna, faktor=1.2):
    """Mengembalikan versi warna yang lebih terang."""
    return (
        int(clamp(warna[0] * faktor)),
        int(clamp(warna[1] * faktor)),
        int(clamp(warna[2] * faktor)),
    )
