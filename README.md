# Licznik punktów i prognoza wyniku w grze w tysiąca na podstawie zdjęć

**Autorzy:** Mykhailo Kapustianyk, Hubert Jędruchniewicz, Nazar Malizderskiy
**Przedmiot:** Wizja komputerowa, grupa ISI 2.3

Po każdej lewie robione jest zdjęcie trzech kart na stole.
Program rozpoznaje karty, przypisuje je graczom, wyznacza zwycięzcę lewy i liczy punkty rozdania.
Szczegóły: `docs/karta_projektu.pdf`, `docs/plan_oceny.pdf`, `docs/podzial_zadan.pdf`.

## Struktura

```
wykrywanie.py      zdjęcie -> narożniki kart graczy A, B, C   (Hubert)
rozpoznawanie.py   narożnik -> kod karty                     (Mykhailo)
gra.py             8 lew -> zwycięzcy, meldunki, punkty      (Nazar)
notatnik.ipynb     integracja, ewaluacja, pokaz              (Mykhailo)
app.py             tablica wyników na komputer i telefon     (Mykhailo)
notatniki/         strojenie i błędy każdego modułu: wykrywanie, rozpoznawanie, gra
etykiety/          prawdziwe karty i protokół rozdań (CSV; etykiety testowe tylko u Mykhaila)
docs/              karta projektu, plan oceny, podział, plan pracy
wyniki/            tabele i wykresy z ewaluacji
dane/, modele/     tylko lokalnie, kopia z Dysku Google (w git tylko modele/wzorce.npz)
```

## Kontrakt

### Kody kart

Kod = wartość + kolor, np. `AH` (as kier), `10S` (dziesiątka pik), `QD` (dama karo).

- Wartości: `9`, `10`, `J` (walet), `Q` (dama), `K` (król), `A` (as).
- Kolory: `H` (kier), `D` (karo), `C` (trefl), `S` (pik).
- Gracze: `A` (robi zdjęcie, dół kadru), `B` (lewa strona), `C` (prawa strona).

### Pliki zdjęć (Dysk Google → lokalnie `dane/`)

- `dane/strojenie/r01_l1.jpg`: rozdanie 01, lewa 1; rozdania 01–06.
- `dane/strojenie/talia_01.jpg`: rozłożona talia; 4 rzędy (H, D, C, S) po 6 kart (9, 10, J, Q, K, A).
- `dane/test/r07_l1.jpg`: rozdania 07–10.
- `dane/poza_warunkami/`: `nachodzace_01.jpg`, `kat_01.jpg`, `jasne_tlo_01.jpg`.
- `dane/poza_warunkami/inna_talia/`: `r11_l1.jpg` (rozdanie 11, druga talia), `talia_01.jpg`, `talia_02.jpg`.

### `etykiety/zdjecia.csv`: karty na każdym zdjęciu lewy

```
plik,zbior,rozdanie,lewa,A,B,C
r01_l1.jpg,strojenie,1,1,AH,10H,9S
```

### `etykiety/rozdania.csv`: protokół rozdania

```
rozdanie,zbior,rozgrywajacy,deklaracja,meldunki,punkty_A,punkty_B,punkty_C
1,strojenie,A,120,A:H;B:S,120,30,20
```

`meldunki`: `gracz:kolor` rozdzielone `;`, puste, gdy brak.
`punkty_*`: wynik rozdania policzony ręcznie (rozgrywający ±deklaracja, pozostali zaokrągleni do 10).

### Funkcje łączące moduły

```python
# wykrywanie.py
ROZMIAR_NAROZNIKA = (50, 120)                     # szerokość, wysokość; stroi Hubert
wytnij_narozniki(obraz) -> {"A": naroznik, "B": naroznik, "C": naroznik}
wytnij_narozniki_talii(obraz) -> [24 narożniki w kolejności rzędów talii]
# naroznik: obraz w skali szarości, uint8, rozmiar ROZMIAR_NAROZNIKA

# rozpoznawanie.py
rozpoznaj(naroznik) -> "10H"

# gra.py
policz_rozdanie(lewy, rozgrywajacy="A", deklaracja=None, meldunki=None) -> dict
prognoza(lewy_dotychczas, rozgrywajacy, deklaracja, n=1000, meldunki=None) -> {"srednie": {...}, "szansa": 0.62}
# meldunki: lista [("A", "H"), ...] albo None (wtedy wykrywane)
# lewy: lista od 1 do 8 słowników {"A": "AH", "B": "10H", "C": "9S"}
# pierwszą lewę zaczyna rozgrywający, kolejne zwycięzca poprzedniej
```

`policz_rozdanie` zwraca słownik z kluczami: `zwyciezcy` (8 × `"A"`/`"B"`/`"C"`), `meldunki`, `atut`, `punkty_po_lewach`, `punkty` (wynik rozdania).
Przed ósmą lewą `punkty` to suma dotychczas zebranych punktów, bez rozliczenia deklaracji.

## Dane

Zdjęcia i modele są na Dysku Google, poza git: https://drive.google.com/drive/folders/1N9GXwkw7fyeAatzJBrn7r78PwgHhYzrz?usp=sharing

1. Na Dysku: prawy przycisk na folderze `wizja_projekt` → „Pobierz” (zip).
2. Rozpakować tak, żeby `dane/` i `modele/` leżały bezpośrednio w katalogu repozytorium (`card-reader/dane/strojenie/...`).
3. Po każdej zmianie na Dysku pobrać ponownie.

Zdjęć testowych (`dane/test/`) nie ma na Dysku; test uruchamia raz Mykhailo na końcu.

## Uruchomienie

```
pip install -r requirements-notatniki.txt
```

Pobrać dane (sekcja wyżej), potem uruchomić `notatnik.ipynb` od góry do dołu.

### Tablica wyników na żywo

```
pip install -r requirements.txt
python -m streamlit run app.py
```

1. Lokalnie komputer i telefon są w tej samej sieci (np. telefon udostępnia internet komputerowi). Na Streamlit Community Cloud sieci mogą być różne.
2. Na komputerze otworzyć http://localhost:8501, telefonem zeskanować kod QR. Kod gry jest już w adresie, każdy komputer dostaje własną grę.
3. Na telefonie: nowe rozdanie, potem po każdej lewie jedno zdjęcie, sprawdzenie kart i „Zatwierdź lewę”.
4. Tablica na komputerze odświeża się sama. Zdjęcia i przebieg gry zapisują się w `dane/gra/<kod>/`.

Karty muszą leżeć na ciemnym, jednolitym tle, bez nachodzenia; karta gracza A na dole zdjęcia.

## Użycie narzędzi AI

Kod napisano z pomocą narzędzi AI. Każdy autor rozumie i potrafi wyjaśnić swoją część.

## Źródła

Każdy zapożyczony fragment kodu ma w komentarzu adres źródła; zbiorcza lista poniżej.

-
