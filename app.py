"""Tablica wyników do gry w tysiąca (Mykhailo).

Uruchomienie: python -m streamlit run app.py
Komputer pokazuje tablicę, telefon (adres z kodu QR) robi zdjęcia i zatwierdza lewy.
Każda gra ma własny kod w adresie, więc kilka stołów może grać jednocześnie.
Obie strony łączy folder dane/gra/<kod>/: telefon zapisuje, komputer odczytuje co 2 sekundy.
"""

import base64
import io
import json
import random
import re
import secrets
import socket
from datetime import datetime
from html import escape
from itertools import permutations
from pathlib import Path
from urllib.parse import urlsplit

import cv2
import matplotlib
import numpy as np
import streamlit as st
from matplotlib.figure import Figure
from PIL import Image, ImageDraw, ImageFont

from gra import _PREMIA, policz_rozdanie, prognoza
from rozpoznawanie import KOLORY, WARTOSCI, rozpoznaj
from wykrywanie import przypisz_graczy, srodek, wytnij_naroznik, znajdz_karty

GRACZE = ["A", "B", "C"]
ZNAKI = {"H": "♥", "D": "♦", "C": "♣", "S": "♠"}
TALIA = [w + k for k in KOLORY for w in WARTOSCI]
FOLDER = Path(__file__).parent / "dane" / "gra"
ZNAKI_KODU = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # bez I, L, O, 0, 1, bo łatwo je pomylić
CZCIONKA = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans-Bold.ttf"  # ma znaki kart

STYL = """<style>
/* pasek Streamlit Cloud (Share, Fork) zasłania górę strony */
[data-testid="stHeader"] {display: none}
[data-testid="stMainBlockContainer"] {padding: 1rem 2rem 0; max-width: none}
/* cały ekran mieści się bez przewijania, a rozmiar tekstu (em) rośnie z szerokością ekranu */
.ekran {height: calc(100vh - 6rem); display: flex; flex-direction: column; gap: .8em;
        font-size: clamp(15px, 1.3vw, 30px); line-height: 1.25}
.gora {flex: 1; min-height: 0; display: flex; gap: 1.2em}
.zdjecie {height: 100%; max-width: 57%; object-fit: contain; object-position: top; border-radius: .6em}
.qr {width: 40%; font-size: 1.1em} .qr img {width: 65%; border-radius: .4em}
.prawa {flex: 1; min-width: 0; display: flex; flex-direction: column; gap: .5em}
.info {display: flex; justify-content: space-between; font-size: 1.3em; font-weight: 600}
.koniec {background: #f2c14e; color: #10291f; border-radius: .5em; padding: .2em .7em; font-size: 1.35em;
         font-weight: 700}
.gracz {display: flex; align-items: center; gap: 1em; background: #17523d; border-radius: .5em;
        min-height: 3.3em; padding: .1em .9em; border: 3px solid transparent}
.gracz.gra {border-color: #f2c14e}
.gracz .kto {flex: 1; min-width: 0; display: flex; align-items: baseline; gap: .8em}
.imie {font-size: 1.3em; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap}
.gracz .imie {font-size: 1.75em; flex-shrink: 0; max-width: 65%}
.gracz .kto .opis {overflow: hidden; text-overflow: ellipsis}
.opis {font-size: 1.1em; color: #cfe3d8; white-space: nowrap}
.liczba {text-align: right; font-size: 2.7em; font-weight: 700; line-height: 1.1; min-width: 2.2em}
.szansa {display: flex; justify-content: space-between; align-items: baseline; font-size: 1.15em; margin-top: .3em}
.szansa b {font-size: 1.7em; color: #f2c14e; line-height: 1}
.wykres {flex: 1; min-height: 0; width: 100%; object-fit: contain}
.lewy {display: grid; grid-template-columns: 7.5em repeat(8, 1fr); gap: .3em .5em; align-items: center}
.lewy .nr {text-align: center; color: #cfe3d8; font-size: 1.05em}
.karta {background: #fbf8f0; color: #1b1b1b; border-radius: .3em; font-size: 1.45em; font-weight: 700;
        display: flex; justify-content: center; align-items: center; gap: .3em; border: 3px solid transparent}
.karta.czerwona {color: #c3202f}
.karta.bierze {border-color: #f2c14e; box-shadow: 0 0 0 2px #f2c14e}
.karta.pusta {background: #17523d; opacity: .5}
/* nowe zdjęcie, a po nim trzy nowe karty; strona zmienia się tylko po nowej lewie, więc ruch jest jeden raz */
@keyframes pojaw {from {opacity: 0; transform: scale(.94)} to {opacity: 1; transform: none}}
@keyframes poloz {from {opacity: 0; transform: translateY(-.7em) scale(1.15)} to {opacity: 1; transform: none}}
.zdjecie, .koniec {animation: pojaw .6s ease-out both}
.karta.nowa {animation: poloz .4s ease-out both}
.karta small {color: #1b1b1b; font-weight: 600; font-size: .65em}
</style>"""

