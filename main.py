"""UTS Grafika Komputer - Animasi 2D "Pemandangan Desa Pagi Hari".

Program utama berisi game loop, penanganan event keyboard, penyusunan scene,
dan HUD. Semua penggambaran objek memakai algoritma manual di paket `graphics`
(DDA/Bresenham, Midpoint Circle, scanline fill, Bezier, transformasi matriks).

Jalankan:  python main.py
"""

import os
import sys

import pygame

from graphics.animation import GameClock, FPSCounter, Timeline, WorldState
from graphics.coordinate import SistemKoordinat
from graphics.framebuffer import Framebuffer
from graphics.layer import Scene, LatarStatis
from graphics.renderer import Renderer, MODE_DDA, MODE_BRESENHAM
from objects import (
    Awan, Bukit, Burung, BurungAset, Gunung, Jalan, Kincir, Langit,
    Matahari, Mobil, Pohon, Rumah, Tanah,
)

RESOLUSI = (800, 600)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PATH_ASET_BURUNG = os.path.join(BASE_DIR, "assets", "burung.png")


# ----------------------------------------------------------------------
# Asset
# ----------------------------------------------------------------------
def muat_asset_burung():
    """Memuat asset PNG; membuat otomatis bila belum ada."""
    if not os.path.exists(PATH_ASET_BURUNG):
        import generate_assets
        generate_assets.buat_aset(PATH_ASET_BURUNG)
    return pygame.image.load(PATH_ASET_BURUNG).convert_alpha()


# ----------------------------------------------------------------------
# Scene
# ----------------------------------------------------------------------
def buat_scene(asset_burung):
    """Menyusun seluruh objek scene beserta layer dan z-index-nya.

    Objek besar yang tidak bergerak (gunung, bukit, tanah, jalan, rumah, dan
    batang pohon) dikelompokkan ke `LatarStatis` agar hanya dirender sekali
    (di-cache). Tajuk pohon tetap dinamis agar bisa bergoyang.
    """
    scene = Scene()

    definisi_pohon = [
        (310, 1.0, 66, 0.0),
        (452, 0.88, 63, 2.2),
    ]

    # Objek statis -> di-cache sebagai satu layer.
    objek_statis = [
        Gunung(560, basis_y=150, tinggi=150, lebar=250, z=24),
        Bukit(basis_y=150, amplitudo=64, warna=(98, 158, 114), z=30, fase=0.0),
        Bukit(basis_y=150, amplitudo=46, warna=(74, 138, 92), z=35, fase=2.3),
        Tanah(),
        Jalan(),
        Rumah(148, z=60),
    ]
    for x, s, z, fase in definisi_pohon:
        objek_statis.append(Pohon(x, skala=s, z=z, fase=fase, bagian="batang"))
    latar = LatarStatis(objek_statis, layer="midground", z=50)

    scene.tambah(
        # Lapisan background (dinamis)
        Langit(),                                   # z=0
        Matahari(),                                 # z=10
        Awan(120, 500, skala=1.0, kecepatan=16, z=18),
        Awan(520, 458, skala=0.8, kecepatan=22, z=19, fase=300),

        # Lapisan midground: cache statis + objek yang bergerak
        latar,                                      # z=50 (gabungan statis)
        *[Pohon(x, skala=s, z=z, fase=fase, bagian="tajuk")
          for x, s, z, fase in definisi_pohon],
        Kincir(700, z=70),

        # Lapisan foreground
        Mobil(jalur_y=52, kecepatan=95, offset=250, z=80),
        Burung(y=440, kecepatan=60, amplitudo=20, fase=0.0, offset=60, z=88),
        Burung(y=485, kecepatan=48, amplitudo=26, fase=1.7, offset=380,
               ukuran=9, z=89),
        BurungAset(asset_burung, y=520, kecepatan=34, amplitudo=14,
                   fase=0.6, offset=150, z=95),
    )
    return scene


# ----------------------------------------------------------------------
# HUD
# ----------------------------------------------------------------------
_CACHE_HUD = {}


def _cache_hud(layar):
    """Membuat (sekali saja) panel dan teks statis HUD untuk sebuah layar."""
    panel = pygame.Surface((360, 128), pygame.SRCALPHA)
    panel.fill((10, 16, 28, 150))

    hint = ("SPACE pause/resume  |  1 DDA  |  2 Bresenham  |  G grid  |  "
            "+/- FPS  |  R reset  |  ESC keluar")
    font_hint = pygame.font.SysFont("consolas", 15, bold=True)
    teks_hint = font_hint.render(hint, True, (240, 244, 250))
    panel_hint = pygame.Surface((teks_hint.get_width() + 18,
                                 teks_hint.get_height() + 10),
                                pygame.SRCALPHA)
    panel_hint.fill((10, 16, 28, 150))

    data = {
        "panel": panel,
        "panel_hint": panel_hint,
        "teks_hint": teks_hint,
        "lines": None,
        "last": 0,
    }
    _CACHE_HUD[id(layar)] = data
    return data


