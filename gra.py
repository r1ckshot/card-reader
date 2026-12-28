"""Tysiąc dla trzech graczy. Wariant z docs/zasady_gry.md."""

import random
from numbers import Integral
from warnings import warn


_GRACZE = ("A", "B", "C")
_PUNKTY = {"9": 0, "J": 2, "Q": 3, "K": 4, "10": 10, "A": 11}
_PREMIA = {"H": 100, "D": 80, "C": 60, "S": 40}
_PARA = {"K": "Q", "Q": "K"}
_TALIA = tuple(w + k for k in _PREMIA for w in _PUNKTY)


def _sprawdz(lewy, rozgrywajacy, deklaracja):
    if rozgrywajacy not in _GRACZE:
        raise ValueError("Rozgrywającym musi być A, B lub C.")
    if deklaracja is not None and (
        not isinstance(deklaracja, Integral) or isinstance(deklaracja, bool) or deklaracja <= 0
    ):
        raise ValueError("Deklaracja musi być dodatnią liczbą całkowitą.")

    widziane = set()
    for i, lewa in enumerate(lewy, 1):
        if not isinstance(lewa, dict) or lewa.keys() != set(_GRACZE):
            raise ValueError(f"Lewa {i}: wymagane karty A, B i C.")
        for gracz, karta in lewa.items():
            if karta not in _TALIA:
                raise ValueError(f"Lewa {i}, gracz {gracz}: nieznana karta {karta!r}.")
            widziane.add(karta)
    return widziane


def _zwyciezca(lewa, wychodzacy, atut):
    kolor = lewa[wychodzacy][-1]

    def sila(gracz):
        karta = lewa[gracz]
        # Kolejność punktów pokrywa się ze starszeństwem kart.
        return karta[-1] == atut, karta[-1] == kolor, _PUNKTY[karta[:-1]]

    return max(_GRACZE, key=sila)