# Streamlit podpisuje pola po angielsku, więc te napisy są ukryte albo zastąpione
STYL_TELEFONU = """<style>
[data-testid="stHeader"] {display: none}
[data-testid="stMainBlockContainer"] {padding-top: 1.5rem}
[data-testid="stFileUploaderDropzoneInstructions"], [data-testid="InputInstructions"] {display: none}
[data-testid="stFileUploaderDropzone"] button p {font-size: 0}
[data-testid="stFileUploaderDropzone"] button p::after {content: "Dodaj zdjęcie"; font-size: 1.1rem}
[data-testid="stMain"] button {min-height: 3.2rem}
[data-testid="stMain"] [data-testid="stNumberInputContainer"] button {min-height: 0}
</style>"""


# --- stan gry na dysku ---

def kod_gry():
    """Kod gry z adresu strony albo None; wzór pilnuje, żeby adres nie wskazał innego folderu"""
    kod = st.query_params.get("gra", "")
    return kod if re.fullmatch(f"[{ZNAKI_KODU}]{{6}}", kod) else None


def aktualna_gra():
    """Folder najnowszego rozdania w tej grze albo None"""
    gry = sorted((FOLDER / kod_gry()).glob("*/stan.json"))  # nazwa folderu to data, więc ostatni jest najnowszy
    return gry[-1].parent if gry else None


def wczytaj(gra):
    return json.loads((gra / "stan.json").read_text(encoding="utf-8"))


def zapisz(gra, stan):
    tymczasowy = gra / "stan.tmp"
    tymczasowy.write_text(json.dumps(stan, ensure_ascii=False, indent=1), encoding="utf-8")
    tymczasowy.replace(gra / "stan.json")  # komputer nigdy nie przeczyta połowy pliku


def zgloszone(stan):
    return [(g, kolor) for g, kolor, _ in stan["meldunki"]]  # trzecia wartość to numer lewy


def policz(stan):
    return policz_rozdanie(stan["lewy"], stan["rozgrywajacy"], stan["deklaracja"], zgloszone(stan))


def szansa(stan):
    """Szansa ugrania deklaracji w procentach albo None, gdy zagrania przeczą zasadom lub są bardzo rzadkie"""
    dane = stan["lewy"], stan["rozgrywajacy"], stan["deklaracja"]
    random.seed(1)  # te same karty zawsze dają ten sam punkt wykresu
    try:
        prognoza(*dane, n=10, meldunki=zgloszone(stan))  # sprzeczne karty odpadają po 2000 losowań, nie po 200 000
        return 100 * prognoza(*dane, meldunki=zgloszone(stan))["szansa"]
    except ValueError:
        return None


# --- zdjęcie ---

