# Memòria final — BiciTierra Market

## 1. Resum executiu

BiciTierra Market vol planificar l'estoc i orientar les campanyes. Hem construït (a) una previsió mensual de `sales_units` per canal, línia de producte i regió, i (b) una segmentació de 2.000 clients amb accions per perfil.

- **Predicció:** el model seleccionat **`Ridge (alpha=200)` sobre `S5_top_correlacio`** obté un MAE de **9,711** (WAPE **10,005%**) en el Test 20% aleatori estratificat (`2022–2025`), i redueix l'error en la prova reservada de **2026** un **32,2%** respecte al mateix mes de l'any anterior i un **44,2%** respecte a la mitjana històrica (**MAE 14,403**, **WAPE 12,079%**, **$R^2 = 0,857$**).
- **Segmentació:** 4 perfils (VIPs recurrents, ocasionals estables, freqüents amb alta devolució, inactius). Els VIPs són el 31,9% dels clients i generen el 66,4% de la facturació.
- **Valor:** una previsió orientativa per a juliol de **2.467** bicicletes censades (reentrenant amb tot `2022–2026`), alertes d'estoc i un pla comercial per perfil. És orientativa: l'error típic en prova 2026 és de ±14,4 bicis per sèrie i mes.

## 2. Dades i flux de treball

- **Fonts (sintètiques):** `sales_history.csv` (1.188 files, 18 sèries mensuals, gener 2021–juny 2026), `customers.csv` (2.000 clients) i `sales_forecast_input.csv` (18 combinacions de juliol 2026).
- **Qualitat:** nuls tractats sense imputar zeros sense motiu (nul ≠ zero); `annual_spend` recuperat com `avg_order_value × orders`; ruptures d'estoc detectades (`stockout`), que censuren les vendes.
- **Transformacions:** retards `lag_1` i `lag_12` calculats dins de cada sèrie, estacionalitat harmònica, *one-hot* de categòriques, imputació i escalat apresos només amb entrenament.
- **Eines:** Python, pandas, scikit-learn, SHAP i LIME; evidències a `evidencies/` i taules a `data/derived/`.

## 3. Predicció

- **Objectiu:** `sales_units` mensual. **Predictors admesos:** només informació coneguda abans del mes (pressupost, descompte planificat, estoc inicial, preu, campanya, retards). Exclosos: ingressos, sessions web, despesa i descompte reals, estoc final i `stockout` (fuga de dades; vegeu `s2_grafic12_fuga_dades_stockout.png`).
- **Particions:** S1–S2 mantenen la partició temporal inicial com a registre històric (CP2); a partir de S3, seguint la indicació del professorat, el bloc `2022–2025` (864 files) es divideix amb `train_test_split(test_size=0.2, random_state=42, stratify=pool['serie'])` (**691 files Train / 173 files Test 20%**), reservant gener–juny 2026 (108 files) com a prova final. Per a juliol 2026 es reentrena amb tot `2022–2026` (972 files).
- **Mètriques:** MAE (unitats), WAPE (%) i RMSE per a desempats.
- **Models:** referències (`group_mean`, `seasonal_lag12`), **187 models globals** i **14 segmentats** amb 9 famílies i 5 subconjunts de variables (`S1`–`S5`).
- **Elecció:** aplicant la regla de selecció lineal interpretable (`MAE <= min_MAE + 0,10` respecte al mínim nominal de `Poly Grau 2 + Ridge(100)` [9,686], triant el de menor RMSE), s'escull **`Ridge (alpha=200)` sobre `S5_top_correlacio`** (Test 20%: **MAE 9,711**, **WAPE 10,005%**, **RMSE 13,173**, **$R^2 = 0,916$**). El Ridge segmentat per producte (`alpha=50`, `S3`) aconsegueix MAE 9,552, però el *bootstrap* (IC95% `[-0,53, +0,96]`) mostra que no millora de forma estadísticament significativa i mantenim el model únic per parsimònia.
- **Transparència sobre el test 2026:** la selecció de `Ridge (alpha=200)` es va congelar únicament amb les dades fins a 2025 (`s3_model_seleccionat.json`) abans de comprovar-lo sobre `prova_2026` (gener–juny 2026).

## 4. Segmentació

