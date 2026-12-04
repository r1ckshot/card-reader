# Tysiąc — zasady przyjęte w projekcie

Wariant uproszczony, zgodny z kartą projektu. W różnych gronach szczegóły się różnią.

## 1. Talia i gracze

- Trzech graczy: A, B, C.
- Talia 24 kart: 9, 10, J (walet), Q (dama), K (król), A (as) w 4 kolorach: kier (H), karo (D), trefl (C), pik (S).

## 2. Punkty kart i starszeństwo

| Karta | Punkty |
|---|---|
| A (as) | 11 |
| 10 | 10 |
| K (król) | 4 |
| Q (dama) | 3 |
| J (walet) | 2 |
| 9 | 0 |

- Cała talia: 120 punktów.
- Starszeństwo: A > 10 > K > Q > J > 9. Dziesiątka jest starsza od króla.

## 3. Przebieg rozdania

1. **Rozdanie kart:** każdy dostaje 7 kart, 3 karty idą do musiku.
2. **Licytacja:** gracze po kolei podbijają o 10, zaczynając od 100; kto nie chce, mówi „pas”. Ostatni zostaje **rozgrywającym**, jego liczba to **deklaracja**. Ponad 120 można licytować tylko z meldunkiem.
3. **Musik:** rozgrywający bierze 3 karty musiku i oddaje po jednej karcie każdemu z pozostałych. Każdy ma 8 kart. Rozgrywający może podnieść deklarację, ale nie obniżyć.
4. **8 lew:** w każdej lewie każdy gracz kładzie jedną kartę.
5. **Liczenie punktów.**

Pełna gra to kolejne rozdania aż do 1000 punktów; projekt liczy jedno rozdanie.

## 4. Lewa

- Pierwszą lewę zaczyna rozgrywający, każdą następną zwycięzca poprzedniej.
- Kolor pierwszej karty to kolor lewy.
- Obowiązek: dołożyć do koloru; jeśli brak, dać atut; jeśli brak obu, dowolna karta. Program tego nie sprawdza.
- Lewę bierze najwyższy atut, a bez atutu najwyższa karta koloru lewy. Karta innego koloru (nie atut) nigdy nie wygrywa.
- Zwycięzca bierze 3 karty z ich punktami i wychodzi w następnej lewie.

## 5. Meldunek i atut

- Meldunek: król i dama jednego koloru w ręku jednego gracza.
- Zgłasza się go tylko przy wyjściu: gracz kładzie króla lub damę z pary.
- Premia: kier 100, karo 80, trefl 60, pik 40. Premia zostaje u gracza, nawet jeśli lewę bierze ktoś inny.
- Kolor meldunku staje się atutem do końca rozdania albo do kolejnego meldunku.
- Bez podanych meldunków program wykrywa je po rozdaniu: gracz wyszedł królem lub damą, a drugą kartę pary zagrał później.

## 6. Wynik rozdania

- Każdy liczy punkty z wziętych lew plus swoje meldunki.
- **Rozgrywający:** co najmniej deklaracja daje +deklaracja (nawet przy większej liczbie punktów); mniej daje −deklaracja.
- **Pozostali:** swoje punkty zaokrąglone do 10, piątka w górę (47 → 50, 44 → 40, 45 → 50).

## 7. Przykład (pierwsze 3 lewy z 8)

Rozgrywający A, deklaracja 110.

- **Lewa 1.** Wychodzi A: 10S; B: KS; C nie ma pika: 9D. Bez atutu wygrywa 10S. A bierze 10 + 4 + 0 = 14.
- **Lewa 2.** Wychodzi A z KH i zgłasza meldunek (ma też QH): +100, atut kier. B: AH, C: 10H. Wygrywa AH. B bierze 4 + 11 + 10 = 25.
- **Lewa 3.** Wychodzi B: AC; C: 9C; A nie ma trefla, daje atut JH. Atut wygrywa. A bierze 11 + 0 + 2 = 13.

Po 3 lewach: A 27 z kart + 100 za meldunek, B 25, C 0.

Po 8 lewach (przykładowo): A 38 z kart, B 52, C 30, razem 120.
- A: 38 + 100 = 138 ≥ 110, więc +110.
- B: 52 → 50.
- C: 30 → 30.

## 8. Co widzi kamera

- Po każdej lewie jedno zdjęcie trzech kart: A na dole kadru, B po lewej, C po prawej.
- Kto wychodził, wynika z poprzedniej lewy; w pierwszej wychodzi rozgrywający.
- Meldunku nie widać na zdjęciu: jest podany albo wykrywany po rozdaniu.
