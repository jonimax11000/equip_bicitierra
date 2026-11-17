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

### Dos perfils i la seua acció comercial: VIPs i Ocasionals

- **VIPs Recurrents d'Alt Valor:** són el 31,8% dels clients i el 66,4% de la facturació. Gasten 2.880 € l'any, fan 8,45 comandes i van comprar fa 38 dies de mitjana.
- **Ocasionals Estables de Tiquet Mitjà:** són el 40,4% dels clients i el 20,4% de la facturació. Gasten 698 € l'any, fan 3,63 comandes i van comprar fa 52 dies de mitjana.
- **Què tenen en comú:** l'edat (44 i 43 anys), l'antiguitat (61 i 62 mesos) i unes devolucions baixes. Es diferencien en el volum: despesa, tiquet mitjà (391 € davant de 200 €) i comandes l'any.

**Acció per als VIPs.** Fidelitzar-los amb un programa de club amb revisió anual gratuïta i novetats elèctriques abans que ningú. KPI: retenció per damunt del 92% anual.

**Acció per als Ocasionals.** Apujar-los la freqüència amb correus periòdics, venda creuada d'accessoris i descompte creixent a partir de la quarta comanda. KPI: passar de 3,6 a 4,5 comandes l'any.

**Què hauria de comprovar l'empresa abans d'aplicar-ho.** Provar l'acció en un grup xicotet i veure si mou el KPI. A més, hi ha clients a la frontera entre perfils: la segmentació no és l'única possible.

## 5. Proves i resultats

- **Test 2026 (una sola avaluació, model congelat):** MAE 16.14, WAPE 13.53%, R² 0.834 (validació: 12.05, 11.61%, 0.875). Millor que `seasonal_lag12` (21.24) i `group_mean` (26.93).
- **Explicabilitat:** SHAP destaca `stock_units`, `lag_1` i `lag_12`; LIME té fidelitat local moderada (~0.46). Són lectures del model, no causals.
- **Previsió de juliol:** 2.398 bicis de vendes previstes (demanda 2.438 vs estoc 2.951). Tres sèries per damunt del 100% d'estoc (`store|mountain|metro` amb confiança mitjana-alta) i un sobrestoc clar (`ecommerce|electric|metro`). Detall i confiança a `notebooks/05_*`.

### Anàlisi de dos casos d'error en la prova de 2026

En la prova de gener–juny de 2026 el model `ridge_100` té un MAE de 16,14 bicicletes i un WAPE de 13,53%, pitjor que en la validació de 2025 (MAE 12,05 i WAPE 11,61%). Hem mirat dos dels deu pitjors errors (`s5_avaluacio_test_2026.csv`, ordenat per `abs_error`).

**Cas 1 · ecommerce | urban | metro, abril de 2026 (error de 98 unitats).** Es van vendre 328 bicicletes i el model en va predir 230. L'estoc era de 356 i `stockout` és 0, però les vendes van arribar al 92% de l'estoc: no hi ha rotura, però quasi. Aquest mes hi havia campanya de primavera. `lag_1` (març) era 230 i `lag_12` (abril de 2025) era 234, així que els dos retards apuntaven a unes 230 bicicletes i la realitat va ser un 43% més alta. La predicció (229,9) va quedar pràcticament igual que `lag_1`. Un salt d'aquest tamany no es podia veure amb la informació que tenia el model abans del mes.

**Cas 2 · ecommerce | mountain | metro, febrer de 2026 (error de 43 unitats).** Es van vendre 158 bicicletes i el model en va predir 115. L'estoc era de 161 i `stockout` és 0: les vendes es van quedar a 3 unitats de l'estoc, sense arribar a la rotura. No hi havia campanya. `lag_1` (gener) era 107 i `lag_12` (febrer de 2025) era 127, tots dos per davall de les 158 vendes reals. El model va predir 115, entre els dos retards, i la demanda va pujar per damunt d'ambdós.

**Què tenen en comú.** `metro` i `urban` es repeteixen en els deu pitjors errors: 7 dels 10 són de `metro` i 7 de `urban`, quan cadascun representa un terç de les files. L'error mitjà de `metro` és 21,7 unitats, davant de 13,6 de `coast` i 13,1 de `inland`. En els dos casos `stockout` és 0, així que l'estoc no va limitar les vendes: la demanda va ser realment alta i el model es va quedar curt. També en els dos casos la predicció queda per davall de les vendes i prop dels retards (230 i 234 en abril; 107 i 127 en febrer), com si el model seguira el que havia passat abans i no captara la pujada del mes.

**Límit.** El model aprén relacions entre variables, no causes, i les dades són sintètiques; per això no podem afirmar que la campanya de primavera ni un estoc ajustat siguen la raó real d'aquests errors, només que són coherents amb el que veiem.