- **Variables:** RFM i comportament (recència, freqüència, despesa anual, devolucions); excloses les identificacions i la data de tall. `annual_spend` i `avg_order_value` no es posen junts per no comptar dues vegades el factor econòmic.
- **Tècnica:** K-Means amb `StandardScaler`, k=4 (colze d'inèrcia, silueta 0,247). Estabilitat amb 5 llavors (ARI > 0,99). DBSCAN es va provar com a contrast.
- **Perfils i accions:**
  - **VIPs recurrents** (31,9% clients, 66,4% facturació) → programa Club VIP.
  - **Ocasionals estables** (40,4%, 20,4%) → venda creuada d'accessoris.
  - **Freqüents amb alta devolució** (16,0%, 7,9%; 30% de devolucions) → guia de talles i assessoria pre-venda.
  - **Inactius** (11,8%, 5,3%; ~248 dies sense comprar) → campanya de recuperació amb revisió gratuïta.
- **Lectura honesta:** la silueta és modesta; els perfils són orientatius, no fronteres netes.

### Dos perfils i la seua acció comercial: VIPs i Ocasionals

- **VIPs Recurrents d'Alt Valor:** són el 31,9% dels clients i el 66,4% de la facturació. Gasten 2.880 € l'any, fan 8,45 comandes i van comprar fa 38 dies de mitjana.
- **Ocasionals Estables de Tiquet Mitjà:** són el 40,4% dels clients i el 20,4% de la facturació. Gasten 698 € l'any, fan 3,63 comandes i van comprar fa 52 dies de mitjana.
- **Què tenen en comú:** l'edat (44 i 43 anys), l'antiguitat (61 i 62 mesos) i unes devolucions baixes. Es diferencien en el volum: despesa, tiquet mitjà (391 € davant de 200 €) i comandes l'any.

**Acció per als VIPs.** Fidelitzar-los amb un programa de club amb revisió anual gratuïta i novetats elèctriques abans que ningú. KPI: retenció per damunt del 92% anual.

**Acció per als Ocasionals.** Apujar-los la freqüència amb correus periòdics, venda creuada d'accessoris i descompte creixent a partir de la quarta comanda. KPI: passar de 3,6 a 4,5 comandes l'any.

**Què hauria de comprovar l'empresa abans d'aplicar-ho.** Provar l'acció en un grup xicotet i veure si mou el KPI. A més, hi ha clients a la frontera entre perfils: la segmentació no és l'única possible.

## 5. Proves i resultats

- **Prova 2026 (model congelat `Ridge (alpha=200)` [`S5`]):** **MAE 14,403**, **WAPE 12,079%**, **RMSE 19,963**, **$R^2 = 0,857$** (Test 20%: MAE 9,711, WAPE 10,005%, $R^2 = 0,916$). Redueix l'error un **-32,2%** davant `seasonal_lag12` (**21,241**) i un **-44,2%** davant `group_mean` (**25,790**).
- **Explicabilitat:** SHAP (valor base `102,72`) destaca `stock_units` (`10,523`), `lag_1` (`7,153`) i `lag_12` (`6,620`); LIME obté fidelitat local moderada ($R^2 = 0,660$). Són lectures del model, no causals.
- **Previsió de juliol (model reentrenat `2022–2026`, 972 files):** **2.467 bicis** de vendes previstes censades (demanda estimada **2.513,1** vs estoc **2.951**, ocupació **85,2%**). **4 sèries** en ruptura ($\ge 100\%$ d'estoc: `store|electric|inland` 139,1%, `store|mountain|metro` 126,0%, `store|urban|inland` 101,8%, `store|mountain|coast` 100,1%), **5 en alerta crítica** ($90\text{–}99,9\%$) i `ecommerce|electric|metro` amb el marge més alt (63,5%). Detall a `notebooks/05_prova_final_i_previsio.ipynb` i `notebooks/05_visualitzacio_xai_i_previsio.ipynb`.

### Anàlisi de dos casos d'error en la prova de 2026

En la prova de gener–juny de 2026 el model `Ridge (alpha=200)` té un MAE de **14,403** bicicletes i un WAPE del **12,079%** (biaix mitjà `+11,45` bicis, 71,3% de files per sota del real). Hem revisat dos dels deu pitjors errors (`s5_avaluacio_test_2026.csv`, ordenat per `abs_error`).

**Cas 1 · ecommerce | urban | metro, abril de 2026 (error de 95,9 unitats).** Es van vendre 328 bicicletes i el model en va predir 232,1. L'estoc era de 356 i `stockout` és 0 (92% de l'estoc), amb campanya de primavera (`spring`). `lag_1` (març) era 230 i `lag_12` (abril de 2025) era 234; un salt del +43% respecte a ambdós retards no es podia anticipar només amb dades pre-mes.

**Cas 2 · ecommerce | mountain | metro, febrer de 2026 (error de 38,9 unitats).** Es van vendre 158 bicicletes i el model en va predir 119,1. L'estoc era de 161 (`stockout = 0`), sense campanya. `lag_1` era 107 i `lag_12` era 127: la predicció se situa entre els dos retards mentre la demanda real pujà per damunt.

**Què tenen en comú.** `metro` i `urban` dominen el Top 10 d'errors: 7 dels 10 són de `metro` i 7 d'`urban`. En la campanya `spring` (14 files) l'error puja a **MAE 22,72** (biaix +22,72), davant **MAE 13,16** (biaix +9,77) sense campanya.

**Límit.** El model aprén correlacions lineals sobre dades sintètiques, no causalitat física.

### Recomanacions per a juliol de 2026

La previsió de juliol (18 sèries) és operativa i no té venda real per validar. Les recomanacions es basen en `s5_previsio_juliol_2026.csv` (amb el model reentrenat 2022–2026) i en el biaix residual de 2026.

**Recomanació d'estoc.** Hi ha **4 sèries en ruptura prevista ($\ge 100\%$)** i **5 en alerta crítica ($90\text{–}99,9\%$)**. Prioritzem el reforç en la mateixa línia de producte:
- `store | electric | inland` (estoc 45 vs demanda **62,6**, tensió **139,1%**, dèficit ~18): moure estoc elèctric des de `ecommerce | electric | metro` (estoc 181 vs 115,0, ~66 de marge).
- `store | mountain | metro` (estoc 108 vs demanda **136,1**, tensió **126,0%**, dèficit ~28): moure estoc de muntanya des d'`ecommerce | mountain | coast` (~50 de marge) o `ecommerce | mountain | metro` (~45 de marge).
- `store | urban | inland` (114,0 vs 112, **101,8%**) i `store | mountain | coast` (136,2 vs 136, **100,1%**): seguiment setmanal directe; estan dins del marge d'error del model (±14,4 bicis).
- Alertes 90–99,9% (`ecommerce | urban | inland` 99,6%, `ecommerce | electric | inland` 94,4%, `ecommerce | mountain | inland` 93,2%, `ecommerce | electric | coast` 92,2%, `store | electric | metro` 92,1%): revisar a meitat de mes.

**Recomanació de campanya.** En 2026 l'error en campanya `spring` va ser de 22,72 unitats davant 13,16 sense campanya. Al juliol 16 de les 18 sèries tenen campanya d'estiu (`summer`): convé tractar la previsió com un mínim orientatiu, baixar el llindar preventiu d'alerta al 85% durant l'estiu i registrar l'efecte incremental de cada campanya.

### Dashboard de Power BI

El dashboard (`evidencies/BiciTierra_Informe.pbix` i captures `s6_*` a `evidencies/`) està fet en Power BI web i té dues pàgines. Cada visual respon a una pregunta.

**Pàgina 1 · Vendes i previsió.** Mostra les unitats totals venudes, la previsió per a juliol de 2026, els ingressos i com es reparteixen les unitats entre els canals.
- *Què veu el professor:* el canal en línia ven més que la botiga (65.309 unitats davant de 53.781 en tot l'històric).
- *Decisió que permet:* prioritzar l'*ecommerce* per davant de `store`. Ho matisem amb la pàgina 2, perquè les sèries amb més risc de ruptura són sobretot de botiga.

**Pàgina 2 · Clients, productes i risc d'estoc.** Mostra els perfils de clients, els ingressos per línia de producte i el risc d'estoc de juliol per sèrie.
- *Clients:* el perfil més gran és el d'Ocasionals Estables (40,4% dels clients), però els VIPs (31,9%) fan el 66,4% de la facturació. Per tant, els ingressos depenen sobretot dels VIPs i no tant dels ocasionals.
- *Productes:* la línia elèctrica és la que més ingressos fa (35,2 milions d'€ en l'històric, per damunt de muntanya, 25,5, i urbana, 22,9), encara que en unitats la que més ven és la urbana (56.430, davant de 24.551 d'elèctriques).
- *Risc d'estoc:* el risc de quedar-se sense estoc és molt més alt en unes zones que en altres i es concentra sobretot en les botigues (`store`) i en la regió `inland`.
- *Decisió que permet:* saber on moure estoc abans de juliol (vegeu les recomanacions d'estoc de la secció 5).

## 6. Límits i millores

- **Límits:** dades sintètiques; no hi ha clau per unir clients i vendes; l'estoc censura les vendes (venda ≠ demanda); el model no capta del tot el nivell més alt de 2026 ni la campanya; SHAP i LIME no demostren causalitat; no hi ha vendes reals de juliol per validar.
- Quasi totes les sèries tenen campanya (16 de 18), així que no podem separar-ne l'efecte.
- Amb només 18 sèries, les tendències (ruptures a `store`, alertes a `inland`) són pistes i no proves.
- La segmentació no és única i la silueta és moderada (0,247).
- **Millores:** afegir un terme de tendència o indicadors d'intensitat de campanya; modelar la demanda no censurada; interval de predicció; validar els perfils amb dades de transaccions reals.

## 7. Repartiment del treball

- **Aportació de cada membre.** Cada u va fer la seua part i no hi va haver treball realment conjunt. El repartiment per setmanes (Jonathan / Manuel) és orientatiu: S1 100/0, S2 80/20, S3 80/20, S4 80/20, S5 30/70, S6 10/90.
  - **Jonathan:** va muntar el repositori i les dades (S1), la baseline (S2), la graella de 187 models globals i 14 de segmentats (S3), la segmentació amb K-Means i DBSCAN (S4) i la prova de 2026 amb SHAP, LIME i la previsió de juliol (S5).
  - **Manuel:** va explicar el model Ridge i va fer l'anàlisi dels pitjors errors de validació (S3), els casos fronterers dels perfils (S4), l'anàlisi de dos casos d'error i les recomanacions d'estoc i campanya (S5), i l'Excel i el dashboard de Power BI, les conclusions de la memòria i el README (S6).
- **Decisions compartides.** No hi va haver decisions de contingut preses en conjunt: cadascú va decidir dins de la seua part. El que més vam parlar va ser la memòria, alguns *pull requests* i com generar la memòria en PDF.
- **Coordinació.** Ens vam coordinar per WhatsApp. A partir de la S3 vam treballar amb una branca per setmana i un *pull request* cada vegada que s'ajuntava una setmana amb `main`. La branca de la S3 la va crear Manuel per no tocar `main`. El Kanban el va usar Manuel com a mètode propi; Jonathan no el va utilitzar.
- **Dificultats resoltes.**
  - Jonathan no sabia fins on ampliar els models; ho va decidir ell mateix.
  - Manuel va tenir un retard amb Power BI web, però va acabar fent tot el dashboard.
  - Ens vam adaptar tard a les branques i al Kanban, i això va frenar el treball; el pla d'integrar cada setmana no es va complir al principi.

## Autoavaluació de l'equip

- **Qui ha assumit cada part.** Tots dos una mica de tot, repartits per a no pisar-nos. Manuel va fer més anàlisi, visualització i documentació; Jonathan, la resta (dades, modelatge i segmentació).
- **Millor decisió i evidència que la sustenta.** Predir `sales_units` i admetre només informació coneguda abans del mes, excloent ingressos, sessions web, estoc final i `stockout`. L'evidència és `docs/decisions.md` i el gràfic `s2_grafic12_fuga_dades_stockout.png`, que mostra la fuga de dades si s'hi afegeixen.
- **Problema més costós i com s'ha resolt.** Optimitzar els models seguint els passos teòrics del projecte i adaptar la separació de S3+ al protocol amb `train_test_split` estratificat. Es va resoldre provant una graella àmplia (187 models globals i 14 segmentats) i seleccionant `Ridge (alpha=200)` per menor RMSE.
- **Què canviaríem.** L'organització: vam tardar a adaptar-nos al Kanban i a les branques, i això va frenar el treball. Hi hauria hagut menys retards amb un pla d'integració setmanal des del principi.
- **Autonomia i suport.** Autonomia total en tots dos, amb tasques repartides per a no pisar-nos. El suport principal va ser la IA: Jonathan, per a generar més gràfics; Manuel, per a organitzar-se, guiar-se i Power BI.
- **Cada membre: una aportació i un aspecte a reforçar.**
  - **Manuel:** aportació: la documentació i els gràfics de Power BI. A reforçar: participar més en la creació dels models i veure més les dades al principi.
  - **Jonathan:** aportació: la força en models (un dia que Manuel no hi era es va centrar ell). A reforçar: repartir millor el treball; es va centrar molt en els models i els va acabar sol quan es podria haver dividit.
