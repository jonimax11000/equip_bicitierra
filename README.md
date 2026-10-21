# Equip BiciTierra Market — Projecte d'anàlisi i predicció comercial

**Equip:** … · **Membres:** Jonathan David Signes Falcó, … · **Repositori:** [github.com/jonimax11000/equip_bicitierra](https://github.com/jonimax11000/equip_bicitierra)

| Setmana | Dates acordades | Data de revisió o entrega |
| ------- | --------------- | -------------------------- |
| 1       | …               | …                          |
| 2       | …               | …                          |
| 3       | …               | …                          |
| 4       | …               | …                          |
| 5       | …               | …                          |
| 6       | …               | …                          |

## Objectiu

Anticipar `sales_units` mensuals per canal, línia de producte i regió per
planificar estoc, i segmentar clients per orientar accions comercials.
Producte final: EDA, predicció mensual justificada, segmentació
interpretable, dashboard executiu, memòria breu i defensa de 8–10 minuts.

## Estructura del repositori

equip_bicitierra/
README.md
docs/ memòria, decisions i seguiment
data/
originals/ CSV tal com es reben, sense tocar
derived/ taules i sortides pròpies
notebooks/ exploració, modelatge i segmentació
src/ funcions reutilitzables (opcional)
tests/ comprovacions de dades o codi (opcional)
evidencies/ mètriques, prediccions, captures i resultats

## Dependències

- Python 3.10+
- pandas, numpy
- jupyter / notebook
- matplotlib, seaborn
- (afegir les que useu)

## Ordre d'execució

1. `notebooks/01_EDA_equipo.ipynb` (Setmana 1)
2. `notebooks/02_preparacio_baseline.ipynb` (Setmana 2)
3. (Setmana 3 en endavant)

## Rutes de dades

Els notebooks llegeixen els CSV des de `../data/originals/` respecte de la
carpeta del notebook. Si l'entrega exigix `../dades/`, la ruta equivalent
es documenta ací i s'adapta al notebook. No s'usen rutes absolutes locals.

## Limitacions conegudes

- Dades sintètiques per a docència.
- No hi ha clau transaccional per unir clients i vendes fila a fila.
- `sales_units` està limitada per `stock_units` (censura per estoc).
- Nul ≠ zero: no s'ha d'imputar un zero on falta dada.
- La prova de 2026 no s'usa per orientar decisions de model.

## Estat del projecte

- [x] S1 · CP1 — EDA i pregunta de negoci
- [ ] S2 · CP2 — Preparació i referències
- [ ] S3 — Entrenament i comparació
- [ ] S4 · CP3 — Segmentació i perfils
- [ ] S5 — Prova final i previsió de juliol
- [ ] S6 · CP4 — Dashboard, memòria i defensa