### Recomanacions per a juliol de 2026

La previsió de juliol (18 sèries) és una previsió i no un resultat: no hi ha venda real de juliol i no podem calcular cap mètrica per a eixe mes. Les dues recomanacions es basen en la previsió de `s5_previsio_juliol_2026.csv` i en els errors que hem vist en la validació de 2025 i en la prova de 2026.

**Recomanació d'estoc.** Hi ha 3 sèries amb ruptura segura (demanda per damunt de l'estoc) i 3 en alerta crítica. Proposem actuar primer sobre dues:
- `store | electric | inland`: 45 unitats d'estoc davant d'una demanda prevista de 57,2. Cal moure estoc d'una altra regió cap a eixa botiga abans de juliol.
- `ecommerce | mountain | inland`: 117 d'estoc davant de 108,3 de demanda (92,6%). Com és el canal en línia, no una botiga, caldria reforçar l'estoc disponible per a la venda en línia d'eixa regió des d'una altra regió.

Els moviments d'estoc han de ser de la mateixa línia de producte, perquè una falta de muntanya no es cobreix amb bicicletes urbanes. Segons el marge (estoc menys demanda prevista):
- `store | electric | inland` (falten uns 12): moure estoc elèctric de `ecommerce | electric | metro`, que té uns 75 de marge.
- `store | mountain | metro` (falten uns 26): moure estoc de muntanya de `ecommerce | mountain | metro` o `ecommerce | mountain | coast`, amb uns 52 i 51 de marge.
- `store | urban | inland` (falta 1,5): cobrir-ho amb `store | urban | coast`, que té uns 65 de marge.
- Les sèries `ecommerce` d'`inland` en alerta (`mountain` i `urban`) tenen poc marge: reforçar-les amb les de `coast` i `metro` de la mateixa línia.

Abans de moure res, l'empresa hauria de comprovar que es pot traslladar estoc entre el canal en línia i la botiga, i quant costa i quant tarda.

Proposem també avisar abans: en comptes d'esperar al 90% de tensió, posar l'alerta a partir del 85%. El motiu és que el model fa un error mitjà d'unes 16 bicicletes (WAPE del 13,5%) i en la prova de 2026 es va quedar curt de mitjana en 14 unitats; amb eixe marge, una sèrie al 90% pot acabar en ruptura. Amb el 85% entrarien quatre sèries més: `store | mountain | inland` (85,7%), `store | electric | metro` (86,4%), `ecommerce | electric | coast` (87,5%) i `ecommerce | electric | inland` (88,0%). **Confiança: mitjana.** Les sèries en ruptura segura (per exemple, 127% en `store | electric | inland`) són fiables encara que el model s'equivoque; les que estan prop del 90–100% depenen de l'error del model.

**Recomanació de campanya.** En la prova de 2026 l'error amb campanya de primavera va ser de 26,1 unitats, quasi el doble que sense campanya (14,7), i el model va predir per davall de les vendes reals (+26,1 de mitjana amb campanya i +12,6 sense). En la validació de 2025, les 10 files amb campanya d'estiu també es van quedar curtes (+10,6 de mitjana). En juliol hi ha campanya d'estiu en 16 de les 18 sèries. Proposem dues accions:
- **Prudència amb la previsió:** en les sèries amb campanya, tractar la previsió com un mínim i no com una xifra segura, i baixar l'alerta d'estoc fins al 80% durant l'estiu si no es fa res més.
- **Registrar l'efecte de la campanya:** anotar les vendes extra de cada campanya perquè el model puga aprendre quant empenta de debò. Ara només sap que hi ha campanya, no quant.

**Confiança: mitjana-baixa en els mesos amb campanya**, perquè l'error es quasi duplica. A més, la prova de 2026 va de gener a juny i no té cap mes d'estiu, així que no podem comprovar com de bo és el model en juliol. El model sí ha vist estius en l'entrenament (2022–2024) i en la validació de 2025, però la tendència a quedar-se curt en campanya fa pensar que també ho farà en juliol. Això és una sospita basada en pocs casos, no una prova. Com en tot aquest projecte, les dades són sintètiques i les relacions que aprén el model no són causes.

## 6. Límits i millores

- **Límits:** dades sintètiques; no hi ha clau per unir clients i vendes; l'estoc censura les vendes (venda ≠ demanda); el model no capta del tot el nivell més alt de 2026 ni la campanya; SHAP i LIME no demostren causalitat; no hi ha vendes reals de juliol per validar.
- Quasi totes les sèries tenen campanya (16 de 18), així que no podem separar-ne l'efecte.
- Amb només 18 sèries, les tendències (ruptures a `store`, alertes a `inland`) són pistes i no proves.
- La segmentació no és única i la silueta és moderada (0,247).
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
