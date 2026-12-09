"""Layering, z-order, dan scene graph sederhana.

- `Layer`  : mendefinisikan urutan lapisan (background < midground < foreground).
- `Scene`  : menampung objek, mengurutkan berdasarkan (layer, z_index), lalu
             merender. Inilah sistem z-order.
- `Node`   : simpul scene graph dengan matriks lokal. Transformasi dunia sebuah
             simpul = matriks induk @ matriks lokal, sehingga anak otomatis
             mengikuti induk (misalnya roda mengikuti mobil).
"""

from . import transform as tr
import numpy as np


class Layer:
    """Representasi satu lapisan scene beserta urutannya."""

    def __init__(self, nama, urutan):
        self.nama = nama
        self.urutan = urutan

    def __repr__(self):
        return f"Layer({self.nama!r}, {self.urutan})"


# Lapisan standar proyek.
LAYER_BACKGROUND = "background"
LAYER_MIDGROUND = "midground"
LAYER_FOREGROUND = "foreground"
LAYER_UI = "ui"

URUTAN_LAYER = {
    LAYER_BACKGROUND: 0,
    LAYER_MIDGROUND: 1,
    LAYER_FOREGROUND: 2,
    LAYER_UI: 3,
}


class Node:
    """Simpul scene graph dengan transformasi lokal dan z-index."""

    def __init__(self, nama, gambar=None, lokal=None, z=0.0,
                 layer=LAYER_MIDGROUND):
        self.nama = nama
        self.gambar = gambar          # callable(renderer, matriks_dunia, state)
        self.lokal = lokal if lokal is not None else tr.identitas()
        self.z = z
        self.layer = layer
        self.anak = []

    def tambah(self, *simpul):
        for s in simpul:
            self.anak.append(s)
        return self

    def kumpulkan(self, induk=None, hasil=None):
        """Mengumpulkan seluruh simpul beserta matriks dunianya.

        Urutan hasil diurutkan berdasarkan (urutan layer, z) sehingga z-order
        tetap terjaga di dalam satu pohon scene graph.
        """
        if hasil is None:
            hasil = []
        if induk is None:
            induk = tr.identitas()

        dunia = induk @ self.lokal
        if self.gambar is not None:
            hasil.append((URUTAN_LAYER.get(self.layer, 0), self.z, self.gambar,
                          dunia, self))
        for a in self.anak:
            a.kumpulkan(dunia, hasil)
        return hasil


def render_node(root, renderer, state, hasil=None):
    """Merender satu pohon scene graph dengan urutan z yang benar."""
    if hasil is None:
        hasil = []
    if isinstance(root, Node):
        hasil.extend(root.kumpulkan())
    else:
        hasil.extend(root)
    hasil.sort(key=lambda item: (item[0], item[1]))
    for _urutan, _z, fungsi, dunia, _simpul in hasil:
        fungsi(renderer, dunia, state)


class Scene:
    """Kumpulan objek scene dengan sistem layer dan z-order."""

    def __init__(self):
        self.objek = []

    def tambah(self, *objek):
        for o in objek:
            self.objek.append(o)
            # Objek scene graph (Node) didaftarkan anak-anaknya juga.
            if isinstance(o, Node):
                pass
        return self

    def render(self, renderer, state):
        """Merender semua objek diurutkan berdasarkan layer lalu z_index."""
        # Bangun daftar gambar dari objek biasa.
        daftar = []
        for o in self.objek:
            if isinstance(o, Node):
                daftar.extend(o.kumpulkan())
            elif hasattr(o, "draw"):
                layer = getattr(o, "layer", LAYER_MIDGROUND)
                z = getattr(o, "z", 0.0)
                daftar.append((URUTAN_LAYER.get(layer, 0), z, o.draw, None, o))
            elif isinstance(o, list):
                for sub in o:
                    daftar.extend(sub.kumpulkan() if isinstance(sub, Node) else [])

        daftar.sort(key=lambda item: (item[0], item[1]))
        for _urutan, _z, fungsi, dunia, objek in daftar:
            if dunia is None:
                fungsi(renderer, state)
            else:
                fungsi(renderer, dunia, state)


class LatarStatis:
    """Grup objek statis yang dirender sekali lalu di-cache sebagai layer.

    Objek seperti bukit, tanah, jalan, dan rumah tidak berubah setiap frame.
    Menggambarnya ulang dengan scanline fill setiap frame boros. Kelas ini
    merender mereka sekali ke framebuffer sementara dengan warna kunci
    (magenta), menyimpan mask area yang terisi, lalu setiap frame cukup
    menyalin piksel area tersebut ke framebuffer utama.

    Cache dibangun ulang otomatis bila algoritma garis (DDA/Bresenham) diganti
    agar hasil garis tepi tetap konsisten dengan pilihan pengguna.
    """

    def __init__(self, objek, layer=LAYER_MIDGROUND, z=50.0,
                 warna_kunci=(255, 0, 255)):
        self.objek = objek
        self.layer = layer
        self.z = z
        self.warna_kunci = warna_kunci
        self._rgb = None
        self._mask = None
        self._mode = None

    def _bangun(self, renderer, state):
        # Impor lokal untuk menghindari ketergantungan sirkular saat impor.
        from .framebuffer import Framebuffer
        from .renderer import Renderer

        fb = Framebuffer(renderer.fb.lebar, renderer.fb.tinggi)
        fb.isi(self.warna_kunci)
        renderer_cache = Renderer(fb, renderer.koordinat, renderer.mode_garis)

        for o in self.objek:
            o.draw(renderer_cache, state)

        self._rgb = fb.buffer.copy()
        kunci = np.array(self.warna_kunci, dtype=np.uint8)
        self._mask = np.any(self._rgb != kunci, axis=2)
        self._mode = renderer.mode_garis

        # Optimasi penyalinan: baris-baris bawah yang tertutup penuh oleh
        # objek (misalnya tanah/bukit) dapat disalin utuh tanpa mask.
        tinggi = self._mask.shape[1]
        penuh = self._mask.all(axis=0)
        mulai_penuh = tinggi
        y = tinggi - 1
        while y >= 0 and penuh[y]:
            mulai_penuh = y
            y -= 1
        self._mulai_penuh = mulai_penuh

        # Untuk baris di atas blok penuh, simpan rentang horizontal per baris.
        runs = []
        for y in range(mulai_penuh):
            baris = self._mask[:, y]
            if not baris.any():
                continue
            tepi = np.diff(np.concatenate(
                ([0], baris.astype(np.int8), [0])))
            awal = np.where(tepi == 1)[0]
            akhir = np.where(tepi == -1)[0]
            for a, b in zip(awal, akhir):
                runs.append((int(a), int(b), y))
        self._runs = runs

    def draw(self, renderer, state):
        if self._mask is None or self._mode != renderer.mode_garis:
            self._bangun(renderer, state)
        target = renderer.fb.buffer

        # Baris penuh: salin sekaligus (operasi blok besar dan cepat).
        mulai = self._mulai_penuh
        if mulai < target.shape[1]:
            target[:, mulai:] = self._rgb[:, mulai:]

        # Baris atas: salin potongan-potongan (run) yang terisi objek.
        for a, b, y in self._runs:
            target[a:b, y] = self._rgb[a:b, y]
