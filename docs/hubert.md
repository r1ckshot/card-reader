# Hubert — wykrywanie kart

**Pliki:** `wykrywanie.py` (funkcje z kontraktu), `notatniki/wykrywanie.ipynb` (kroki, strojenie, błędy).
**Gałąź:** `wykrywanie`.
**Kontrakt:** `README.md`, sekcja „Kontrakt”. Daty: `docs/plan_pracy.md`.

## Wejście i wyjście

- Wejście: zdjęcie lewy z `dane/strojenie/` (BGR, `cv2.imread`).
- Wyjście `wytnij_narozniki(obraz)`: `{"A": naroznik, "B": naroznik, "C": naroznik}`.
- Wyjście `wytnij_narozniki_talii(obraz)`: lista 24 narożników w kolejności rzędów talii (H, D, C, S; w rzędzie 9, 10, J, Q, K, A).
- Narożnik: skala szarości, `uint8`, rozmiar `ROZMIAR_NAROZNIKA`.

## Kroki

Start od razu: kilka własnych zdjęć trzech kart na ciemnym tle wystarczy do pisania kodu. Strojenie dopiero na zdjęciach z `dane/strojenie/` (od 08.12).

1. Progowanie Otsu i kontury (laboratorium 3); kontury przybliżone czworokątem `approxPolyDP`, odrzucenie małych pól (laboratorium 5).
2. Uporządkowanie czterech rogów i `warpPerspective` do stałego rozmiaru karty w pionie.
3. Wycięcie lewego górnego narożnika z wartością i kolorem, zmiana rozmiaru na `ROZMIAR_NAROZNIKA`.
4. Gracz według środka karty względem środka kadru: dół A, lewo B, prawo C.
5. `wytnij_narozniki_talii`: 24 karty posortowane rzędami (y), a w rzędzie od lewej (x).
6. Strojenie tylko na `dane/strojenie/`: próg, dokładność przybliżenia konturu, minimalne pole, rozmiar narożnika. Wybrane wartości zapisać w notatniku.
7. Zdjęcia `dane/poza_warunkami/`: ile kart wykryto w każdej grupie i przykłady porażek. To jest analiza słabych stron na prezentację.

## Zdjęcia Twoją talią

Twoja talia (inny kolor i wizerunki) to „druga talia” do analizy słabych stron modelu.
Po 08.12 dostaniesz od Mykhaila instrukcję krok po kroku: 1–2 rozdania i 2 zdjęcia talii w siatce, do `dane/poza_warunkami/inna_talia/`.
Te zdjęcia nie idą do uczenia, tylko do sprawdzenia, jak model radzi sobie z inną talią.

## Terminy

- **10.12:** obie funkcje działają na zdjęciach strojeniowych. Na to czeka Mykhailo (uczy na narożnikach).
- **12.12:** zdjęcia Twoją talią na Dysku.
- **14.12:** przypisanie graczy sprawdzone, błędy na zdjęciach poza warunkami opisane.

## Gotowe, gdy

- Na każdym z 48 zdjęć lew są 3 narożniki, a na każdym zdjęciu talii 24.
- W notatniku widać kroki na jednym zdjęciu: próg, kontury, wyprostowana karta, narożnik.
- W notatniku jest tabela błędów dla zdjęć poza warunkami.

## Nie robić

- Nie otwierać `dane/test/` przed 16.12.
- Nie zmieniać nazw funkcji ani formatu narożnika bez uzgodnienia.
- Zapożyczony kod (np. porządkowanie rogów) zawsze z adresem źródła w komentarzu.
