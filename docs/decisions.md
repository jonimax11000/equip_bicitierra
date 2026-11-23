# Registre de decisions de l'equip (Jonathan David Signes i Manuel Padilla)

Ací anem apuntant les decisions clau que prenem al llarg del projecte i per què les prenem, per tindre-ho tot ben documentat i clar per a la defensa final.

---

## D1 · Decisió sobre l'objectiu del projecte (Setmana 1)

- **Situació:** BiciTierra Market té un problema típic de botiga: saber quantes bicicletes demanar al magatzem abans que comence el mes per no quedar-se sense estoc ni gastar diners de més guardant bicis que no es venen.
- **Què hem decidit:** Volem predir la quantitat de bicicletes venudes (`sales_units`) per a cada combinació de canal, tipus de bici i regió. A més, la taula de clients (`customers.csv`) la tractarem com una anàlisi separada de perfils de clients (segmentació a la Setmana 4).
- **Altres opcions que vam pensar:** Vam dubtar si predir directament la facturació en euros (`revenue`) o si intentar ajuntar amb un merge els clients amb les vendes.
- **Per què triem aquesta opció?:** Perquè al magatzem es conten caixes i bicicletes físiques, no euros. I com ens va avisar el professor, les dues taules són mostres independents i no tenen cap ID comú per fer joins fila a fila.
- **On es pot vore?:** A la fitxa `docs/CP1.md` i al notebook `notebooks/01_EDA_equipo.ipynb`.

---

## D2 · Decisió sobre com partir les dades per anys (Setmana 1 i 2)

- **Situació:** En informàtica estem acostumats a fer un `train_test_split` aleatori amb scikit-learn, però ací tenim sèries temporals (mesos que van passant en ordre).
- **Què hem decidit:** Separar estrictament per blocs d'anys sencers:
  - **Entrenament:** Anys 2021 a 2024 (per a aprendre patrons i mitjanes; amb `lag_12` a partir de 2022).
  - **Validació:** Any 2025 sencer (per a comparar i avaluar tots els nostres models).
  - **Prova reservada:** De gener a juny de 2026. Aquest bloc està "prohibit" i guardat sota clau fins a la Setmana 5.
- **Altres opcions que vam pensar:** Barrejar les files a l'atzar com fem normalment a classe.
- **Per què ho descartem?:** Perquè si barregem files a l'atzar, el model aprendria amb dades del futur per a predir el passat. Això és fer trampes (*data leakage*) i a la vida real no funcionaria.
- **On es pot vore?:** A `data/derived/particions.csv` i al notebook `notebooks/02_preparacio_baseline.ipynb`.

---

## D3 · Quines columnes podem usar i quines no abans de començar el mes (Setmana 1 i 2)

- **Situació:** Cal diferenciar clarament les dades que ja tenim a la taula el dia 1 de mes de les dades que només se saben quan el mes ja ha acabat.
- **Què hem decidit:** Prohibir totalment per al mateix mes: `revenue`, `website_sessions`, `marketing_spend`, `avg_discount`, `closing_stock_units` i `stockout`.
- **Altres opcions que vam pensar:** Ficar `revenue` o `stockout` al model perquè l'error baixava molt.
- **Per què ho prohibim?:** Perquè el dia 1 de mes no sabem quant facturarem ni si s'esgotaran les bicis. Si usem eixes columnes, el model semblarà perfecte al notebook però seria inútil per al negoci real.
- **On es pot vore?:** A `data/derived/predictors_admesos.csv` i a l'exemple de fuga de `docs/CP2.md`.

---

## D4 · Com tractem els valors buits / nuls (Setmana 1 i 2)

- **Situació:** Hi ha camps buits tant a vendes com a clients (`marketing_budget`, `planned_discount`, `annual_spend`, etc.).
- **Què hem decidit:** `null ≠ 0`. No podem posar 0 a tot arreu. Si un descompte està buit, no podem suposar que és 0%. A més, a la taula de clients vam trobar que la columna `annual_spend` es podia calcular exactament multiplicant `avg_order_value * orders_last_12m`, així que vam recuperar els 30 buits sense inventar res.
- **Altres opcions que vam pensar:** Omplir tots els buits amb un `fillna(0)` ràpid.
- **Per què ho descartem?:** Perquè canviaria la realitat del negoci (un descompte buit pot ser una falta de registre, no una campanya sense rebaixa).
- **On es pot vore?:** Al notebook `notebooks/01_EDA_equipo.ipynb` (apartat 2).

