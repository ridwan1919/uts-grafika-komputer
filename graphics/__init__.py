"""Paket grafika komputer: implementasi manual algoritma gambar 2D.

Modul:
- coordinate : sistem koordinat dunia -> layar.
- line       : algoritma DDA dan Bresenham.
- circle     : Midpoint Circle (outline & filled).
- polygon    : garis tepi poligon dan scanline fill.
- curve      : Bezier kuadratik & kubik.
- transform  : matriks homogen 3x3 (translasi, rotasi, scaling, refleksi).
- framebuffer: buffer piksel NumPy.
- renderer   : jembatan koordinat dunia + algoritma gambar.
- layer      : layer, z-order, scene graph.
- animation  : game clock, FPS, timeline.
"""