@st.cache_data(max_entries=4, show_spinner="Rozpoznaję karty")  # jedno duże zdjęcie zajmuje w pamięci ok. 36 MB
def odczytaj(dane, obrot):
    """Plik zdjęcia -> (obraz, położenie kart graczy, kody kart graczy); obraz None, gdy plik jest zły"""
    obraz = cv2.imdecode(np.frombuffer(dane, np.uint8), cv2.IMREAD_COLOR)
    if obraz is None:
        return None, {}, {}
    obraz = np.rot90(obraz, obrot).copy()
    szary = cv2.cvtColor(obraz, cv2.COLOR_BGR2GRAY)
    karty = sorted(znajdz_karty(szary, 3), key=cv2.contourArea)[-3:]
    gracze = przypisz_graczy(karty) if len(karty) == 3 else zgadnij_graczy(karty, szary.shape)
    return obraz, gracze, {g: rozpoznaj(wytnij_naroznik(szary, k)) for g, k in gracze.items()}


def zgadnij_graczy(karty, ksztalt):
    """Mniej niż 3 karty: każda dostaje gracza, którego zwykłe miejsce na zdjęciu jest najbliżej"""
    miejsca = {"A": (0.5, 0.8), "B": (0.25, 0.3), "C": (0.75, 0.3)}
    srodki = [np.array(srodek(k)) / (ksztalt[1], ksztalt[0]) for k in karty]
    gracze = min(permutations(GRACZE, len(karty)),
                 key=lambda uklad: sum(np.linalg.norm(s - miejsca[g]) for s, g in zip(srodki, uklad)))
    return dict(zip(gracze, karty))


def z_minusem(punkty):
    return str(punkty).replace("-", "−")


def ladna(kod):
    return kod[:-1] + ZNAKI[kod[-1]]


def podpisz(obraz, karty, lewa, imiona):
    """Zmniejszone zdjęcie z podpisem (imię i karta) przy każdej znalezionej karcie"""
    skala = 1200 / max(obraz.shape[:2])
    maly = cv2.resize(obraz, None, fx=skala, fy=skala, interpolation=cv2.INTER_AREA)
    maly = Image.fromarray(cv2.cvtColor(maly, cv2.COLOR_BGR2RGB))
    rysik = ImageDraw.Draw(maly)
    czcionka = ImageFont.truetype(str(CZCIONKA), 40)
    zajete = np.zeros((maly.height, maly.width), np.uint8)  # 1 tam, gdzie leży karta albo inny podpis
    for karta in karty.values():
        cv2.fillConvexPoly(zajete, np.int32(karta * skala), 1)
    zajete = cv2.dilate(zajete, np.ones((21, 21), np.uint8))  # odstęp 10 pikseli od kart
    for g, karta in karty.items():
        if lewa[g] is None:
            continue
        tekst = f"{imiona[g]}\n{ladna(lewa[g])}"
        lewo, gora, prawo, dol = rysik.multiline_textbbox((0, 0), tekst, font=czcionka, align="center")
        szer, wys = int(prawo - lewo + 28), int(dol - gora + 24)
        # wszystkie miejsca co 10 pikseli: wygrywa to, które nic nie zasłania, jest blisko swojej karty
        # i dalej od cudzych, żeby było widać, czyj to podpis
        x, y = np.arange(10, maly.width - szer - 10, 10), np.arange(10, maly.height - wys - 10, 10)[:, None]
        suma = cv2.integral(zajete)  # suma zajętych pikseli w dowolnym prostokącie z 4 odczytów
        zasloniete = suma[y + wys, x + szer] - suma[y, x + szer] - suma[y + wys, x] + suma[y, x]
        odleglosc = {}
        for inny, k in karty.items():
            srodek_x, srodek_y = np.array(srodek(k)) * skala
            odleglosc[inny] = np.hypot(x + szer / 2 - srodek_x, y + wys / 2 - srodek_y)
        ocena = 1000 * zasloniete + odleglosc.pop(g)
        if odleglosc:
            ocena = ocena - 0.5 * np.min(list(odleglosc.values()), axis=0)
        wiersz, kolumna = np.unravel_index(np.argmin(ocena), ocena.shape)
        x, y = int(x[kolumna]), int(y[wiersz, 0])
        zajete[y:y + wys, x:x + szer] = 1
        rysik.rounded_rectangle((x, y, x + szer, y + wys), 12, fill="#f2c14e")
        rysik.multiline_text((x + 14 - lewo, y + 12 - gora), tekst, font=czcionka, align="center", fill="#10291f")
    return maly


