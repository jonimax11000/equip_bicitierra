# CP3 · Setmana 3 — Comparar models

- **Alumnes:** Jonathan David Signes Falcó & Manuel Padilla Pi
- **Curs:** Especialització en IA i Big Data (Curs 2026-2027)
- **Notebook:** `notebooks/02_modelatge_baseline.ipynb`, apartats 3 i 4.

## 1. Model ridge: què és i què aporta la regularització

### Què és ridge
Ridge és una regressió lineal: dona un pes a cada variable, multiplica cada variable pel seu pes i ho suma tot, més una constant. Els pesos (`beta`) s'aprenen només amb entrenament (2022–2024).

Una de les variables més importants és `lag_12`: les vendes del mateix mes de l'any anterior en la mateixa sèrie (canal × línia × regió). Aporta l'estacionalitat. Es calcula amb `groupby` + `shift` per no barrejar sèries; per això 2021 queda fora de l'entrenament.

### Què castiga la regularització
Castiga usar pesos enormes que quadren amb l'entrenament per casualitat, perquè amb ells les prediccions amb dades noves ixen malament. Serveix per a evitar el **sobreajust**.

### El paràmetre `alpha`
`alpha` regula quant es castiguen els pesos grans: com més gran, més tendeixen els pesos a 0. La constant no es castiga. Hem triat `alpha = 100` perquè, dels tres provats (1, 10 i 100), és el que dona menor MAE **en validació (2025)**: 12,05. El test de 2026 no s'ha usat per a triar.

| Model | MAE validació 2025 | WAPE validació 2025 |
| :--- | :--- | :--- |
| ridge_1 | 12,43 | 11,98 % |
| ridge_10 | 12,37 | 11,92 % |
| **ridge_100** | **12,05** | **11,61 %** |

### Escalar i imputar només amb entrenament
- **Per què escalar:** el càstig suma els pesos² de totes les variables. Si `marketing_budget` va en milers d'euros i `planned_discount` en 0,05, els seus pesos tenen mides molt diferents només per les unitats, i el càstig seria injust. En escalar, totes queden en la mateixa unitat (desviacions típiques) i el càstig és igual per a totes.
- **Per què només amb entrenament:** si la mitjana, l'escala o la mediana per a imputar es calcularen amb 2025, el model usaria informació del període que intenta predir, que en la realitat encara no tindríem. Això és **fuga de dades** (*data leakage*): el resultat eixiria millor del que és, però seria trampa.

### Què aporta davant de les referències
Les referències usen una sola dada: `group_mean` (mitjana històrica del grup) i `seasonal_lag12` (el mateix mes de l'any anterior). Ridge combina l'estacionalitat (`lag_12`), la tendència recent (`lag_1`) i el que està planificat (pressupost, descompte, campanya, estoc, preu).

| Model | MAE validació 2025 | WAPE validació 2025 |
| :--- | :--- | :--- |
| group_mean | 18,75 | 18,06 % |
| seasonal_lag12 | 17,40 | 16,77 % |
| Millor baseline pròpia (CP2) | 14,19 | 13,68 % |
| **ridge_100** | **12,05** | **11,61 %** |

En validació 2025, ridge baixa l'error mitjà a **12,05 bicicletes per sèrie i mes**: unes 5 bicicletes menys que `seasonal_lag12` (−30 %) i unes 2 menys que la nostra millor baseline. Si aquesta millora compensa la complexitat es decideix a l'apartat d'elecció del model.
