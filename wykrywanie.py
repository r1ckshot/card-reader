"""Wykrywanie kart na zdjęciu lewy i wycięcie narożników

Kolejne kroki: skala szarości i rozmycie, progowanie Otsu, kontury i approxPolyDP,
prostowanie karty warpPerspective i wycięcie narożnika.
"""

import cv2
import numpy as np

ROZMIAR_NAROZNIKA = (50, 120)  # szerokość, wysokość

# Wartości dobrane na dane/strojenie/
ROZMIAR_KARTY = (500, 700)  # karta po wyprostowaniu
WYCINEK = (80, 192)         # część wyprostowanej karty z wartością i kolorem
KROK_PROGU = 10             # o ile podnosimy próg w kolejnej próbie
MIN_POLE = 0.01             # najmniejsza karta jako część pola zdjęcia
MAX_POLE = 0.2              # największa
MIN_WYPELNIENIE = 0.85      # pole konturu / pole najmniejszego prostokąta wokół niego
EPSILON = 0.02              # dokładność approxPolyDP jako część obwodu
EPSILON_LUZNY = 0.04        # druga próba, np. dla karty z rogiem uciętym przez kadr


def znajdz_karty(szary, ile):
    """Zdjęcie w skali szarości -> lista czworokątów (4 wierzchołki każdej znalezionej karty)"""
    rozmyty = cv2.GaussianBlur(szary, (5, 5), 0)
    prog_otsu, _ = cv2.threshold(rozmyty, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    karty = []
    for epsilon in (EPSILON, EPSILON_LUZNY):
        # odblask na stole albo sąsiednia karta potrafi się skleić z kartą
        # wyższy próg je rozdziela, więc podnosimy go, aż znajdziemy wszystkie karty.
        for prog in range(int(prog_otsu), 250, KROK_PROGU):
            _, binarny = cv2.threshold(rozmyty, prog, 255, cv2.THRESH_BINARY)
            # CHAIN_APPROX_NONE: wszystkie punkty boków są potrzebne do dopasowania prostych
            kontury, _ = cv2.findContours(binarny, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            for kontur in kontury:
                if not czy_karta(kontur, szary.size, epsilon):
                    continue
                czworokat = cv2.approxPolyDP(kontur, epsilon * cv2.arcLength(kontur, True), True)
                # drugi raz nie dodajemy już znalezionej karty
                if any(cv2.pointPolygonTest(k, srodek(czworokat), False) >= 0 for k in karty):
                    continue
                karty.append(popraw_rogi(kontur, czworokat))
            if len(karty) >= ile:
                return karty
    return karty


def popraw_rogi(kontur, czworokat):
    """Rogi karty jako przecięcia prostych dopasowanych do środków boków

    Róg karty jest zaokrąglony, a linia na stole potrafi się do niego przykleić,
    więc sam approxPolyDP bywa przesunięty i narożnik jest źle wycięty.
    """
    punkty = kontur.reshape(-1, 2).astype(np.float32)
    rogi = czworokat.reshape(4, 2).astype(np.float32)
    proste = []
    for i in range(4):
        poczatek = rogi[i]
        bok = rogi[(i + 1) % 4] - poczatek
        dlugosc = np.linalg.norm(bok)
        wzdluz = (punkty - poczatek) @ bok / dlugosc ** 2  # 0 to początek boku, 1 to koniec
        obok = np.abs((punkty - poczatek) @ np.array([-bok[1], bok[0]])) / dlugosc
        srodkowe = punkty[(wzdluz > 0.15) & (wzdluz < 0.85) & (obok < 0.06 * dlugosc)]
        if len(srodkowe) < 10:
            return czworokat
        # DIST_HUBER: pojedyncze odstające punkty słabo wpływają na prostą
        proste.append(cv2.fitLine(srodkowe, cv2.DIST_HUBER, 0, 0.01, 0.01).ravel())

    nowe = []
    for i in range(4):
        kier1, punkt1 = proste[i - 1][:2], proste[i - 1][2:]
        kier2, punkt2 = proste[i][:2], proste[i][2:]
        uklad = np.array([kier1, -kier2]).T
        if abs(np.linalg.det(uklad)) < 0.3:  # sąsiednie boki prawie równoległe, czyli złe dopasowanie
            return czworokat
        nowe.append(punkt1 + np.linalg.solve(uklad, punkt2 - punkt1)[0] * kier1)
    return np.round(nowe).astype(np.int32).reshape(4, 1, 2)


def czy_karta(kontur, pole_zdjecia, epsilon=EPSILON):
    """Karta to duży czworokąt, który prawie w całości wypełnia swój prostokąt"""
    pole = cv2.contourArea(kontur)
    if not MIN_POLE * pole_zdjecia < pole < MAX_POLE * pole_zdjecia:
        return False
    if len(cv2.approxPolyDP(kontur, epsilon * cv2.arcLength(kontur, True), True)) != 4:
        return False
    _, (szer, wys), _ = cv2.minAreaRect(kontur)
    return pole / (szer * wys) > MIN_WYPELNIENIE


def srodek(czworokat):
    """Średnia z 4 wierzchołków jako (x, y)"""
    x, y = czworokat.reshape(4, 2).mean(axis=0)
    return float(x), float(y)


def uporzadkuj_wierzcholki(czworokat, ksztalt):
    """Wierzchołki zgodnie z ruchem wskazówek zegara, krótszy bok u góry"""
    w = czworokat.reshape(4, 2).astype(np.float32)
    x, y = srodek(czworokat)
    w = w[np.argsort(np.arctan2(w[:, 1] - y, w[:, 0] - x))]
    if np.linalg.norm(w[0] - w[1]) > np.linalg.norm(w[1] - w[2]):
        w = np.roll(w, -1, axis=0)
    # Ten sam znak jest w dwóch przeciwległych rogach -> róg bliższy środka zdjęcia,
    # bo drugi bywa ucięty przez kadr
    srodek_zdjecia = np.array([ksztalt[1] / 2, ksztalt[0] / 2])
    if np.linalg.norm(w[2] - srodek_zdjecia) < np.linalg.norm(w[0] - srodek_zdjecia):
        w = np.roll(w, -2, axis=0)
    return w


def wytnij_naroznik(szary, czworokat):
    """Prostuje kartę i zwraca jej lewy górny róg w rozmiarze ROZMIAR_NAROZNIKA"""
    # Prostowanie według poradnika OpenCV - "Perspective Transformation":
    # https://docs.opencv.org/4.x/da/d6e/tutorial_py_geometric_transformations.html
    szer, wys = ROZMIAR_KARTY
    cel = np.float32([[0, 0], [szer, 0], [szer, wys], [0, wys]])
    macierz = cv2.getPerspectiveTransform(uporzadkuj_wierzcholki(czworokat, szary.shape), cel)
    karta = cv2.warpPerspective(szary, macierz, ROZMIAR_KARTY)
    wycinek = karta[:WYCINEK[1], :WYCINEK[0]]
    return cv2.resize(wycinek, ROZMIAR_NAROZNIKA, interpolation=cv2.INTER_AREA)


def przypisz_graczy(karty):
    """3 czworokąty według położenia w kadrze"""
    # A leży najniżej, B jest po lewej, C po prawej
    b, c, a = sorted(karty, key=lambda k: srodek(k)[1])
    b, c = sorted([b, c], key=lambda k: srodek(k)[0])
    return {"A": a, "B": b, "C": c}


def uloz_talie(karty):
    """24 czworokąty -> rzędy od góry, w rzędzie od lewej"""
    od_gory = sorted(karty, key=lambda k: srodek(k)[1])
    ulozone = []
    for i in range(0, 24, 6):
        ulozone += sorted(od_gory[i:i + 6], key=lambda k: srodek(k)[0])
    return ulozone


def karty_albo_blad(szary, ile):
    """Jak znajdz_karty, ale zgłasza ValueError, gdy liczba kart się nie zgadza"""
    karty = znajdz_karty(szary, ile)
    if len(karty) != ile:
        raise ValueError(f"Znaleziono {len(karty)} z {ile} kart; popraw ułożenie lub światło.")
    return karty


def wytnij_narozniki(obraz):
    """Zdjęcie lewy (BGR) -> {"A": naroznik, "B": naroznik, "C": naroznik}"""
    szary = cv2.cvtColor(obraz, cv2.COLOR_BGR2GRAY)
    gracze = przypisz_graczy(karty_albo_blad(szary, 3))
    return {gracz: wytnij_naroznik(szary, karta) for gracz, karta in gracze.items()}


def wytnij_narozniki_talii(obraz):
    """Zdjęcie rozłożonej talii (BGR) -> lista 24 narożników w kolejności rzędów talii"""
    szary = cv2.cvtColor(obraz, cv2.COLOR_BGR2GRAY)
    return [wytnij_naroznik(szary, karta) for karta in uloz_talie(karty_albo_blad(szary, 24))]