# --- telefon ---

def formularz_nowej_gry():
    poprzednia = aktualna_gra()
    imiona = wczytaj(poprzednia)["imiona"] if poprzednia else {g: f"Gracz {g}" for g in GRACZE}
    st.header("Nowe rozdanie")
    with st.form("nowa"):
        a = st.text_input("Gracz A (robi zdjęcie, dół zdjęcia)", imiona["A"], max_chars=14)
        b = st.text_input("Gracz B (po lewej)", imiona["B"], max_chars=14)
        c = st.text_input("Gracz C (po prawej)", imiona["C"], max_chars=14)
        kto = st.radio("Kto wygrał licytację?", GRACZE, horizontal=True, format_func=lambda g: f"Gracz {g}")
        ile = st.number_input("Deklaracja", 100, 360, 100, step=10)
        if st.form_submit_button("Zaczynamy", type="primary", width="stretch"):
            gra = FOLDER / kod_gry() / datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            gra.mkdir(parents=True)
            zapisz(gra, {"imiona": {"A": a or "A", "B": b or "B", "C": c or "C"}, "rozgrywajacy": kto,
                         "deklaracja": ile, "lewy": [], "meldunki": [], "szanse": []})
            st.session_state["nowa_gra"] = False
            st.rerun()


def nowa_lewa(gra, stan):
    """Zdjęcie -> sprawdzenie kart -> zapis lewy"""
    nr = len(stan["lewy"]) + 1
    imiona = stan["imiona"]
    wychodzi = policz(stan)["zwyciezcy"][-1] if stan["lewy"] else stan["rozgrywajacy"]
    st.header(f"Lewa {nr} z 8")
    st.write(f"Wychodzi **{imiona[wychodzi]}**")

    plik = st.file_uploader("Zdjęcie trzech kart", type=["jpg", "jpeg"], key=f"zdjecie_{gra.name}_{nr}")
    if plik is None:
        return
    klucz = f"obrot_{plik.file_id}"
    obrot = st.session_state.get(klucz, 0)
    obraz, karty, odczyt = odczytaj(plik.getvalue(), obrot)
    if obraz is None:
        st.error("Nie można otworzyć pliku. Potrzebne jest zdjęcie JPG.")
        return
    miejsce_zdjecia = st.empty()  # podpisy zależą od kart wybranych niżej
    if st.button("Obróć zdjęcie", width="stretch", help="Karta gracza A ma być na dole"):
        st.session_state[klucz] = (obrot + 1) % 4
        st.rerun()
    if len(odczyt) < 3:
        st.warning(f"Znalezione karty: {len(odczyt)} z 3. Wybierz brakujące niżej albo zrób nowe zdjęcie.")

    st.write("Sprawdź karty:")
    lewa = {}
    for kolumna, g in zip(st.columns(3), GRACZE):
        lewa[g] = kolumna.selectbox(imiona[g], TALIA, format_func=ladna, placeholder="?", filter_mode=None,
                                    index=TALIA.index(odczyt[g]) if g in odczyt else None,
                                    key=f"karta_{g}_{plik.file_id}_{obrot}")
    miejsce_zdjecia.image(podpisz(obraz, karty, lewa, imiona))
    if None in lewa.values():
        return

    widziane = [k for poprzednia in stan["lewy"] for k in poprzednia.values()]
    powtorzone = {k for k in lewa.values() if (widziane + list(lewa.values())).count(k) > 1}
    if powtorzone:
        st.error("Ta karta już była: " + ", ".join(ladna(k) for k in powtorzone))
        return

    figura, kolor = lewa[wychodzi][:-1], lewa[wychodzi][-1]
    druga = {"K": "Q", "Q": "K"}.get(figura, "") + kolor
    meldunek = False
    if figura in ("K", "Q") and druga not in widziane + list(lewa.values()):
        meldunek = st.checkbox(f"{imiona[wychodzi]} zgłasza meldunek {ZNAKI[kolor]} (+{_PREMIA[kolor]})",
                               key=f"meldunek_{plik.file_id}")

    if st.button("Zatwierdź lewę", type="primary", width="stretch"):
        (gra / f"lewa_{nr}.jpg").write_bytes(plik.getvalue())
        podpisz(obraz, karty, lewa, imiona).save(gra / f"podpis_{nr}.jpg")
        stan["lewy"].append(lewa)
        if meldunek:
            stan["meldunki"].append([wychodzi, kolor, nr])
        stan["szanse"].append(szansa(stan))  # liczone raz tutaj, komputer tylko pokazuje
        zapisz(gra, stan)
        st.rerun()


