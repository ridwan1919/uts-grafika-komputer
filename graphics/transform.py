"""Transformasi geometri 2D dengan matriks homogen 3x3.

Semua transformasi direpresentasikan sebagai matriks NumPy 3x3 sehingga
translasi, rotasi, scaling, dan refleksi bisa dikomposisikan dengan perkalian
matriks. Titik disimpan dalam bentuk homogen (x, y, 1).

Catatan orientasi: sistem koordinat dunia memakai sumbu Y ke ATAS, sehingga
rotasi positif berlawanan arah jarum jam seperti pada matematika.
"""

import math
import numpy as np


def identitas():
    """Matriks identitas 3x3."""
    return np.eye(3, dtype=float)


def translasi(tx, ty):
    """Matriks translasi (pergeseran) sebesar (tx, ty)."""
    m = identitas()
    m[0, 2] = tx
    m[1, 2] = ty
    return m


def rotasi(derajat):
    """Matriks rotasi berlawanan arah jarum jam sebesar `derajat`."""
    r = math.radians(derajat)
    c = math.cos(r)
    s = math.sin(r)
    m = identitas()
    m[0, 0] = c
    m[0, 1] = -s
    m[1, 0] = s
    m[1, 1] = c
    return m


def scaling(sx, sy):
    """Matriks penskalaan (perbesaran/penyusutan) terhadap titik asal."""
    m = identitas()
    m[0, 0] = sx
    m[1, 1] = sy
    return m


def refleksi_x():
    """Refleksi terhadap sumbu X (nilai y dikalikan -1)."""
    m = identitas()
    m[1, 1] = -1
    return m


def refleksi_y():
    """Refleksi terhadap sumbu Y (nilai x dikalikan -1)."""
    m = identitas()
    m[0, 0] = -1
    return m


def refleksi_titik_asal():
    """Refleksi terhadap titik asal (x dan y dikalikan -1)."""
    return scaling(-1, -1)


def komposisi(*matriks):
    """Menggabungkan beberapa matriks menjadi satu.

    Urutan perkalian mengikuti urutan argumen: komposisi(A, B, C) = A @ B @ C.
    Artinya transformasi C diterapkan lebih dulu, lalu B, lalu A.
    """
    hasil = identitas()
    for m in matriks:
        hasil = hasil @ m
    return hasil


def rotasi_terhadap_titik(px, py, derajat):
    """Rotasi sebesar `derajat` dengan pusat rotasi di titik (px, py).

    Rumus: T(p) @ R(derajat) @ T(-p)
    """
    return komposisi(translasi(px, py), rotasi(derajat), translasi(-px, -py))


def scaling_terhadap_titik(px, py, sx, sy):
    """Scaling dengan pusat di titik (px, py)."""
    return komposisi(translasi(px, py), scaling(sx, sy), translasi(-px, -py))


def terapkan(matriks, titik):
    """Menerapkan matriks transformasi ke satu titik (x, y).

    Mengembalikan tuple (x', y') tanpa komponen homogen.
    """
    v = np.array([titik[0], titik[1], 1.0], dtype=float)
    hasil = matriks @ v
    return (float(hasil[0]), float(hasil[1]))


def terapkan_banyak(matriks, daftar_titik):
    """Menerapkan matriks transformasi ke banyak titik sekaligus.

    Memakai perkalian matriks batch agar efisien.
    """
    if not daftar_titik:
        return []
    n = len(daftar_titik)
    arr = np.ones((n, 3), dtype=float)
    for i, (x, y) in enumerate(daftar_titik):
        arr[i, 0] = x
        arr[i, 1] = y
    hasil = arr @ matriks.T
    return [(float(hasil[i, 0]), float(hasil[i, 1])) for i in range(n)]
