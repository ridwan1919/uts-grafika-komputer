# UTS Grafika Komputer - Pemandangan Desa Pagi Hari

Animasi 2D interaktif berbasis **Python + pygame** yang menampilkan pemandangan
desa pada pagi hingga sore hari. Seluruh objek digambar dengan **algoritma
grafika manual** (tanpa `pygame.draw`) ke sebuah framebuffer NumPy, lalu
framebuffer tersebut ditampilkan ke layar.

Proyek ini dibuat untuk memenuhi tugas UTS Grafika Komputer dan mencakup materi
pembentukan garis, lingkaran, poligon, kurva, transformasi geometri, sistem
koordinat, serta animasi.

> Nama / NIM: _(isi sesuai data mahasiswa)_

---

## Fitur

- Pemandangan desa: langit bergradasi, matahari terbit/terbenam, awan bergerak,
  gunung bersalju, perbukitan, tanah, jalan, rumah, pohon, kincir angin, mobil,
  dan burung.
- Animasi berbasis **delta time** (kecepatan tidak bergantung FPS).
- Siklus waktu pagi -> siang -> sore (60 detik) yang memengaruhi posisi
  matahari, warna langit, dan pencahayaan objek.
- Kincir angin berputar, roda mobil berputar, tajuk pohon bergoyang, awan dan
  burung bergerak melintasi layar.
- Dua algoritma pembentukan garis dapat dipilih saat program berjalan:
  **DDA** dan **Bresenham**.
- Overlay grid dan sumbu koordinat (toggle).
- HUD berisi FPS, mode garis, jam, fase hari, progress timeline, dan status.
- Mengimpor aset bitmap (`assets/burung.png`) yang ditempel dengan alpha
  blending ke framebuffer.
- Target 60 FPS dengan optimasi batching NumPy, cache objek statis, dan cache
  bentuk awan.

---

## Kebutuhan

- Python 3.10 atau lebih baru
- `pygame >= 2.5`
- `numpy >= 1.24`

Instalasi dependensi:

```bash
python -m pip install -r requirements.txt
```

---

## Cara Menjalankan

```bash
python main.py
```

Aset burung (`assets/burung.png`) akan dibuat otomatis jika belum ada. Untuk
membuat ulang aset secara manual:

```bash
python generate_assets.py
```

Untuk pengujian singkat tanpa membuka jendela (headless):

```bash
# Linux/macOS
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python main.py --frames 5

# Windows PowerShell
$env:SDL_VIDEODRIVER="dummy"; $env:SDL_AUDIODRIVER="dummy"; python main.py --frames 5
```

---

## Kontrol

| Tombol | Fungsi |
| --- | --- |
| `SPACE` | Pause / resume animasi |
| `1` | Gunakan algoritma garis DDA |
| `2` | Gunakan algoritma garis Bresenham |
| `G` | Tampilkan / sembunyikan grid dan sumbu koordinat |
| `+` / `-` | Naikkan / turunkan target FPS (kelipatan 5) |
| `R` | Reset animasi dan timeline |
| `ESC` | Keluar dari program |

---

## Struktur Folder

```
uts-grafika-komputer/
├── main.py                 # game loop, event, scene, HUD
├── generate_assets.py      # pembuat aset bitmap burung.png (manual set_at)
├── requirements.txt
├── README.md
├── assets/
│   └── burung.png          # aset bitmap yang diimpor
├── graphics/
│   ├── color.py            # utilitas warna (clamp, lerp, gelapkan)
│   ├── framebuffer.py      # framebuffer NumPy, hline/vline, blit, alpha blend
│   ├── line.py             # algoritma garis DDA & Bresenham
│   ├── circle.py           # algoritma lingkaran midpoint (outline & terisi)
│   ├── polygon.py          # scanline fill, outline poligon, titik elips
│   ├── curve.py            # kurva Bezier kuadratik & kubik
│   ├── transform.py        # matriks transformasi homogen 3x3
│   ├── coordinate.py       # konversi koordinat dunia -> layar, grid/sumbu
│   ├── renderer.py         # API gambar world + batching piksel
│   ├── layer.py            # layer, z-order, scene graph, cache latar statis
│   └── animation.py        # GameClock, FPSCounter, Timeline, WorldState
└── objects/
    ├── langit.py           # gradien langit
    ├── matahari.py         # matahari + glow + sinar
    ├── awan.py             # awan dari kurva Bezier + cache template
    ├── bukit.py            # Bukit dan Gunung (salju)
    ├── tanah.py            # Tanah dan Jalan
    ├── rumah.py            # rumah (poligon)
    ├── pohon.py            # pohon (batang statis + tajuk bergoyang)
    ├── kincir.py           # kincir angin (scene graph + baling berputar)
    ├── mobil.py            # mobil (scene graph + roda berputar)
    └── burung.py           # burung prosedural + burung dari aset PNG
```

---

## Pemetaan Materi Grafika (a-g)

