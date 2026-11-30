# Науковий звіт G2, компактна редакція

Точка зупинки **REVIEW_STOP_G2_SR_FINAL_ACCEPTANCE_READY** (остаточне редакційне закриття FA03; раніше REVIEW_STOP_G2_SR_FINAL_PACKAGE_READY і REVIEW_STOP_G2_COMPACT_REPORT_V1). Звіт охоплює 48 прийнятих розрахункових станів S0–S11. Усі матеріали для складання PDF містяться в цьому каталозі.

## Складання звіту

Потрібні XeLaTeX, сумісна з Biber версія biblatex, українські шаблони переносу та шрифти STIX Two Text і STIX Two Math (файли `STIXTwoText-*.otf`, `STIXTwoMath-Regular.otf`; пакет `stix2-otf`), а також Libertinus Mono для моноширинного тексту. З кореня цього каталогу виконайте:

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Build-Report.ps1
~~~

Скрипт виконує один прохід XeLaTeX, Biber і два заключні проходи XeLaTeX. Результат зберігається у `build/main.pdf`. Готові векторні рисунки (`figures/`) і таблиця S0–S11 (`data/`) входять до джерел, тому для складання звіту не потрібні MATLAB, Python чи середовище чисельного моделювання.

## Рисунки (FA02B)

Рисунки 1, 3–6 і 8–16 є окремими документами XeLaTeX + pgfplots у `scripts/figures/src/`. Вони використовують спільний стиль `scripts/figures/fa02b_style.tex` (шрифти звіту, палітра архітектур, розмітка панелей) і компілюються в остаточній ширині, тому розміри шрифтів у PDF є фактичними розмірами у звіті. Рисунки 2 і 7 є TikZ-файлами у `figures/` і компілюються разом зі звітом.

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\figures\Build-Figures.ps1             # усі рисунки
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\figures\Build-Figures.ps1 -Name sif_S11
~~~

`Build-Figures.ps1` читає лише таблиці в `scripts/figures/data/` і копіює PDF у `figures/`. Таблиці відтворюють зі збережених даних за закріпленими комітами:

| Скрипт | Рисунки | Джерело |
| --- | --- | --- |
| `fa02b_path_data.py` | 12–16 | історії S0–S11 (PR #84 `94b0f554`, PR #82 `a1c04b1d`, PR #75 `5d794e12`, PR #73 `00feb4c8`) через `git show` |
| `fa02b_json_data.py` | 6, 8, 10, 11 | JSON- і CSV-записи PR #72 `923ef406` через `git show` |
| `fa02b_komir_lineart.py` | 4 | оригінальний PDF рис. 4 (`9c3c58f0`), лише вилучення текстових об’єктів |
| `fa02b_matlab_data.m` | 5, 9 | збережені сітки A1/LP1 і збережені переміщення M4.B у клоні виконання; розв’язки та генерація сіток не виконуються |

Python-скрипти запускають як `python -P <скрипт>` у клоні репозиторію (потрібні NumPy, для рис. 4 і контрольних скриптів — PyMuPDF). `fa02b_provenance.py` формує `evidence/FA02B_FIGURE_PROVENANCE.csv` і `evidence/FA02B_FIGURE_CHECKS.json`; `fa02b_contact_sheet.py` — порівняльний аркуш `evidence/FA02B_CONTACT_SHEET.pdf`. Опис змін, перевірок і обмежень наведено в `evidence/FA02B_FIGURE_AUDIT.md`; оригінальні рисунки збережено в `evidence/fa02b_originals/`.

Опційний `scripts/prepare-path-figures.py` (попередня редакція) відтворює таблицю `data/paths_S0_S11.csv`; для нього потрібні NumPy і Matplotlib.

У `VERIFICATION_UA.md` наведено перевірені версії джерел, походження рисунків і результати перевірки PDF.
