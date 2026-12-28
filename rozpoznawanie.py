"""Rozpoznawanie karty z narożnika (Mykhailo).

Narożnik jest porównywany z 10 wzorcami: 6 wartości i 4 kolory.
Wzorce tworzy notatniki/rozpoznawanie.ipynb ze zdjęć talii.
"""

from pathlib import Path

import cv2
import numpy as np

WARTOSCI = ["9", "10", "J", "Q", "K", "A"]
KOLORY = ["H", "D", "C", "S"]

# Część narożnika, z której powstaje wzorzec: wiersze, kolumny
# Kolumny kończą się na 42, bo dalej jest ramka figury albo znak ze środka karty
POLE_WARTOSCI = np.s_[12:68, 4:42]
POLE_KOLORU = np.s_[62:114, 4:42]

PLIK_WZORCOW = Path(__file__).parent / "modele" / "wzorce.npz"


def podobienstwa(naroznik, wzorce):
    """Narożnik i słownik wzorców -> słownik: znak i jego najlepsze dopasowanie (od -1 do 1)"""
    # Dopasowanie według poradnika OpenCV - "Template Matching":
    # https://docs.opencv.org/4.x/d4/dc6/tutorial_py_template_matching.html
    wyniki = {}
    for znak in WARTOSCI + KOLORY:
        # NORMED: wynik nie zależy od jasności zdjęcia
        mapa = cv2.matchTemplate(naroznik, wzorce[znak], cv2.TM_CCOEFF_NORMED)
        wyniki[znak] = mapa.max()  # znak bywa przesunięty o kilka pikseli
    return wyniki


def rozpoznaj(naroznik):
    """Narożnik (skala szarości, uint8) -> kod karty, np. "10H"."""
    wyniki = podobienstwa(naroznik, np.load(PLIK_WZORCOW))
    return max(WARTOSCI, key=wyniki.get) + max(KOLORY, key=wyniki.get)