def _rozlicz(punkty, rozgrywajacy, deklaracja):
    if deklaracja is None:
        return punkty.copy()
    deklaracja = int(deklaracja)
    # Rozgrywającego rozliczamy z surowej sumy. U pozostałych piątka idzie w górę.
    wynik = {g: (p + 5) // 10 * 10 for g, p in punkty.items()}
    wynik[rozgrywajacy] = deklaracja if punkty[rozgrywajacy] >= deklaracja else -deklaracja
    return wynik


def _dozwolone(reka, kolor, atut):
    do_koloru = [k for k in reka if k[-1] == kolor]
    return do_koloru or [k for k in reka if k[-1] == atut] or reka


def _rozegraj(lewy, rozgrywajacy, deklaracja, meldunki=None, *, pozostale=None, wychodzacy=None):
    """Odtwórz zapisane lewy, w symulacji dograj resztę z wylosowanych rąk.

    Opcjonalna lista wychodzących służy wyłącznie do pomiaru kaskady błędów.
    """
    symulacja = pozostale is not None
    rece = {g: [lewa[g] for lewa in lewy] for g in _GRACZE}
    if symulacja:
        for i, g in enumerate(_GRACZE):
            rece[g].extend(pozostale[i::3])

    lider = rozgrywajacy
    atut = None
    zgloszone = []
    zwyciezcy = []
    punkty = dict.fromkeys(_GRACZE, 0)
    historia = []

    for i in range(8 if symulacja else len(lewy)):
        if wychodzacy is not None:
            lider = wychodzacy[i]
        znana = i < len(lewy)
        pierwsza = lewy[i][lider] if znana else random.choice(rece[lider])
        kolor = pierwsza[-1]
        figura = pierwsza[:-1]
        para = (lider, kolor)
        if figura in _PARA and para not in zgloszone:
            ma_pare = _PARA[figura] + kolor in rece[lider]
            zglasza = ma_pare if meldunki is None or not znana else para in meldunki
            if symulacja and zglasza and not ma_pare:
                # Zgłoszony meldunek znaczy, że druga karta pary jest w tej ręce.
                return None
            if zglasza:
                zgloszone.append(para)
                punkty[lider] += _PREMIA[kolor]
                atut = kolor

        lewa = lewy[i] if znana else {lider: pierwsza}
        if symulacja:
            for g in _GRACZE:
                if g == lider:
                    continue
                mozliwe = _dozwolone(rece[g], kolor, atut)
                if not znana:
                    lewa[g] = random.choice(mozliwe)
                elif lewa[g] not in mozliwe:
                    # Wylosowany przydział przeczy temu, co gracz już zagrał.
                    return None
        for g, karta in lewa.items():
            rece[g].remove(karta)

        lider = _zwyciezca(lewa, lider, atut)
        punkty[lider] += sum(_PUNKTY[k[:-1]] for k in lewa.values())
        zwyciezcy.append(lider)
        historia.append(punkty.copy())

    return {
        "zwyciezcy": zwyciezcy,
        "meldunki": zgloszone,
        "atut": atut,
        "punkty_po_lewach": historia,
        "punkty": _rozlicz(punkty, rozgrywajacy, deklaracja),
    }


def policz_rozdanie(lewy, rozgrywajacy="A", deklaracja=None, meldunki=None):
    """Policz od 1 do 8 lew w kolejności gry, np. [{"A": "AH", "B": "10H", "C": "9S"}, ...].

    None wykrywa meldunki z późniejszych kart lidera. Lista (także pusta)
    podaje je ręcznie przy pierwszym wyjściu królem lub damą danego koloru.
    Atut to kolor na końcu rozdania. Historia zawiera sumy przed rozliczeniem,
    a bez deklaracji lub przed ósmą lewą również „punkty” oznaczają te sumy.
    """
    if not 1 <= len(lewy) <= 8:
        raise ValueError("Rozdanie musi mieć od 1 do 8 lew.")
    if len(_sprawdz(lewy, rozgrywajacy, deklaracja)) != 3 * len(lewy):
        # Ocena rozpoznawania wymaga wyniku również po pomyłce klasyfikatora.
        warn("Powtórzona karta. Sprawdź odczyt przed uznaniem wyniku.", stacklevel=2)
    if meldunki is not None:
        if not isinstance(meldunki, (list, tuple)) or any(
            not isinstance(m, (tuple, list)) or len(m) != 2
            or m[0] not in _GRACZE or m[1] not in _PREMIA for m in meldunki
        ):
            raise ValueError("Meldunek musi zawierać gracza i kolor, np. ('A', 'H').")
        meldunki = [tuple(m) for m in meldunki]
    # Deklarację rozliczamy dopiero po ósmej lewie.
    wynik = _rozegraj(lewy, rozgrywajacy, deklaracja if len(lewy) == 8 else None, meldunki)
    if meldunki is not None and sorted(meldunki) != sorted(wynik["meldunki"]):
        raise ValueError("Podane meldunki nie pasują do wyjść królem lub damą.")
    return wynik


def prognoza(lewy_dotychczas, rozgrywajacy, deklaracja, n=1000, meldunki=None):
    """Średnie wyniki po rozliczeniu i częstość ugrania deklaracji w n symulacjach.

    Wejście to wyłącznie 0–8 już zagranych lew. Losujemy równe ręce bez
    zwracania. Wymagamy dokładania do koloru, potem atutu. Wśród możliwych
    kart losujemy jednostajnie. Dla powtarzalności ustaw random.seed przed
    wywołaniem. Po 8 lewach wynik jest dokładny i nie wymaga losowania.
    Meldunki to lista zgłoszonych w zagranych lewach, np. [("A", "H")], albo None.
    """
    if len(lewy_dotychczas) > 8 or deklaracja is None:
        raise ValueError("Podaj do 8 lew oraz deklarację.")
    if not isinstance(n, Integral) or isinstance(n, bool) or n < 1:
        raise ValueError("Liczba symulacji n musi być dodatnią liczbą całkowitą.")
    n = int(n)
    znane = _sprawdz(lewy_dotychczas, rozgrywajacy, deklaracja)
    if len(znane) != 3 * len(lewy_dotychczas):
        raise ValueError("Powtórzona karta. Popraw odczyt przed prognozą.")
    pula = [k for k in _TALIA if k not in znane]
    if not pula:
        wynik = _rozegraj(lewy_dotychczas, rozgrywajacy, deklaracja, meldunki)["punkty"]
        return {"srednie": wynik, "szansa": float(wynik[rozgrywajacy] > 0)}

    sumy = dict.fromkeys(_GRACZE, 0)
    udane = 0
    przyjete = 0
    # Ograniczenie chroni przed nieskończoną pętlą przy sprzecznym odczycie.
    for _ in range(max(2000, 200 * n)):
        random.shuffle(pula)
        wynik = _rozegraj(lewy_dotychczas, rozgrywajacy, deklaracja, meldunki, pozostale=pula)
        if wynik is None:
            continue
        for g, p in wynik["punkty"].items():
            sumy[g] += p
        udane += wynik["punkty"][rozgrywajacy] > 0
        przyjete += 1
        if przyjete == n:
            return {"srednie": {g: suma / n for g, suma in sumy.items()}, "szansa": udane / n}
    raise ValueError("Za mało zgodnych losowań. Sprawdź karty i kolejność lew.")