---

## D5 · Quines mètriques usem per avaluar els models (Setmana 2)

- **Situació:** Havíem de triar com mesurar si un model s'equivoca molt o poc.
- **Què hem decidit:** Utilitzar el MAE (Mean Absolute Error) com a mètrica principal i el WAPE (Weighted Absolute Percentage Error) com a percentatge.
- **Altres opcions que vam pensar:** Usar MSE o RMSE (que eleven al quadrat) o MAPE (percentatge directe).
- **Per què triem MAE i WAPE?:** Perquè com a tècnics que hem d'explicar el projecte a gent de negoci, el MAE és imbatible: "ens equivoquem per 14 bicis de mitjana". I el WAPE ens dona un percentatge global sense els problemes del MAPE quan hi ha mesos amb vendes molt xicotetes on el percentatge es dispararia dividint per números pròxims a zero.
- **On es pot vore?:** A `docs/CP2.md` i a les taules de Power BI generades a `data/derived/`.

---

## D6 · Decisió sobre la gestió de mesos i anys que alteren les dades (Setmana 2)

- **Situació:** Volíem saber si hi ha algun mes o any en concret que despiste molt els models o que altere les xifres.
- **Què hem observat:**
  - **Mesos:** Juliol (2.432 bicis) i Abril (2.339 bicis) concentren pics brutals de demanda que fan fallar qualsevol mitjana anual plana per més de 38 bicicletes (MAE 38.06 en juliol!).
  - **Anys:** L'any 2021 va ser un any atípic inicial amb menys vendes (19.930 unitats) i 50 ruptures d'estoc. Si l'usem per a fer una mitjana global de 4 anys, arrossega la predicció cap avall (MAE 20.28).
