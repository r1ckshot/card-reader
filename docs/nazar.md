# Nazar — gra i statystyki

**Pliki:** `gra.py` (funkcje z kontraktu), `notatniki/gra.ipynb` (sprawdzenia, prognoza, wykresy).
**Gałąź:** `gra`.
**Zasady gry:** `docs/zasady_gry.md`. **Kontrakt:** `README.md`. Daty: `docs/plan_pracy.md`.

Moduł nie potrzebuje zdjęć: pracuje na kodach kart. Można zacząć od razu, na wymyślonych rozdaniach.

## Wejście i wyjście

- `lewy`: lista 8 słowników `{"A": "AH", "B": "10H", "C": "9S"}`, w kolejności lew.
- `rozgrywajacy`: `"A"`, `"B"` albo `"C"`; `deklaracja`: liczba albo `None`; `meldunki`: lista `[("A", "H"), ...]` albo `None` (wtedy wykrywane).
- `policz_rozdanie` zwraca: `zwyciezcy`, `meldunki`, `atut`, `punkty_po_lewach`, `punkty`.
- `prognoza(lewy_dotychczas, rozgrywajacy, deklaracja, n=1000)` zwraca `{"srednie": {"A": ..., "B": ..., "C": ...}, "szansa": ...}`.

## Kroki

1. Funkcje pomocnicze: wartość i kolor z kodu karty, punkty karty, starszeństwo.
2. Zwycięzca lewy przy znanym wychodzącym i atucie.
3. `policz_rozdanie`: 8 lew, wychodzący z poprzedniej lewy, punkty z lew i meldunków, wynik rozgrywającego (±deklaracja), pozostali zaokrągleni do 10.
4. Wykrywanie meldunków, gdy nie są podane: gracz wyszedł królem lub damą, a drugą kartę pary zagrał później.
5. Punkty po każdej lewie: tabela do pokazu.
6. `prognoza`: niewidziane karty losowo rozdane między graczy, reszta rozdania rozegrana losowo z obowiązkiem koloru, 1000 powtórzeń; średnie punkty i odsetek ugranych deklaracji.
7. Kaskada błędów: podmiana jednej karty w lewie i porównanie zwycięzców i punktów z prawdziwym przebiegiem.

## Terminy

- **08.12:** `etykiety/*.csv` z prawdziwymi rozdaniami w repo (od Mykhaila).
- **14.12:** obie funkcje gotowe i sprawdzone.

## Gotowe, gdy

- Przykład z `docs/zasady_gry.md` daje dokładnie te same punkty.
- Dla rozdań z `etykiety/rozdania.csv` punkty zgadzają się z kolumnami `punkty_A`, `punkty_B`, `punkty_C` (liczone ręcznie).
- W notatniku jest wykres szansy ugrania deklaracji po każdej lewie.

## Nie robić

- Nie zmieniać kodów kart ani nazw funkcji bez uzgodnienia.
- Prognozy nie stroić na rozdaniach testowych (07–10).