| Materi | Implementasi | Dipakai pada |
| --- | --- | --- |
| **a. Pembentukan garis** | `graphics/line.py`: `titik_dda`, `titik_bresenham`, `garis_dda`, `garis_bresenham` | Semua outline objek, jari-jari roda, sinar matahari, grid |
| **b. Pembentukan lingkaran** | `graphics/circle.py`: `lingkaran_midpoint`, `lingkaran_terisi` (simetri 8 arah) | Matahari, roda mobil, tajuk pohon, hub kincir |
| **c. Pembentukan poligon** | `graphics/polygon.py`: `isi_scanline`, `garis_tepi_poligon`, `titik_elips` | Rumah, bukit, gunung, badan mobil, menara/bilah kincir |
| **d. Pembentukan kurva** | `graphics/curve.py`: `bezier_kuadratik`, `bezier_kubik`, `gabung_segmen` | Bentuk awan dan sayap burung |
| **e. Transformasi geometri 2D** | `graphics/transform.py`: matriks homogen 3x3, translasi, rotasi, scaling, refleksi, komposisi | Kincir berputar, roda mobil, tajuk pohon bergoyang, pantulan sayap burung, pergerakan objek |
| **f. Sistem koordinat** | `graphics/coordinate.py`: `ke_layar`, `ke_dunia`, `gambar_grid`, `gambar_sumbu` | Konversi dunia (origin kiri-bawah, Y ke atas) ke layar, toggle grid |
| **g. Animasi & pengelolaan frame** | `graphics/animation.py` (`GameClock`, `FPSCounter`, `Timeline`, `WorldState`), `graphics/layer.py` (layer, z-order, scene graph, cache) | Game loop berbasis delta time, siklus pagi-sore, kedalaman objek, double buffering framebuffer |

---

## Penjelasan Singkat Implementasi

### 1. Framebuffer dan double buffering
Semua algoritma menggambar ke `Framebuffer` berupa array NumPy berukuran
`(800, 600, 3)`. Setelah scene selesai dirender, isi framebuffer disalin ke
`pygame.Surface` dengan `pygame.surfarray.blit_array`, lalu `pygame.display.flip`
menampilkannya. pygame hanya dipakai untuk membuat jendela, membaca event,
mengimpor aset PNG, dan menampilkan hasil akhir.

### 2. Garis DDA dan Bresenham
`titik_dda` menggunakan interpolasi floating point, sedangkan
`titik_bresenham` menggunakan aritmetika bilangan bulat dengan variabel
keputusan. Keduanya mengembalikan daftar piksel yang kemudian ditulis sekaligus
secara batch ke framebuffer agar cepat.

### 3. Lingkaran midpoint
Lingkaran digambar dengan algoritma midpoint dan simetri delapan arah. Versi
terisi memakai `hline` per baris agar pengisian cepat.

### 4. Poligon dan scanline fill
`isi_scanline` menghitung titik potong tepi poligon untuk setiap baris pindai,
mengurutkannya, lalu mengisi pasangan span secara vektor dengan NumPy. Outline
poligon digambar dengan algoritma garis yang sedang aktif (DDA/Bresenham).

### 5. Kurva Bezier
Awan dan sayap burung memakai kurva Bezier kuadratik. Sayap kanan burung
diperoleh dari **refleksi terhadap sumbu Y** agar simetris, kemudian seluruh
sayap ditranslasi dan digambar sebagai polyline batch.

### 6. Transformasi matriks homogen
Transformasi memakai matriks 3x3 sehingga translasi, rotasi, scaling, dan
refleksi dapat dikomposisikan. Contohnya baling-baling kincir memakai
`translasi(poros) * rotasi(sudut)`, roda mobil memakai translasi relatif +
rotasi, dan tajuk pohon memakai rotasi + scaling kecil di sekitar titik pusat
tajuk.

### 7. Z-order dan scene graph
Setiap objek memiliki `layer` dan `z`. Scene mengurutkan objek berdasarkan
layer lalu `z`, sehingga gunung berada di belakang bukit, kincir di belakang
mobil, dan burung di depan. Kincir dan mobil memakai `Node` scene graph agar
transformasi induk (mis. posisi mobil) otomatis diwarisi oleh anak (roda).

### 8. Siklus waktu dan animasi
`Timeline` memetakan progress 0..1 ke jam 06:00-18:00. Nilai ini dipakai untuk
warna langit, posisi matahari, dan pencahayaan. Semua gerakan memakai
`clock.delta_time` sehingga kecepatan animasi tetap konsisten pada FPS berbeda.

---

## Optimasi Performa

- Penulisan piksel dilakukan secara batch memakai fancy indexing NumPy.
- Pengisian baris memakai slicing (`hline`/`vline`), bukan loop per piksel.
- Objek statis besar (gunung, bukit, tanah, jalan, rumah, batang pohon, menara
  kincir) dirender sekali lalu di-cache oleh `LatarStatis`.
- Bentuk awan dirender sekali menjadi template piksel dan tiap frame hanya
  digeser (translasi), sehingga kurva Bezier dan scanline tidak diulang.
- Outline beberapa segmen (mis. sayap burung dan jari-jari roda) digabung dalam
  satu operasi batch.
- Teks HUD dinamis diperbarui sekitar 6 kali per detik dan di-cache di antara
  pembaruan.
- Hasil pengujian: sekitar **60 FPS** pada resolusi 800x600 (mode Bresenham).

---

## Catatan

- `pygame.draw` tidak digunakan untuk membentuk objek. Pencarian cepat:
  `grep -rn "pygame.draw" --include=*.py .` hanya akan menemukan komentar.
- Koordinat dunia memakai titik asal di kiri bawah dengan sumbu Y ke atas,
  sedangkan layar pygame memiliki titik asal di kiri atas; konversi dilakukan
  oleh `SistemKoordinat.ke_layar`.
- Aset `assets/burung.png` dibuat oleh `generate_assets.py` menggunakan
  `Surface.set_at` (tetap tanpa `pygame.draw`) dan ditempel ke framebuffer
  dengan alpha blending manual.