- **Què hem decidit:**
  1. Incloure sempre el **mes del calendari (`month`)** com a variable en els models per a capturar l'estacionalitat d'estiu i primavera (l'error de juliol es redueix a menys de la meitat, 17.06 de MAE).
  2. Ajustar la predicció amb la **taxa de creixement interanual de producte** (+4.7% en elèctriques) apresa en train, aconseguint el nostre millor resultat de 14.19 de MAE.
- **On es pot vore?:** A `docs/CP2.md` (apartat 7), `notebooks/02_preparacio_baseline.ipynb` i `notebooks/prova_visualitzacio.ipynb`.

---

## D7 · Decisió sobre la concentració d'errors per variables individuals (Setmana 2)

- **Situació:** En compte de mirar només una mitjana general, necessitàvem saber en quins segments concrets de l'empresa fallem més.
- **Què hem observat:**
  - L'error es concentra a **`ecommerce` (MAE 22.34)** davant de **`store` (18.22)** per la gran volatilitat de la venda online.
  - La regió **`metro` (MAE 25.11)** té molt més error que **`inland` (MAE 15.42)**.
  - Les campanyes **`summer` (MAE 51.29)** i **`spring` (MAE 40.80)** rebenten els models simples que no saben la campanya.
  - Quan hi ha **`stockout = 1`**, l'error puja a 27.31 bicis perquè la venda real queda tallada per falta d'estoc.
- **Què hem decidit:**
  1. Aplicar la regla lògica de magatzem $pred = \min(pred, stock\_units)$, ja que mai es pot vendre més de l'estoc disponible a començament de mes.
  2. Dissenyar la baseline amb 5 variables (canal + producte + regió + campanya + mes), reduint l'error de campanya d'estiu de 51.29 a 16.85.
- **On es pot vore?:** A `docs/CP2.md` (apartat 6) i a `notebooks/02_preparacio_baseline.ipynb`.

---

## D8 · Elecció del model Ridge regularitzat i transformacions cícliques (Setmana 3, actualitzat a D12)

- **Situació:** A la Setmana 3 havíem de passar de regles basades en mitjanes (baselines) a un model d'aprenentatge automàtic que combinara simultàniament l'estacionalitat (`lag_12`), la inèrcia recent (`lag_1`), el calendari i les decisions comercials planificades (`marketing_budget`, `planned_discount`, `campaign`, `list_price`, `stock_units`), sense caure en sobreajust (*overfitting*) ni en fuga de dades.
- **Què hem decidit (recalculat sobre el nou split aleatori estratificat de D12):**
  1. Entrenar una **Regressió Lineal Regularitzada Ridge (L2)** incorporant harmònics estacionals ($\sin$ i $\cos$ del mes) i codificació *one-hot*.
  2. Aprendre les medianes d'imputació i l'estandardització (mitjana i desviació típica) **exclusivament sobre el 80% d'entrenament (691 files de 2022–2025)** abans d'aplicar-les al 20% de test (173 files).
  3. En la comparativa inicial de `02_modelatge_baseline.ipynb`, `ridge_100` ($\alpha = 100$) obté un **MAE de 9,76 unitats** i **WAPE del 10,06%**, superant `group_mean` (14,28) i `seasonal_lag12` (13,76). En la selecció canònica completa (`03_modelatge_sklearn.ipynb`, vegeu D9 i D12), es congela **`Ridge (alpha=200)` sobre `S5_top_correlacio`** (MAE **9,711**, WAPE **10,005%**, RMSE **13,173**).
- **On es pot vore?:** A `notebooks/02_modelatge_baseline.ipynb`, `docs/CP3.md` i les gràfiques `evidencies/s3_*.png`.

---

## D9 · Comparativa amb `scikit-learn`: Subconjunts `S1`–`S5`, Arbres vs Lineals i Models Especialitzats per Producte (Setmana 3)

- **Situació:** Volíem comprovar amb rigor científic si altres algorismes de `scikit-learn` (`DecisionTree`, `RandomForest`, `GradientBoosting`, `SVR`, `Lasso`, `ElasticNet`, `PolynomialFeatures`) o noves variables de negoci podien millorar la predicció sobre el Test 20% aleatori estratificat (`random_state=42`).
- **Què hem provat (187 models globals + 14 segmentats):**
  1. **Codificació:** `One-Hot Encoding` (`get_dummies`) supera `LabelEncoder` en **0,18–0,20 bicicletes** de MAE als models lineals.
  2. **Ajust d'arbres (`max_leaf_nodes` de 2 a 150):** L'arbre individual assoleix el seu òptim en **`max_leaf_nodes = 33` (MAE 13,16)**, quedant per darrere de `RandomForest (100 est)` (**MAE 10,576**) i `GradientBoosting (lr=0,03)` (**MAE 10,082**), i tots ells per darrere dels models lineals regularitzats.
  3. **Regla explícita de selecció canònica:** Entre els models lineals directament interpretables (`Ridge`, `Lasso`, `ElasticNet`, `Lineal OLS`) dins de `MAE <= min_MAE + 0,10` respecte al mínim nominal (`Poly Grau 2 + Ridge(100)`, MAE **9,686**, RMSE **13,575**), triar el de **menor RMSE**. El guanyador és **`Ridge (alpha=200)` sobre `S5_top_correlacio`**: **MAE 9,711**, **WAPE 10,005%**, **RMSE 13,173** (menor global) i **$R^2 = 0,916$**.
  4. **Models especialitzats per Línia de Producte (`urban`, `mountain`, `electric`):** Entrenar 3 `Ridge(alpha=50)` sobre `S3_cicl_inter` baixa el MAE a **9,552 (WAPE 9,842%, $R^2 = 0,913$)**, encara que el *bootstrap* per mes (IC95% `[-0,53, +0,96]`) mostra que la diferència amb el global no és estadísticament significativa.
- **Què hem decidit:** Congelar **`Ridge (alpha=200)` sobre `S5_top_correlacio`** a `data/derived/s3_model_seleccionat.json` i presentar el segmentat per producte com a referent avançat.
- **On es pot vore?:** A `notebooks/03_modelatge_sklearn.ipynb`, `notebooks/03_visualitzacio_models.ipynb`, `docs/CP3.md` i les 13 gràfiques `evidencies/s3_grafic1_*.png` a `s3_grafic13_*.png`.

---

## D10 · Segmentació de Clients amb K-Means ($k=4$), Variables RFM i 4 Perfils Accionables (Setmana 4 · CP3)

- **Situació:** A la Setmana 4 havíem d'analitzar el comportament dels 2.000 clients de BiciTierra Market (`customers.csv`) mitjançant aprenentatge no supervisat, seguint les pautes de la píldora oficial de clustering.
- **Què hem decidit:**
  1. **Tractament de dades i geometria:** Recuperar el 100% dels 30 nuls d'`annual_spend` mitjançant la fórmula exacta $avg\_order\_value \times orders\_last\_12m$, imputar la mediana en `age` i `days_since_last_order`, i excloure taxativament de la distància `customer_id` (identificador sense sentit geomètric) i `snapshot_date` (data constant).
  2. **Prevenció de redundàncies:** Triar com a variables de l'espai vectorial **`days_since_last_order`** (Recència), **`orders_last_12m`** (Freqüència), **`annual_spend`** (Monetari), **`returns_ratio`** (Taxa de devolucions) i **`tenure_months`** (Antiguitat), estandarditzades amb `StandardScaler` per evitar que els euros dominaren la distància. Descartar `avg_order_value` de la geometria per no duplicar el pes del valor econòmic.
  3. **Elecció de $k = 4$:** Després d'avaluar $k \in [2, 7]$, triem $k=4$ perquè suposa el punt d'inflexió clau del mètode del colze (-30.1% d'inèrcia respecte a $k=2$), manté una silueta de 0.247 i separa 4 grups nítids i d'alta utilitat comercial, davant de $k=3$ (que barrejava els compradors d'alta devolució amb els normals).
  4. **Estabilitat i explicabilitat:** Comprovar que la partició és ultra-estable davant diferents llavors aleatòries (ARI $= 0.993 - 0.995$), que els dos primers components de PCA expliquen el 54.8% de la variància i verificar amb DBSCAN la detecció de casos atípics com a soroll.
  5. **4 Perfils de negoci adoptats:**
     - **C3 · VIPs Recurrents d'Alt Valor (31.9% clients · 66.4% facturació):** Programa Club VIP i línia directa.
     - **C0 · Ocasionals Estables de Tiquet Mitjà (40.4% clients · 20.4% facturació):** Venda creuada de complements i accessoris (zero devolucions).
     - **C1 · Freqüents amb Alta Devolució (16.0% clients · 30.0% devolucions en ecommerce):** Guia interactiva de talles, xat tècnic i ajust gratuït en botiga física.
     - **C2 · Inactius en Risc d'Abandonament (11.8% clients · 248 dies sense comprar):** Campanya de reactivació amb revisió de cadena i frens al taller mecànic (on tenen un 31.2% d'interès alt).
- **On es pot vore?:** A `notebooks/04_segmentacio_clients.ipynb`, `notebooks/04_visualitzacio_clusters.ipynb`, `docs/CP3.md` (Part II), `data/derived/s4_*.csv` i les gràfiques `evidencies/s4_*.png`.


---

## D11 · Avaluació Única sobre la Prova 2026, Explicabilitat XAI (SHAP/LIME) i Previsió Operativa de Juliol 2026 (Setmana 5)

- **Situació:** Havent congelat **`Ridge (alpha=200)` sobre `S5_top_correlacio`** (`data/derived/s3_model_seleccionat.json`) sobre el bloc `2022–2025` (Train 80% / Test 20%), a la Setmana 5 descongelem el període reservat (gener–juny 2026, **108 files**) per avaluar el comportament en condicions reals, explicar-lo amb SHAP i LIME i generar la previsió operativa de juliol 2026.
- **Què hem decidit i resultats obtinguts:**
  1. **Avaluació en Prova 2026 (`prova_2026`, 108 files):**
     - **MAE:** **14,403 bicicletes** (reducció del **-44,2%** respecte a `group_mean` de **25,790**, i del **-32,2%** respecte a `seasonal_lag12` de **21,241**).
     - **WAPE:** **12,079%** (molt per davall de l'objectiu empresarial del 15%).
     - **RMSE:** **19,963** | **$R^2$:** **0,857** (Test 20%: MAE 9,711, WAPE 10,005%, $R^2 = 0,916$).
     - Les vendes mitjanes passen de 100,57 (Train 80%) a 119,24 (2026), mantenint una **infrapredicció moderada** (biaix real − predicció **+11,45**; 71,3% de files per sota del real), concentrada a abril (MAE 21,67) i maig (MAE 17,86) amb campanya `spring` (MAE 22,72 vs 13,16 sense campanya).
  2. **Explicabilitat Global i Local amb SHAP i LIME:**
     - **SHAP (`LinearExplainer`):** Valor base **102,72**, additivitat exacta. Top 3 impactes mitjans absoluts: **`stock_units` (10,523)**, **`lag_1` (7,153)** i **`lag_12` (6,620)**, seguits de `product_line_urban` (6,140) i `product_line_electric` (5,397).
     - **LIME (`LimeTabularExplainer`):** Per al màxim de demanda (`2026-04 ecommerce urban metro`, 328 reals), la fidelitat local és moderada ($R^2 = 0,660$), confirmant que cal recolzar-se en els coeficients de `Ridge` i SHAP.
  3. **Previsió Oficial i Censura d'Estoc per a Juliol de 2026 (model reentrenat amb `2022–2026`):**
     - Reentrenem el mateix pipeline `Ridge (alpha=200)` [`S5_top_correlacio`] sobre tot l'històric conegut fins a juny de 2026 (**972 files**).
     - Demanda prevista total: **2.513,1 unitats** | Previsió censada ($\min(\text{pred}, \text{stock\_units})$): **2.467 bicicletes** sobre un estoc total de **2.951** (ocupació **85,2%**, **46,1** vendes potencials perdudes).
     - **9 sèries amb tensió $\ge 90\%$**: **4 ruptures ($\ge 100\%$)** (`store | electric | inland` 139,1%, `store | mountain | metro` 126,0%, `store | urban | inland` 101,8%, `store | mountain | coast` 100,1%) i **5 alertes crítiques ($90\text{–}99,9\%$)**. Sèrie amb major excedent: `ecommerce | electric | metro` (63,5%).
- **On es pot vore?:** `notebooks/05_prova_final_i_previsio.ipynb`, `notebooks/05_visualitzacio_xai_i_previsio.ipynb`, `evidencies/s5_grafic1..8.png` i `data/derived/s5_*.csv`.

---

## D12 · Canvi de partició en Setmanes 3–6 a `train_test_split` aleatori estratificat (Actualització metodològica)

- **Situació:** Durant la Setmana 2 (CP2) s'havia establit una partició estrictament temporal (`2022–2024` train / `2025` validació), heretada inicialment als quaderns de les Setmanes 3 i 5. El professorat va indicar que a partir de l'experimentació amb `scikit-learn` (Setmana 3+) s'havia d'aplicar `train_test_split(..., test_size=0.2, random_state=42, stratify=...)` sobre l'històric fins a 2025, reservar 2026 per a la comprovació final i reentrenar amb tot l'històric per a juliol 2026.
- **Què hem decidit:**
  1. **Mantenir intactes S1, S2 i CP2** (`01_EDA_equipo.ipynb`, `02_preparacio_baseline.ipynb`, `docs/CP1.md`, `docs/CP2.md`) com a registre històric del treball inicial.
  2. **Aplicar en S3–S6:** `pool = usable[2022-01..2025-12]` (864 files) dividit 80/20 amb `train_test_split(pool, test_size=0.2, random_state=42, stratify=pool['serie'])` (**691 train / 173 test**). S'estratifica per `serie` (`channel|product_line|region`, 18 sèries equilibrades) perquè `sales_units` és contínua i `stratify=y` produiria error.
  3. **Selecció canònica a S3:** Entre els models lineals directament interpretables (`Ridge`, `Lasso`, `ElasticNet`, `Lineal OLS`) dins de `MAE <= min_MAE + 0,10` del mínim nominal, triar el de **menor RMSE** -> **`Ridge (alpha=200)` sobre `S5_top_correlacio`** (MAE 9,711, RMSE 13,173).
  4. **Prova 2026 i Previsió Juliol 2026:** Avaluar el model congelat sobre `2026-01..06` (108 files, MAE 14,403, WAPE 12,079%, $R^2 = 0,857$) i, per a la previsió operativa de juliol 2026, reentrenar el mateix pipeline sobre tot `2022–2026` (972 files), eliminant la variant separada anterior (`s5_previsio_juliol_2026_reentrenat.csv`).
- **On es pot vore?:** `notebooks/02_modelatge_baseline.ipynb`, `notebooks/03_modelatge_sklearn.ipynb`, `notebooks/03_visualitzacio_models.ipynb`, `notebooks/05_prova_final_i_previsio.ipynb`, `notebooks/05_visualitzacio_xai_i_previsio.ipynb`, `data/derived/s3_model_seleccionat.json` i `.agents/`.
