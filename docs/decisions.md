# Registre de decisions (ADR simplificat)

Una entrada per decisió rellevant. No substitueix el registre setmanal:
l'explica.

---

## D1 · Data: … · Àmbit: dades / abast

- **Context:** …
- **Decisió:** …
- **Alternatives considerades:** …
- **Motiu:** …
- **Conseqüències:** …
- **Evidència:** …

---

## D2 · Data: … · Àmbit: partició temporal

- **Context:** …
- **Decisió:** entrenament 2022–2024, validació 2025, prova 2026 reservada.
- **Alternatives considerades:** partició aleatòria (descartada per fuga temporal).
- **Motiu:** respectar el tall temporal indicat al curs.
- **Conseqüències:** …
- **Evidència:** `data/derived/particions.csv`.

---

## D3 · Data: … · Àmbit: predictors

- **Context:** …
- **Decisió:** excloure `revenue`, `website_sessions`, `marketing_spend`,
  `avg_discount`, `closing_stock_units`, `stockout` del mateix mes.
- **Alternatives considerades:** incloure'ls (descartat: informació posterior).
- **Motiu:** només es coneixen al tancament.
- **Conseqüències:** …
- **Evidència:** exemple de fuga a `evidencies/s2_*`.

---

## D4 · Data: … · Àmbit: imputació

- **Context:** …
- **Decisió:** imputar només amb estadístics d'entrenament.
- **Alternatives considerades:** imputar amb tota la mostra (descartat: fuga).
- **Motiu:** evitar filtrar informació de validació.
- **Conseqüències:** …
- **Evidència:** …

---

## D5 · Data: … · Àmbit: baseline

- **Context:** …
- **Decisió:** baseline = `lag_12` per sèrie; alternativa = mitjana de grup (train).
- **Alternatives considerades:** mitjana global; mitjana de grup sense estacionalitat.
- **Motiu:** …
- **Conseqüències:** …
- **Evidència:** `data/derived/baseline_resultats.csv`.