def widok_telefonu():
    gra = aktualna_gra()
    if gra is None or st.session_state.get("nowa_gra"):
        formularz_nowej_gry()
        return
    stan = wczytaj(gra)
    if len(stan["lewy"]) < 8:
        nowa_lewa(gra, stan)
    else:
        st.header("Koniec rozdania")
        wynik = policz(stan)
        for g in GRACZE:
            st.write(f"{stan['imiona'][g]}: zebrane {wynik['punkty_po_lewach'][-1][g]}, "
                     f"do zapisu **{z_minusem(wynik['punkty'][g])}**")

    st.divider()
    if stan["lewy"] and st.button("Cofnij ostatnią lewę", width="stretch"):
        nr = len(stan["lewy"])
        stan["lewy"].pop()
        stan["szanse"].pop()
        stan["meldunki"] = [m for m in stan["meldunki"] if m[2] < nr]
        zapisz(gra, stan)
        st.rerun()
    nowe = "Nowe rozdanie" if len(stan["lewy"]) == 8 else "Przerwij i zacznij nowe rozdanie"
    if st.button(nowe, width="stretch"):
        st.session_state["nowa_gra"] = True
        st.rerun()


# --- komputer ---

def adres_telefonu():
    adres = urlsplit(st.context.url)
    koncowka = f"/?widok=telefon&gra={kod_gry()}"
    if adres.hostname not in ("localhost", "127.0.0.1"):
        return f"{adres.scheme}://{adres.netloc}{koncowka}"  # strona w internecie: ten sam adres dla telefonu
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as gniazdo:
        gniazdo.connect(("192.0.2.1", 80))  # nic nie wysyła, tylko wybiera kartę sieciową komputera
        ip = gniazdo.getsockname()[0]
    return f"http://{ip}:{adres.port}{koncowka}"


def kod_qr():
    """Adres dla telefonu i ten sam adres jako obraz PNG"""
    adres = adres_telefonu()
    kod = cv2.QRCodeEncoder_create().encode(adres)
    kod = cv2.resize(kod, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)
    return adres, cv2.imencode(".png", kod)[1].tobytes()


def html_obrazu(dane, typ, klasa=""):
    """Obraz wpisany w stronę, żeby zdjęcie, wyniki i wykres były w jednym układzie"""
    return f'<img class="{klasa}" src="data:image/{typ};base64,{base64.b64encode(dane).decode()}">'


def html_naglowka(stan, wynik):
    ile = len(stan["lewy"])
    if ile < 8:
        atut = f"atut {ZNAKI[wynik['atut']]}" if wynik and wynik["atut"] else "bez atutu"
        return (f'<div class="info"><span>Teraz lewa {ile + 1}: dodaj zdjęcie telefonem</span>'
                f'<span>{atut}</span></div>')
    g, deklaracja = stan["rozgrywajacy"], stan["deklaracja"]
    koniec = f"ugrywa {deklaracja}" if wynik["punkty"][g] > 0 else f"nie ugrywa {deklaracja} i tyle traci"
    return (f'<div class="koniec">{escape(stan["imiona"][g])} {koniec}</div>'
            f'<div class="info"><span>Koniec rozdania</span><span>do zapisu</span></div>')


