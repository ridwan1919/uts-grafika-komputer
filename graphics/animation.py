"""Animasi 2D: game clock, pengukur FPS, timeline hari, dan status dunia.

Animasi dibuat FPS-independent: posisi objek dihitung dari akumulasi waktu
(delta time), bukan dari jumlah frame. Dengan begitu animasi tetap stabil
meskipun target FPS diubah dengan tombol +/-.
"""

import pygame


class GameClock:
    """Mengatur target FPS dan menghitung delta time tiap frame."""

    FPS_MIN = 15
    FPS_MAKS = 240

    def __init__(self, fps=60):
        self.target_fps = fps
        self.clock = pygame.time.Clock()
        self.delta_time = 0.0

    def tick(self):
        """Menunggu hingga frame berikutnya dan mengembalikan delta time (detik)."""
        # tick() membatasi laju frame sesuai target_fps.
        self.delta_time = self.clock.tick(self.target_fps) / 1000.0
        # Batasi delta time agar animasi tidak melompat saat frame lambat.
        if self.delta_time > 0.1:
            self.delta_time = 0.1
        return self.delta_time

    def ubah_fps(self, selisih):
        """Menaikkan/menurunkan target FPS dalam batas aman."""
        self.target_fps = int(max(self.FPS_MIN,
                                  min(self.FPS_MAKS, self.target_fps + selisih)))
        return self.target_fps

    def reset_fps(self, fps=60):
        self.target_fps = fps


class FPSCounter:
    """Menghitung FPS aktual dengan rata-rata bergerak (smoothing)."""

    def __init__(self):
        self.fps_halus = 60.0

    def perbarui(self, dt):
        if dt > 0:
            fps_sesaat = 1.0 / dt
            # Rata-rata eksponensial sederhana.
            self.fps_halus = self.fps_halus * 0.9 + fps_sesaat * 0.1
        return self.fps_halus


class Timeline:
    """Timeline sederhana untuk siklus pagi -> siang -> sore.

    Satu siklus penuh berdurasi `durasi_siklus` detik. Nilai `progress`
    (0..1) dipetakan ke jam 06:00 - 18:00 serta dipakai untuk posisi matahari
    dan warna langit.
    """

    def __init__(self, durasi_siklus=60.0):
        self.durasi_siklus = durasi_siklus
        self.waktu = 0.0

    def perbarui(self, dt):
        self.waktu += dt

    def reset(self):
        self.waktu = 0.0

    @property
    def progress(self):
        return (self.waktu % self.durasi_siklus) / self.durasi_siklus

    def jam_str(self):
        """Mengubah progress menjadi label jam HH:MM (06:00 - 18:00)."""
        menit_total = 6 * 60 + self.progress * 12 * 60
        jam = int(menit_total // 60)
        menit = int(menit_total % 60)
        return f"{jam:02d}:{menit:02d}"

    def fase(self):
        """Nama fase hari berdasarkan progress."""
        p = self.progress
        if p < 0.2:
            return "Pagi"
        if p < 0.45:
            return "Menjelang Siang"
        if p < 0.65:
            return "Siang"
        if p < 0.9:
            return "Sore"
        return "Senja"


class WorldState:
    """Status global yang dibagikan ke seluruh objek saat menggambar."""

    def __init__(self):
        self.t = 0.0          # waktu animasi (detik), dipakai gerak sinusoidal
        self.progress = 0.0   # progress timeline (0..1)

    def perbarui(self, dt, timeline):
        self.t += dt
        self.progress = timeline.progress

    def reset(self):
        self.t = 0.0
        self.progress = 0.0
