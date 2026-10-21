# CP2 · Setmana 2 — Fitxa de tancament

- **Equip:** …
- **Data:** …
- **Objectiu de la setmana:** preparació reproduïble i primera referència
  per comparar models.

## 1. Decisions de qualitat

| Problema | Camp | Decisió (conservar/corregir/imputar/excloure) | Motiu | Evidència |
| -------- | ---- | ---------------------------------------------- | ----- | ---------- |
| …       | …   | …                                             | …    | …         |

## 2. Cobertura i retards

- Sèries: 18 (canal × línia × regió).
- Ordre: `channel, product_line, region, month`.
- Cobertura comprovada abans de `lag_1` i `lag_12`: sí/no.
- Nuls esperats per `lag_12` a l'inici de cada sèrie: …
- Nuls esperats per `lag_1` a l'inici de cada sèrie: …

## 3. Particions

| Partició         | Inici   | Fi      | N files | N sèries | Notes                              |
| ----------------- | ------- | ------- | ------- | --------- | ---------------------------------- |
| Entrenament       | 2022-01 | 2024-12 | …      | 18        | amb `lag_12` efectiu des de 2022 |
| Validació        | 2025-01 | 2025-12 | …      | 18        | …                                 |
| Prova (reservada) | 2026-01 | 2026-06 | …      | 18        | no s'avalua en S2                  |

Fitxer: `data/derived/particions.csv`.

## 4. Predictors admesos i exclosos

| Variable            | Disponible abans del mes    | Ús      | Motiu                      |
| ------------------- | --------------------------- | -------- | -------------------------- |
| month               | sí                         | admesa   | calendari                  |
| channel             | sí                         | admesa   | segment comercial          |
| product_line        | sí                         | admesa   | segment comercial          |
| region              | sí                         | admesa   | segment comercial          |
| stock_units         | sí                         | admesa   | disponibilitat inicial     |
| marketing_budget    | sí                         | admesa   | pressupost aprovat         |
| planned_discount    | sí                         | admesa   | descompte previst          |
| list_price          | sí                         | admesa   | tarifa                     |
| campaign            | sí                         | admesa   | pla simulat                |
| days_in_month       | sí                         | admesa   | calendari                  |
| lag_1               | sí (mes anterior observat) | admesa   | retard permès             |
| lag_12              | sí (any anterior observat) | admesa   | retard permès             |
| marketing_spend     | no (tancament)              | exclosa  | informació posterior      |
| avg_discount        | no (tancament)              | exclosa  | informació posterior      |
| website_sessions    | no (tancament)              | exclosa  | contemporània al resultat |
| revenue             | no (tancament)              | exclosa  | derivada del resultat      |
| closing_stock_units | no (tancament)              | exclosa  | derivada del resultat      |
| stockout            | no (tancament)              | exclosa  | informació posterior      |
| sales_units         | —                          | objectiu | no predictora              |

Justificació reforçada: `revenue` i `website_sessions` són del mateix mes i
només es coneixen al tancament; usar-los com a predictors anticipats
falsejaria la validació.

Fitxer: `data/derived/predictors_admesos.csv`.

## 5. Referències en validació 2025

| Referència                               | Definició | MAE (unitats) | WAPE (%) | n  |
| ----------------------------------------- | ---------- | ------------- | -------- | -- |
| Mitjana històrica de grup (només train) | …         | …            | …       | … |
| Mateix mes de l'any anterior (`lag_12`) | …         | …            | …       | … |

- Regla de respostes per a grups buits (mitjana de grup): …
- WAPE = Σ\|y−ŷ\| / Σ\|y\|.

Fitxer: `data/derived/baseline_resultats.csv`.

## 6. Lectura de negoci de l'error

- MAE de … unitats implica …
- WAPE de … % implica …
- Implicació per a estoc i planificació: …

## 7. Exemple de fuga o mala imputació

- Cas reproduït: …
- Resultat amb fuga: MAE …, WAPE …
- Resultat sense fuga: MAE …, WAPE …
- Conclusió: es descarta perquè …

## 8. Decisió provisional

Baseline a batre en S3: …

## 9. Bloquejos i següent pas

- **Bloqueig:** …
- **Següent pas:** S3, entrenament i comparació (apartats 3–4 del Notebook 02).

## Adjunts

- `notebooks/02_preparacio_baseline.ipynb`
- `evidencies/s2_*`
