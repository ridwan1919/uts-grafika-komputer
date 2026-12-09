"""Script pembuat asset PNG sederhana (imported asset).

Menghasilkan `assets/burung.png`: siluet burung 64x64 dengan latar transparan.
Piksel ditulis manual memakai uji titik-dalam-elips dan titik-dalam-poligon,
tanpa memakai pygame.draw.

Jalankan:  python generate_assets.py
"""

import os
import sys

import pygame

LEBAR = 64
TINGGI = 64


def titik_dalam_poligon(x, y, poligon):
    """Uji titik (x, y) di dalam poligon dengan ray casting."""
    di_dalam = False
    n = len(poligon)
    j = n - 1
    for i in range(n):
        xi, yi = poligon[i]
        xj, yj = poligon[j]
        if ((yi > y) != (yj > y)) and \
                (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            di_dalam = not di_dalam
        j = i
    return di_dalam


def dalam_elips(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def buat_aset(path=None):
    """Membuat file asset burung PNG dan mengembalikan path-nya."""
    if path is None:
        folder = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(folder, "assets", "burung.png")

    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Definisi bentuk (koordinat layar 64x64, y ke bawah).
    sayap_kiri = [(32, 33), (10, 12), (27, 36)]
    sayap_kanan = [(32, 33), (54, 14), (38, 36)]
    ekor = [(17, 37), (3, 45), (19, 43)]
    paruh = [(48, 31), (59, 30), (48, 36)]

    permukaan = pygame.Surface((LEBAR, TINGGI), pygame.SRCALPHA)
    permukaan.fill((0, 0, 0, 0))

    warna_sayap = (30, 36, 52)
    warna_badan = (38, 44, 62)
    warna_ekor = (30, 36, 52)
    warna_paruh = (232, 176, 64)
    warna_mata = (240, 244, 250)

    for x in range(LEBAR):
        for y in range(TINGGI):
            warna = None

            # Sayap (di belakang badan).
            if titik_dalam_poligon(x, y, sayap_kiri) or \
                    titik_dalam_poligon(x, y, sayap_kanan):
                warna = warna_sayap

            # Ekor.
            if titik_dalam_poligon(x, y, ekor):
                warna = warna_ekor

            # Badan (elips).
            if dalam_elips(x, y, 30, 35, 15, 8):
                warna = warna_badan

            # Kepala (lingkaran).
            if (x - 43) ** 2 + (y - 30) ** 2 <= 6.5 ** 2:
                warna = warna_badan

            # Paruh.
            if titik_dalam_poligon(x, y, paruh):
                warna = warna_paruh

            # Mata.
            if (x - 45) ** 2 + (y - 28) ** 2 <= 1.8 ** 2:
                warna = warna_mata

            if warna is not None:
                permukaan.set_at((x, y), (*warna, 255))

    pygame.image.save(permukaan, path)
    return path


def main():
    path = buat_aset()
    print(f"Aset berhasil dibuat: {path}")


if __name__ == "__main__":
    pygame.init()
    main()
