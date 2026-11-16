# Memòria final — BiciTierra Market

## 1. Resum executiu

BiciTierra Market vol planificar l'estoc i orientar les campanyes. Hem construït (a) una previsió mensual de `sales_units` per canal, línia de producte i regió, i (b) una segmentació de 2.000 clients amb accions per perfil.

- **Predicció:** el model `Ridge(alpha=100)` redueix l'error en test 2026 un 24% respecte al mateix mes de l'any anterior i un 40% respecte a la mitjana històrica (MAE 16.14, WAPE 13.53%).
- **Segmentació:** 4 perfils (VIPs recurrents, ocasionals estables, freqüents amb alta devolució, inactius). Els VIPs són el 31.9% dels clients i generen el 66.4% de la facturació.
- **Valor:** una previsió orientativa per a juliol amb alertes d'estoc i un pla comercial per perfil. És orientativa: l'error típic és de ±16 bicis per sèrie i mes.

## 2. Dades i flux de treball

- **Fonts (sintètiques):** `sales_history.csv` (1.188 files, 18 sèries mensuals, gener 2021–juny 2026), `customers.csv` (2.000 clients) i `sales_forecast_input.csv` (18 combinacions de juliol 2026).
- **Qualitat:** nuls tractats sense imputar zeros sense motiu (nul ≠ zero); `annual_spend` recuperat com `avg_order_value × orders`; ruptures d'estoc detectades (`stockout`), que censuren les vendes.
- **Transformacions:** retards `lag_1` i `lag_12` calculats dins de cada sèrie, estacionalitat harmònica, *one-hot* de categòriques, imputació i escalat apresos només amb entrenament.
- **Eines:** Python, pandas, scikit-learn, SHAP i LIME; evidències a `evidencies/` i taules a `data/derived/`.

## 3. Predicció

- **Objectiu:** `sales_units` mensual. **Predictors admesos:** només informació coneguda abans del mes (pressupost, descompte planificat, estoc inicial, preu, campanya, retards). Exclosos: ingressos, sessions web, despesa i descompte reals, estoc final i `stockout` (fuga de dades; vegeu `s2_grafic12_fuga_dades_stockout.png`).
- **Particions:** entrenament 2022–2024, validació 2025, test reservat gener–juny 2026 (108 files), previsió juliol 2026.
- **Mètriques:** MAE (unitats) i WAPE (%).
- **Models:** referències (`group_mean`, `seasonal_lag12`, baseline amb tendència i límit d'estoc), 182 models globals i 12 segmentats amb 9 famílies i 5 subconjunts de variables.
- **Elecció:** `ridge_100` (validació: MAE 12.05, WAPE 11.61%). Els models lineals regularitzats superen els arbres perquè la relació amb `lag_1` i `lag_12` és contínua i additiva. El Ridge segmentat per producte era millor en validació (MAE 11.36) però no en test (16.36 contra 16.14), de manera que l'elecció del global es va mantenir.

## 4. Segmentació

- **Variables:** RFM i comportament (recència, freqüència, despesa anual, devolucions); excloses les identificacions i la data de tall. `annual_spend` i `avg_order_value` no es posen junts per no comptar dues vegades el factor econòmic.
- **Tècnica:** K-Means amb `StandardScaler`, k=4 (colze d'inèrcia, silueta 0.247). Estabilitat amb 5 llavors (ARI > 0.99). DBSCAN es va provar com a contrast.
- **Perfils i accions:**
  - **VIPs recurrents** (31.9% clients, 66.4% facturació) → programa Club VIP.
  - **Ocasionals estables** (40.4%, 20.4%) → venda creuada d'accessoris.
  - **Freqüents amb alta devolució** (16.0%, 7.9%; 30% de devolucions) → guia de talles i assessoria pre-venda.
  - **Inactius** (11.8%, 5.3%; ~248 dies sense comprar) → campanya de recuperació amb revisió gratuïta.
- **Lectura honesta:** la silueta és modesta; els perfils són orientatius, no fronteres netes.

## 5. Proves i resultats

- **Test 2026 (una sola avaluació, model congelat):** MAE 16.14, WAPE 13.53%, R² 0.834 (validació: 12.05, 11.61%, 0.875). Millor que `seasonal_lag12` (21.24) i `group_mean` (26.93).
- **Errors:** infrapredicció sistemàtica (biaix real − predicció +14.3; 83% de files per sota del real), sobretot a abril i maig (campanya `spring`: MAE 26.1 contra 14.7 sense campanya).
- **Explicabilitat:** SHAP destaca `stock_units`, `lag_1` i `lag_12`; LIME té fidelitat local moderada (~0.46). Són lectures del model, no causals.
- **Previsió de juliol:** 2.398 bicis de vendes previstes (demanda 2.438 vs estoc 2.951). Tres sèries per damunt del 100% d'estoc (`store|mountain|metro` amb confiança mitjana-alta) i un sobrestoc clar (`ecommerce|electric|metro`). Detall i confiança a `notebooks/05_*`.
- **Dashboard:** pendent (S6).

## 6. Límits i millores

- **Límits:** dades sintètiques; no hi ha clau per unir clients i vendes; l'estoc censura les vendes (venda ≠ demanda); el model no capta del tot el nivell més alt de 2026 ni la campanya; SHAP i LIME no demostren causalitat; no hi ha vendes reals de juliol per validar.
- **Millores:** reentrenar amb 2025–2026 i afegir terme de tendència; modelar la demanda no censurada; interval de predicció; validar els perfils amb dades de transaccions reals.

## 7. Repartiment del treball

- Aportació de cada membre: …
- Decisions compartides: …
- Dificultats resoltes: …

## Autoavaluació de l'equip

- Qui ha assumit cada part (anàlisi, dades, modelatge, segmentació, visualització, documentació): …
- Millor decisió i evidència que la sustenta: …
- Problema més costós i com s'ha resolt: …
- Què canviaríeu si tornàreu a començar: …
- Nivell d'autonomia i suport necessari: …
- Cada membre: una aportació concreta i un aspecte a reforçar: …
