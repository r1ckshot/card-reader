"""Zasady tysiąca, punktacja i prognoza (Nazar)."""


def policz_rozdanie(lewy, rozgrywajacy="A", deklaracja=None, meldunki=None):
    """8 lew [{"A": "AH", "B": "10H", "C": "9S"}, ...] -> słownik z wynikami rozdania."""
    raise NotImplementedError


def prognoza(lewy_dotychczas, rozgrywajacy, deklaracja, n=1000):
    """Lewy zagrane do tej pory -> {"srednie": {"A": ..., "B": ..., "C": ...}, "szansa": ...}."""
    raise NotImplementedError
