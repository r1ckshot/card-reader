# Tysiąc card reader — team project

Course: Wizja komputerowa (computer vision), Politechnika Lubelska, master's AI.
Goal: from one photo per trick (lewa), recognise the 3 cards, assign them to players, find the trick winner and score one hand (rozdanie, 8 tricks) of the card game tysiąc for 3 players.
Plan and grading: `docs/karta_projektu.pdf`, `docs/plan_oceny.pdf`. Who does what: `docs/podzial_zadan.pdf`. Dates: `docs/plan_pracy.md`.

## Modules and owners
- `wykrywanie.py` — Hubert: photo → card corners per player (Otsu, contours, approxPolyDP, warpPerspective).
- `rozpoznawanie.py` — Mykhailo: corner → card code (matchTemplate baseline vs Keras CNNs).
- `gra.py` — Nazar: 8 tricks → winners, melds (meldunki), trump, points, Monte Carlo forecast.
- `notatnik.ipynb` — Mykhailo: integration, evaluation, live demo.
- `app.py` — Mykhailo: Streamlit scoreboard; PC shows the board, phone (`?widok=telefon&gra=<code>`) adds photos; state in `dane/gra/<code>/`. `requirements.txt` holds only what the hosted app needs, notebooks use `requirements-notatniki.txt`.

Each owner also has a personal notebook `notatniki/<module>.ipynb` for experiments, tuning, plots and error analysis; it is what they show at the presentation. The `.py` file holds only the contract functions (importable by the integration).

The contract between modules (card codes, CSV format, function signatures) is in `README.md`, section "Kontrakt".

## Rules
- Work only in your own module file and notebook, on your own branch (`wykrywanie`, `rozpoznawanie`, `gra`). Merge to `main` via pull request; Mykhailo merges.
- When a step from `docs/plan_pracy.md` is done, tick it (`- [x]`) in the same pull request.
- Do not change a contract function signature or the CSV format alone. Propose the change to the team first, then update `README.md`.
- Never tune anything on `dane/test/`. The test set is run once, at the end, by the integrator. Tuning uses only `dane/strojenie/` (validation = 1 hand, split by hand, not by photo).
- Keep the code simple and close to the course labs (OpenCV: `threshold` with Otsu, `findContours`, `approxPolyDP`, `getPerspectiveTransform`, `warpPerspective`, `matchTemplate`; Keras `Sequential`). Plain Python for game logic.
- Each author presents their module and must explain every line (otherwise the grade drops to 70% or 40% of the team grade). After writing code, explain it to the author in plain words and ask 1–2 check questions.
- Every borrowed code fragment gets a comment with its source URL. Unattributed foreign code = project graded zero.
- Comments in Polish, short, only where the "why" is not obvious.
- Photos and trained models never go into git (only exception: `modele/wzorce.npz`, needed by the hosted app). They live on the shared Google Drive and are copied locally into `dane/` and `modele/` (both in `.gitignore`).
- Docs for the team and the teacher are in Polish. Reply to the user in the language they write in.