def gambar_hud(layar, font, info):
    """Menampilkan FPS, algoritma garis, timeline, dan kontrol di layar.

    Teks dinamis hanya dirender ulang ~6 kali per detik agar hemat; di antara
    itu surface teks hasil render sebelumnya dipakai kembali.
    """
    data = _CACHE_HUD.get(id(layar))
    if data is None:
        data = _cache_hud(layar)

    layar.blit(data["panel"], (8, 8))

    sekarang = pygame.time.get_ticks()
    if data["lines"] is None or sekarang - data["last"] > 150:
        baris = [
            f"FPS: {info['fps_aktual']:.1f}  (target {info['fps_target']})",
            f"Garis: {info['mode'].upper()}   Grid: {'ON' if info['grid'] else 'OFF'}",
            f"Waktu: {info['jam']}  fase: {info['fase']}",
            f"Timeline: {info['progress'] * 100:5.1f}%   "
            f"{'PAUSE' if info['paused'] else 'BERJALAN'}",
            f"Jumlah objek visual: {info['jumlah_objek']}",
        ]
        data["lines"] = [font.render(t, True, (235, 242, 250)) for t in baris]
        data["last"] = sekarang

    for i, surface_teks in enumerate(data["lines"]):
        layar.blit(surface_teks, (14, 12 + i * 23))

    panel_hint = data["panel_hint"]
    layar.blit(panel_hint, (8, layar.get_height() - panel_hint.get_height() - 8))
    layar.blit(data["teks_hint"],
               (17, layar.get_height() - panel_hint.get_height() - 3))


# ----------------------------------------------------------------------
# Inisialisasi
# ----------------------------------------------------------------------
def buat_font():
    for nama in ("consolas", "dejavusansmono", "couriernew"):
        try:
            return pygame.font.SysFont(nama, 18, bold=True)
        except Exception:
            continue
    return pygame.font.Font(None, 20)


# ----------------------------------------------------------------------
# Game loop
# ----------------------------------------------------------------------
def main(batas_frame=None):
    pygame.init()
    pygame.display.set_caption("UTS Grafika Komputer - Desa Pagi Hari")
    layar = pygame.display.set_mode(RESOLUSI)

    framebuffer = Framebuffer(RESOLUSI[0], RESOLUSI[1])
    koordinat = SistemKoordinat(RESOLUSI[0], RESOLUSI[1],
                                RESOLUSI[0], RESOLUSI[1])
    renderer = Renderer(framebuffer, koordinat, MODE_BRESENHAM)

    clock = GameClock(60)
    fps_counter = FPSCounter()
    timeline = Timeline(durasi_siklus=60.0)
    state = WorldState()

    asset_burung = muat_asset_burung()
    scene = buat_scene(asset_burung)
    font = buat_font()

    grid_aktif = False
    paused = False
    berjalan = True
    jumlah_frame = 0

    while berjalan:
        clock.tick()

        # ----------------------------------------------------------
        # Event
        # ----------------------------------------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                berjalan = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    berjalan = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_1:
                    renderer.ganti_mode_garis(MODE_DDA)
                elif event.key == pygame.K_2:
                    renderer.ganti_mode_garis(MODE_BRESENHAM)
                elif event.key == pygame.K_g:
                    grid_aktif = not grid_aktif
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS,
                                   pygame.K_KP_PLUS):
                    clock.ubah_fps(5)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    clock.ubah_fps(-5)
                elif event.key == pygame.K_r:
                    timeline.reset()
                    state.reset()
                    paused = False

        # ----------------------------------------------------------
        # Update animasi (FPS-independent memakai delta time)
        # ----------------------------------------------------------
        if not paused:
            timeline.perbarui(clock.delta_time)
            state.perbarui(clock.delta_time, timeline)

        fps_aktual = fps_counter.perbarui(clock.delta_time)

        # ----------------------------------------------------------
        # Render scene ke framebuffer
        # ----------------------------------------------------------
        scene.render(renderer, state)
        if grid_aktif:
            koordinat.gambar_grid(renderer)
        framebuffer.tampilkan(layar)

        # ----------------------------------------------------------
        # HUD
        # ----------------------------------------------------------
        gambar_hud(layar, font, {
            "fps_aktual": fps_aktual,
            "fps_target": clock.target_fps,
            "mode": renderer.mode_garis,
            "grid": grid_aktif,
            "jam": timeline.jam_str(),
            "fase": timeline.fase(),
            "progress": timeline.progress,
            "paused": paused,
            "jumlah_objek": len(scene.objek),
        })

        pygame.display.flip()

        jumlah_frame += 1
        if batas_frame is not None and jumlah_frame >= batas_frame:
            berjalan = False

    pygame.quit()


if __name__ == "__main__":
    batas = None
    if "--frames" in sys.argv:
        indeks = sys.argv.index("--frames")
        if indeks + 1 < len(sys.argv):
            batas = int(sys.argv[indeks + 1])
    main(batas)
