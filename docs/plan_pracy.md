# Plan pracy

Termin oddania: **08.01.2027**. Cel zespołu: wszystko gotowe do **25.12.2026**, reszta to zapas.
Praca zdalna; każdy w swoim pliku i na swojej gałęzi, scalanie przez pull request.
**Zasada:** po skończeniu kroku zaznacz go tutaj (`- [x]`) w tym samym pull requeście.

## Krok 0 — do 05.12 (wszyscy)

- [ ] Każdy ma dostęp do repozytorium i do folderu na Dysku Google.
- [ ] Każdy potwierdza na czacie kontrakt z `README.md` (kody kart, format CSV, funkcje łączące moduły) albo zgłasza uwagi.
- [ ] Każdy tworzy swoją gałąź: `wykrywanie`, `rozpoznawanie`, `gra`.

## Terminy

- [ ] **17.12 · Mykhailo:** zdjęcia strojeniowe i poza warunkami na Dysku; `etykiety/*.csv` w repo. Zdjęć testowych nie wysyłamy.
- [ ] **19.12 · Hubert:** `wytnij_narozniki_talii` działa na zdjęciach talii (to blokuje Mykhaila).
- [ ] **22.12 · Hubert:** `wytnij_narozniki` działa na lewach ze strojenia.
- [x] **22.12 · Nazar:** `policz_rozdanie` i `prognoza` sprawdzone na `etykiety/*.csv`.
- [ ] **23.12 · Hubert:** przypisanie graczy, błędy wykrywania na zdjęciach poza warunkami, zdjęcia swoją talią (`poza_warunkami/inna_talia/`).
- [ ] **23.12 · Mykhailo:** `rozpoznaj`: `matchTemplate` i sieci Keras porównane na walidacji.
- [ ] **24.12 · Mykhailo:** integracja w `notatnik.ipynb`.
- [ ] **25.12 · Mykhailo:** jeden przebieg na teście (zdjęcia testowe tylko u Mykhaila).
- [ ] **25.12 · wszyscy:** analiza błędów swojego modułu, slajdy swojej części.
- [ ] **08.01.2027 · Mykhailo:** oddanie projektu (termin prowadzącego).

## Kto na kogo czeka

- Hubert może zacząć od razu na kilku własnych zdjęciach trzech kart na ciemnym tle (tylko do pisania kodu, nie do zbioru); strojenie na zdjęciach od Mykhaila od 17.12.
- Mykhailo czeka na narożniki talii od Huberta (19.12).
- Nazar nie czeka na nikogo: zaczyna od wymyślonych rozdań, potem sprawdza na `etykiety/*.csv`.
