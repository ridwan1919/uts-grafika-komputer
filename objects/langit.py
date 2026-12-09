"""Objek langit: gradasi warna langit yang berubah mengikuti timeline hari."""

import math

from graphics.color import lerp_warna


class Langit:
    """Mengisi latar belakang dengan gradien vertikal.

    Warna berubah dari nuansa pagi/senja yang hangat ke siang yang biru
    berdasarkan progress timeline.
    """

    layer = "background"
    z = 0

    WARNA_ATAS_PAGI = (55, 72, 140)
    WARNA_ATAS_SIANG = (82, 152, 235)
    WARNA_BAWAH_PAGI = (250, 176, 132)
    WARNA_BAWAH_SIANG = (191, 224, 248)

    def draw(self, renderer, state):
        # daylight = 0 di ujung siklus (pagi/senja), 1 di tengah (siang).
        daylight = math.sin(math.pi * state.progress)
        atas = lerp_warna(self.WARNA_ATAS_PAGI, self.WARNA_ATAS_SIANG, daylight)
        bawah = lerp_warna(self.WARNA_BAWAH_PAGI, self.WARNA_BAWAH_SIANG, daylight)
        renderer.fb.gradien_vertikal(atas, bawah)