def html_graczy(stan, wynik):
    koniec = len(stan["lewy"]) == 8
    zebrane = wynik["punkty_po_lewach"][-1] if wynik else dict.fromkeys(GRACZE, 0)
    nastepny = wynik["zwyciezcy"][-1] if wynik else stan["rozgrywajacy"]
    pola = ""
    for g in GRACZE:
        gra = g == stan["rozgrywajacy"]
        opisy = [f"zebrane {zebrane[g]}"] if koniec else []
        if gra:
            opisy.append(f"gra {stan['deklaracja']}")
        elif koniec:
            opisy.append("zaokrąglone")
        if g == nastepny and not koniec:
            opisy.append("wychodzi")
        pola += (f'<div class="gracz {"gra" if gra else ""}"><div class="kto">'
                 f'<div class="imie">{escape(stan["imiona"][g])}</div>'
                 f'<div class="opis">{", ".join(opisy)}</div></div>'
                 f'<div class="liczba">{z_minusem(wynik["punkty"][g]) if koniec else zebrane[g]}</div></div>')
    return pola


def html_lew(stan, wynik):
    """Tabela: wiersz to gracz, kolumna to lewa, złota ramka to zwycięzca lewy"""
    pola = '<div></div>' + "".join(f'<div class="nr">{nr}</div>' for nr in range(1, 9))
    premie = {(g, nr): _PREMIA[kolor] for g, kolor, nr in stan["meldunki"]}
    for g in GRACZE:
        pola += f'<div class="imie">{escape(stan["imiona"][g])}</div>'
        for nr in range(1, 9):
            if nr > len(stan["lewy"]):
                pola += '<div class="karta pusta">&nbsp;</div>'
                continue
            kod = stan["lewy"][nr - 1][g]
            klasy = "karta" + (" czerwona" if kod[-1] in "HD" else "")
            klasy += " bierze" if wynik["zwyciezcy"][nr - 1] == g else ""
            nowa = nr == len(stan["lewy"])
            klasy += " nowa" if nowa else ""
            styl = f' style="animation-delay: {0.5 + 0.2 * GRACZE.index(g):.1f}s"' if nowa else ""
            premia = f"<small>+{premie[g, nr]}</small>" if (g, nr) in premie else ""
            pola += f'<div class="{klasy}"{styl}>{ladna(kod)}{premia}</div>'
    return f'<div class="lewy">{pola}</div>'


@st.cache_data(max_entries=100, show_spinner=False)  # ten sam plik co 2 sekundy, więc strona się nie przerysowuje
def wykres_szansy(wartosci, wysokosc):
    """Szansa po każdej lewie -> wykres SVG"""
    matplotlib.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    fig = Figure(figsize=(8, wysokosc), layout="constrained")  # bez pyplot, bo kilka gier rysuje naraz
    ax = fig.subplots()
    lewy = range(1, len(wartosci) + 1)
    ax.fill_between(lewy, wartosci, color="#f2c14e", alpha=0.18, linewidth=0)
    ax.plot(lewy, wartosci, "o-", color="#f2c14e", linewidth=3.5, markersize=10,
            markeredgecolor="#0f3d2e", markeredgewidth=2)
    ax.axhline(0, color="white", alpha=0.3, linewidth=1, zorder=0)
    punkt_na_procent = (72 * wysokosc - 28) / 150  # wysokość 1% na wykresie, w punktach jak rozmiar czcionki
    for i, w in enumerate(wartosci):
        ostatni = i == len(wartosci) - 1
        tekst, rozmiar = f"{w:.0f}%", 21 if ostatni else 15
        # podpis stoi równo nad punktem; im bardziej stroma linia obok, tym wyżej, żeby jej nie dotykał
        wzrost = max([0] + [s - w for s in wartosci[max(i - 1, 0):i + 2]]) * punkt_na_procent
        pol_podpisu = rozmiar * (0.27 * len(tekst) + 0.25)
        odstep = max(13, 7 + wzrost * pol_podpisu / 66)  # 66 punktów dzieli sąsiednie lewy
        ax.annotate(tekst, (i + 1, w), xytext=(0, odstep), textcoords="offset points", ha="center",
                    color="white" if ostatni else "#cfe3d8", fontsize=rozmiar,
                    fontweight="bold" if ostatni else "normal")
    # oś zaczyna się poniżej zera, żeby punkt 0% nie zasłaniał numeru lewy
    ax.set(xlim=(0.5, 8.5), ylim=(-15, 135), xticks=range(1, 9), yticks=[0, 50, 100],
           yticklabels=["0%", "50%", "100%"])
    ax.annotate("lewa", (0, 0), xycoords="axes fraction", xytext=(-4, -4), textcoords="offset points",
                ha="right", va="top", color="#cfe3d8", fontsize=15)  # w wierszu numerów, więc wykres jest wyższy
    ax.tick_params(colors="#cfe3d8", labelsize=15, length=0)
    ax.spines[:].set_visible(False)
    for linia in ax.lines:
        linia.set_clip_on(False)  # punkt na 0% nie jest ucięty przez brzeg wykresu
    plik = io.BytesIO()
    fig.savefig(plik, format="svg", transparent=True)
    return plik.getvalue()


