# Hubert — wykrywanie kart

**Pliki:** `wykrywanie.py`, `notatniki/wykrywanie.ipynb`. **Gałąź:** `wykrywanie`.
**Kontrakt:** `README.md`. Daty: `docs/plan_pracy.md`.

## Co robisz

Ze zdjęcia znajdujesz karty i wycinasz z nich narożniki (lewy górny róg: wartość i kolor).
Mykhailo na tych narożnikach uczy rozpoznawanie.

- `wytnij_narozniki(obraz)` → `{"A": ..., "B": ..., "C": ...}`. A na dole kadru, B po lewej, C po prawej.
- `wytnij_narozniki_talii(obraz)` → lista 24 narożników: rzędy H, D, C, S; w rzędzie 9, 10, J, Q, K, A.
- Narożnik: skala szarości, `uint8`, rozmiar `ROZMIAR_NAROZNIKA`.

## Kroki

1. Otsu i kontury (lab 3), czworokąt `approxPolyDP`, odrzucenie małych pól (lab 5).
2. `warpPerspective`: karta w pionie.
3. Wycięcie narożnika i zmiana rozmiaru.
4. Gracz według położenia karty w kadrze.
5. Strojenie tylko na `dane/strojenie/` (próg, pole, rozmiar narożnika); wartości zapisz w notatniku.
6. `dane/poza_warunkami/`: ile kart wykryto i gdzie zawodzi (analiza słabych stron).
7. Zdjęcia Twoją talią: `docs/inna_talia.md`.

Zacząć możesz od razu na własnych zdjęciach trzech kart na ciemnym tle. Zdjęcia do strojenia są na Dysku od 17.12.

## Terminy

- **19.12:** `wytnij_narozniki_talii` działa (na to czeka Mykhailo).
- **22.12:** `wytnij_narozniki` działa na lewach ze strojenia.
- **23.12:** zdjęcia Twoją talią na Dysku, błędy na zdjęciach poza warunkami opisane.

## Gotowe, gdy

- Na każdym z 48 zdjęć lew są 3 narożniki, na każdym zdjęciu talii 24.
- W notatniku widać kroki na jednym zdjęciu i tabelę błędów.

## Pamiętaj

- Nie zmieniaj nazw funkcji ani formatu narożnika bez uzgodnienia.
- Cudzy kod: adres źródła w komentarzu.
- Zdjęć testowych nie ma na Dysku; test uruchamia raz Mykhailo na końcu.
