"""Wykrywanie kart na zdjęciu lewy i wycięcie narożników (Hubert)."""

ROZMIAR_NAROZNIKA = (50, 120)  # szerokość, wysokość


def wytnij_narozniki(obraz):
    """Zdjęcie lewy (BGR) -> {"A": naroznik, "B": naroznik, "C": naroznik}."""
    raise NotImplementedError


def wytnij_narozniki_talii(obraz):
    """Zdjęcie rozłożonej talii (BGR) -> lista 24 narożników w kolejności rzędów talii."""
    raise NotImplementedError
