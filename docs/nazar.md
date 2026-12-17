# Nazar — gra i statystyki

**Pliki:** `gra.py`, `notatniki/gra.ipynb`. **Gałąź:** `gra`.
**Zasady:** `docs/zasady_gry.md`. **Kontrakt:** `README.md`. Daty: `docs/plan_pracy.md`.

## Co robisz

Z kodów kart (np. `AH`, `10S`) liczysz wynik jednego rozdania i prognozę.
Nie potrzebujesz zdjęć ani niczyjego kodu: zacznij od razu.

- `policz_rozdanie(lewy, rozgrywajacy, deklaracja, meldunki)`: zwycięzcy lew, meldunki, atut, punkty po każdej lewie, punkty końcowe.
- `prognoza(lewy_dotychczas, rozgrywajacy, deklaracja, n=1000)`: średnie punkty graczy i szansa ugrania deklaracji.
- `lewy`: 8 słowników `{"A": "AH", "B": "10H", "C": "9S"}`. `meldunki`: `[("A", "H")]` albo `None` (wtedy wykryj).

## Kroki

1. Punkty karty, starszeństwo, wartość i kolor z kodu.
2. Kto wygrywa lewę (z atutem).
3. `policz_rozdanie`: 8 lew, meldunki, wynik rozgrywającego (±deklaracja), reszta zaokrąglona do 10.
4. Wykrywanie meldunków, gdy ich nie podano.
5. `prognoza`: nieznane karty losowo między graczy, reszta rozdania losowo, 1000 powtórzeń.
6. Kaskada błędów: podmień jedną kartę w lewie i zobacz, co się zmienia.

## Terminy

- **17.12:** `etykiety/*.csv` w repo (od Mykhaila).
- **22.12:** obie funkcje gotowe i sprawdzone.

## Gotowe, gdy

- Przykład z `docs/zasady_gry.md` daje te same punkty.
- Rozdania z `etykiety/rozdania.csv` (strojenie) dają `punkty_A/B/C` zgodne z plikiem.
- W notatniku jest wykres szansy ugrania deklaracji po każdej lewie.

## Pamiętaj

- Nie zmieniaj kodów kart ani nazw funkcji bez uzgodnienia.
- Prognozy nie stroić na rozdaniach testowych.
