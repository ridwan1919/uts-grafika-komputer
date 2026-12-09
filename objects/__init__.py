"""Paket objek scene: langit, matahari, awan, bukit, tanah, rumah, pohon,
kincir, mobil, dan burung.
"""

from .langit import Langit
from .matahari import Matahari
from .awan import Awan
from .bukit import Bukit, Gunung
from .tanah import Tanah, Jalan
from .rumah import Rumah
from .pohon import Pohon
from .kincir import Kincir
from .mobil import Mobil
from .burung import Burung, BurungAset

__all__ = [
    "Langit", "Matahari", "Awan", "Bukit", "Gunung", "Tanah", "Jalan",
    "Rumah", "Pohon", "Kincir", "Mobil", "Burung", "BurungAset",
]
