# Equip BiciTierra Market — Projecte d'anàlisi i predicció comercial

**Equip:** BiciTierra Market · **Membres:** Jonathan David Signes Falcó, Manuel Padilla Pi · **Repositori:** [github.com/jonimax11000/equip_bicitierra](https://github.com/jonimax11000/equip_bicitierra)

| Setmana | Dates acordades | Data de revisió o entrega |
| ------- | --------------- | --------------------------|
| 1       | Curs 2026-2027  | CP1 completat             |
| 2       | Curs 2026-2027  | CP2 completat             |
| 3       | Curs 2026-2027  | Pendent                   |
| 4       | Curs 2026-2027  | Pendent                   |
| 5       | Curs 2026-2027  | Pendent                   |
| 6       | Curs 2026-2027  | Pendent                   |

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
- pandas, numpy
- jupyter / ipykernel / ipython
- matplotlib, seaborn

## Ordre d'execució

1. `notebooks/01_EDA_equipo.ipynb` (Setmana 1 · CP1)
2. `notebooks/02_preparacio_baseline.ipynb` (Setmana 2 · CP2 - Dades i Baselines)
3. `notebooks/prova_visualitzacio.ipynb` (Setmana 2 · Diagnòstic visual complet de baselines)
4. `notebooks/02_modelatge_baseline.ipynb` (Setmana 3 · Modelatge ML regularitzat)
5. `notebooks/03_segmentacio.ipynb` (Setmana 4 · CP3 · Segmentació K-Means)
6. `notebooks/02_modelatge_baseline.ipynb` (Setmana 5 · Prova final 2026)
7. Dashboard Power BI & memòria (Setmana 6 · CP4)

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

- [x] S1 · CP1 — EDA i pregunta de negoci (`docs/CP1.md`, `notebooks/01_EDA_equipo.ipynb`)
- [x] S2 · CP2 — Preparació, baselines i visualització (`docs/CP2.md`, `notebooks/02_preparacio_baseline.ipynb`, `notebooks/prova_visualitzacio.ipynb`)
- [ ] S3 — Entrenament i comparació
- [ ] S4 · CP3 — Segmentació i perfils
- [ ] S5 — Prova final i previsió de juliol
- [ ] S6 · CP4 — Dashboard, memòria i defensa
