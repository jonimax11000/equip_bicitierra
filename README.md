# Equip BiciTierra Market — Projecte d'anàlisi i predicció comercial

**Equip:** BiciTierra Market · **Membres:** Jonathan David Signes Falcó, Manuel Padilla Pi · **Repositori:** [github.com/jonimax11000/equip_bicitierra](https://github.com/jonimax11000/equip_bicitierra)

| Setmana | Dates acordades | Data de revisió o entrega |
| ------- | --------------- | --------------------------|
| 1       | Curs 2026-2027  | CP1 completat             |
| 2       | Curs 2026-2027  | CP2 completat             |
| 3       | Curs 2026-2027  | Completada (model canònic: `Ridge(alpha=200)` [`S5_top_correlacio`]) |
| 4       | Curs 2026-2027  | CP3 completat (K-Means, k=4) |
| 5       | Curs 2026-2027  | Completada (test 2026 i previsió de juliol) |
| 6       | Curs 2026-2027  | En curs (CP4: dashboard fet; memòria a mitges; defensa pendent) |

## Objectiu

Anticipar `sales_units` mensuals per canal, línia de producte i regió per
planificar estoc, i segmentar clients per orientar accions comercials.
Producte final: EDA, predicció mensual justificada, segmentació
interpretable, dashboard executiu, memòria breu i defensa de 8–10 minuts.

## Estructura del repositori

```
equip_bicitierra/
├── README.md
├── docs/           # memòria, decisions i seguiment
├── data/
│   ├── originals/  # CSV tal com es reben, sense tocar
│   └── derived/    # taules i sortides pròpies
├── notebooks/      # exploració, modelatge i segmentació
├── src/            # funcions reutilitzables (opcional)
├── tests/          # comprovacions de dades o codi (opcional)
└── evidencies/     # mètriques, prediccions, captures i gràfics
```

## Dependències

- Python 3.10+ (entorn a `.equip_biciterra_venv`)
- pandas, numpy, matplotlib, seaborn
- scikit-learn (S3–S5), shap i lime (S5, explicabilitat)
- jupyter / ipykernel / ipython

## Ordre d'execució

Notebooks **principals** (els que sostenen els resultats):

1. `notebooks/01_EDA_equipo.ipynb` (S1 · CP1 · EDA)
2. `notebooks/02_preparacio_baseline.ipynb` (S2 · CP2 · particions i baselines)
3. `notebooks/prova_visualitzacio.ipynb` (S2 · diagnòstic visual de baselines)
4. `notebooks/02_modelatge_baseline.ipynb` (S3 · Ridge amb NumPy)
5. `notebooks/03_modelatge_sklearn.ipynb` (S3 · 187 models globals + 14 segmentats amb split 80/20 estratificat)
6. `notebooks/03_visualitzacio_models.ipynb` (S3 · gràfics d'evidència)
7. `notebooks/04_segmentacio_clients.ipynb` (S4 · CP3 · K-Means)
8. `notebooks/04_visualitzacio_clusters.ipynb` (S4 · gràfics de segments)
9. `notebooks/05_prova_final_i_previsio.ipynb` (S5 · test 2026, SHAP/LIME i juliol)
10. `notebooks/05_visualitzacio_xai_i_previsio.ipynb` (S5 · gràfics d'evidència)
11. Dashboard Power BI (S6 · CP4): `evidencies/BiciTierra_Informe.pbix`, amb les captures a `evidencies/` i les taules de dades a `data/derived/`
12. Memòria final: `docs/memoria.md`

Notebooks de **suport** (plantilles o versions anteriors, no cal executar-los per reproduir): `01_eda.ipynb`, `setmana1.ipynb`, `03_segmentacio.ipynb`.

Els gràfics per a la defensa estan indicats a `evidencies/_index.md`.

## Rutes de dades

Els notebooks llegeixen els CSV des de `../data/originals/` respecte de la
carpeta del notebook. Si l'entrega exigix `../dades/`, la ruta equivalent
es documenta ací i s'adapta al notebook. No s'usen rutes absolutes locals.

## Limitacions conegudes

- Dades sintètiques per a docència.
- No hi ha clau transaccional per unir clients i vendes fila a fila.
- `sales_units` està limitada per `stock_units` (censura per estoc).
- Nul ≠ zero: no s'ha d'imputar un zero on falta dada sense motiu de negoci.
- La prova de 2026 no s'usa per orientar decisions de model fins a la Setmana 5.

## Estat del projecte

- [x] S1 · CP1 — EDA i pregunta de negoci (`docs/CP1.md`)
- [x] S2 · CP2 — Preparació, baselines i visualització (`docs/CP2.md`)
- [x] S3 — Entrenament i comparació de models (`docs/CP3.md`)
- [x] S4 · CP3 — Segmentació i perfils (`docs/CP3.md`)
- [x] S5 — Prova final 2026 i previsió de juliol (`docs/decisions.md`, D11 i D12)
- [ ] S6 · CP4 — Dashboard, memòria i defensa (dashboard fet, memòria actualitzada, defensa pendent)

## Conclusions principals

- `Ridge (alpha=200)` sobre `S5_top_correlacio` bat les referències en Test 20% aleatori estratificat (`MAE 9,711`, `WAPE 10,005%`, `RMSE 13,173`) i en Prova 2026 (`MAE 14,403`, `WAPE 12,079%`, `R² 0,857`).
- En 2026 el model manté una infrapredicció moderada (biaix `+11,45` bicis), concentrada sobretot en la campanya `spring` (abril i maig).
- Per a juliol 2026 es reentrena el mateix pipeline sobre tot `2022–2026` (`972` files), preveient `2.467` bicicletes censades (4 ruptures i 5 alertes crítiques).
- Els 4 segments de clients (K-Means) tenen una separació modesta (silueta `0,247`), però estable (`ARI > 0,99`).