@st.fragment(run_every=2)
def tablica():
    gra = aktualna_gra()
    if gra is None:
        adres, kod = kod_qr()
        st.html(f'<div class="ekran"><div class="qr"><h1>Tysiąc</h1><p>Zeskanuj kod telefonem '
                f'i zacznij rozdanie.</p>{html_obrazu(kod, "png")}<p>{adres}</p></div></div>')
        return
    stan = wczytaj(gra)
    ile = len(stan["lewy"])
    wynik = policz(stan) if ile else None
    if ile:
        lewa_strona = html_obrazu((gra / f"podpis_{ile}.jpg").read_bytes(), "jpeg", "zdjecie")
    else:
        adres, kod = kod_qr()
        lewa_strona = f'<div class="qr"><p>Telefon:</p>{html_obrazu(kod, "png")}<p>{adres}</p></div>'
    wartosci = [w for w in stan["szanse"] if w is not None]
    wysokosc = 2.6 if ile < 8 else 2.2  # na końcu jest dodatkowy pasek z wynikiem
    imie = escape(stan["imiona"][stan["rozgrywajacy"]])
    procent = f"<b>{wartosci[-1]:.0f}%</b>" if wartosci else ""
    szansa_html = f'<span>Szansa, że {imie} ugra {stan["deklaracja"]}</span>{procent}'
    if len(wartosci) < ile:
        szansa_html = "<b>Brak prognozy, sprawdź karty</b>"  # sam duży napis, bo z opisem obok się nie mieści
    st.html(f'<div class="ekran"><div class="gora">{lewa_strona}<div class="prawa">'
            f'{html_naglowka(stan, wynik)}{html_graczy(stan, wynik)}'
            f'<div class="szansa">{szansa_html}</div>'
            f'{html_obrazu(wykres_szansy(wartosci, wysokosc), "svg+xml", "wykres")}</div></div>'
            f'{html_lew(stan, wynik)}</div>')


telefon = st.query_params.get("widok") == "telefon"
st.set_page_config(page_title="Tysiąc", page_icon="🃏", layout="centered" if telefon else "wide")
if telefon:
    st.html(STYL_TELEFONU)
    if kod_gry():
        widok_telefonu()
    else:
        st.error("Zeskanuj kod QR z ekranu komputera.")
else:
    if kod_gry() is None:  # nowy gość dostaje własną grę
        st.query_params["gra"] = "".join(secrets.choice(ZNAKI_KODU) for _ in range(6))
    st.html(STYL)
    tablica()
    with st.popover("Kod QR dla telefonu"):
        adres_qr, obraz_qr = kod_qr()
        st.image(obraz_qr, width=280)
        st.write(adres_qr)
