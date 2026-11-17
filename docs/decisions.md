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

## D8 · Elecció del model Ridge regularitzat ($\alpha = 100$) i transformacions cícliques (Setmana 3)

- **Situació:** A la Setmana 3 havíem de passar de regles basades en mitjanes (baselines) a un model d'aprenentatge automàtic que combinara simultàniament l'estacionalitat (`lag_12`), la inèrcia recent (`lag_1`), el calendari i les decisions comercials planificades (`marketing_budget`, `planned_discount`, `campaign`, `list_price`, `stock_units`), sense caure en sobreajust (*overfitting*) ni en fuga de dades.
- **Què hem decidit:**
  1. Entrenar una **Regressió Lineal Regularitzada Ridge (L2)** incorporant harmònics estacionals ($\sin$ i $\cos$ del mes i la seua interacció amb cada línia de producte) i codificació *one-hot*.
  2. Aprendre les medianes d'imputació i l'estandardització (mitjana i desviació típica) **exclusivament sobre el conjunt d'entrenament (2022–2024)** abans d'aplicar-les a validació (2025).
  3. Seleccionar i congelar **`ridge_100` ($\alpha = 100$)** com a model definitiu després de comprovar en validació 2025 que obté un **MAE de 12.05 unitats** i un **WAPE de l'11.61%**, superant clarament `group_mean` (18.75), `seasonal_lag12` (17.40) i la nostra millor baseline de S2 (14.19).
- **Altres opcions que vam pensar:**
  - Usar regressió lineal sense regularitzar o amb penalització baixa ($\alpha = 1$, MAE 12.43; $\alpha = 10$, MAE 12.37).
  - Usar models complexos de Deep Learning (Keras), que vam descartar perquè amb només 648 files d'entrenament patirien un sobreajust sever i perdrien interpretabilitat per al negoci.
- **Per què triem `ridge_100`?:** Perquè una penalització $\alpha = 100$ esmorteïx el soroll entre variables correlacionades (com retards, pressupost i campanyes), evita coeficients desmesurats i ens dóna un estalvi net d'unes **5 bicicletes d'error per sèrie i mes** respecte a la referència estacional i **més de 2 bicicletes** respecte a la millor heurística de la Setmana 2, mantenint un model ràpid, reproduïble i explicable.
- **On es pot vore?:** A `notebooks/02_modelatge_baseline.ipynb` (apartats 3 i 4), `docs/CP3.md` i les gràfiques `evidencies/s3_*.png`.

---

## D9 · Comparativa amb `scikit-learn`: Subconjunts `S1`–`S5`, Arbres vs Lineals i Models Especialitzats per Producte (Setmana 3)

- **Situació:** Volíem comprovar amb rigor científic si altres algorismes de `scikit-learn` (`DecisionTree`, `RandomForest`, `GradientBoosting`, `SVR`, `Lasso`, `ElasticNet`, `PolynomialFeatures`) o noves variables de negoci podien millorar encara més la predicció sobre 2025.
- **Què hem provat (182 models globals + 12 segmentats):**
  1. **Codificació:** `One-Hot Encoding` (`get_dummies`) supera `LabelEncoder` en més d'1.5 bicicletes de MAE als models lineals.
  2. **Ajust d'arbres (`max_leaf_nodes` de 2 a 150):** L'arbre individual assoleix el seu òptim en **`max_leaf_nodes = 20` (MAE 15.48)**, quedant per darrere de `RandomForest (500 arbres)` (**MAE 12.82**) i `GradientBoosting (lr=0.03)` (**MAE 12.54**), i tots ells per darrere dels models lineals regularitzats (`Ridge`, `ElasticNet`, `SVR linear`).
  3. **Enginyeria de variables de negoci (`S4_enginyeria_negoci`):** Afegir el preu efectiu amb descompte (`effective_price`), els ràtios demanda/estoc (`ratio_lag12_stock`) i la mitjana mòbil (`rolling_mean_3`) redueix el MAE del model global fins a **11.63 bicicletes (WAPE 11.20%)**.
  4. **Models especialitzats per Línia de Producte (`urban`, `mountain`, `electric`):** Igual que en l'exercici de classe dels vins (blanc vs negre), entrenar un `Pipeline` `Ridge(alpha=10)` independent per a cada tipus de bicicleta baixa el MAE global a **11.36 bicicletes (WAPE 10.95%, $R^2 = 0.885$)**.
- **Què hem decidit:** Mantenir **`ridge_100`** com a model global canònic del flux principal (per consistència amb la plantilla de la Setmana 5) i presentar l'arquitectura **`Ridge Segmentat per Producte` (MAE 11.36)** i el subconjunt **`S4_enginyeria_negoci` (MAE 11.63)** com a troballes avançades de l'equip en la memòria i el dashboard.
- **On es pot vore?:** A `notebooks/03_modelatge_sklearn.ipynb`, `notebooks/03_visualitzacio_models.ipynb`, `docs/CP3.md` i les 12 gràfiques `evidencies/s3_grafic1_*.png` a `s3_grafic12_*.png`.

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

## D11 · Avaluació Única sobre el Test Reservat 2026, Explicabilitat XAI (SHAP/LIME) i Previsió Operativa de Juliol 2026 (Setmana 5)

- **Situació:** Havent mantingut congelat el model oficial `Ridge(alpha=100.0)` ajustat amb el disseny `S3_cicl_inter` durant les Setmanes 3 i 4, a la Setmana 5 cal descongelar el període reservat (gener–juny 2026, 108 files) per avaluar exactament una vegada el comportament en condicions reals sense fuga de dades, explorar l'explicabilitat de la intel·ligència artificial (XAI) amb SHAP i LIME seguint les píndoles docents ampliades (`07 · Validació` i `09 · Interpretabilitat`), i generar la previsió oficial de vendes per a juliol de 2026 a partir de `sales_forecast_input.csv`.
- **Què hem decidit i resultats obtinguts:**
  1. **Contracte de validació temporal estricte en Test 2026:**
     - Avaluem el model congelat `Ridge(alpha=100.0)` exclusivament sobre els 6 mesos de 2026, assolint:
       - **MAE:** **16.14 bicicletes** (reducció del **-40.1%** respecte a la mitjana històrica `group_mean` de 26.93, i del **-24.0%** respecte al retard estacional `seasonal_lag12` de 21.24).
       - **WAPE:** **13.53%** (controlat folgadament per davall de l'objectiu empresarial del 15%).
       - **$R^2$:** **0.834** (validació 2025: 0.875; el model empitjora moderadament en test, però explica bé la variància).
     - El MAE puja de 12.05 a 16.14 unitats. Les vendes mitjanes passen de 103.8 (2025) a 119.2 (2026, **+14.8%**), però el model prediu de mitjana només ~104.9: hi ha **infrapredicció sistemàtica** (biaix real − predicció **+14.3**; el 83% de les files queda per sota del real; en validació era +3.9). L'error es concentra a abril i maig (campanya `spring`: MAE 26.1 vs 14.7). **Límit assumit:** el model no s'ha reentrenat amb 2025 i no captura del tot el nivell més alt de 2026 ni l'efecte de la campanya.
  2. **Explicabilitat Global i Local amb SHAP i LIME:**
     - **SHAP (`LinearExplainer`):** Com garanteix la teoria de jocs cooperatius, la propietat d'additivitat es compleix amb exactitud micromètrica: $\text{predicció} = 95.42 + \sum \phi_i$. Els factors determinants a nivell global són l'estoc físic (`stock_units` amb importància mitjana de **11.87**) i els retards temporals (`lag_1` amb **6.06** i `lag_12` amb **5.71**), acompanyats per les interaccions harmòniques de les bicis elèctriques i de muntanya.
     - **LIME (`LimeTabularExplainer`):** Aproximem localment la decisió mitjançant un subrogat lineal per a instàncies clau com el pic de demanda estival de juny 2026. La fidelitat local ($R^2 \approx 0.465$) confirma la recomanació de la píldora docent: *LIME és excel·lent per generar explicacions visuals intuïtives basades en regles de rang, però no s'ha de confiar cegament en els seus pesos locals davant la certesa matemàtica de SHAP sobre models lineals regularitzats*.
  3. **Previsió Oficial i Censura d'Estoc per a Juliol de 2026:**
     - Construïm els retards temporals reals per a les 18 sèries (`lag_1` procedent de juny 2026 i `lag_12` de juliol 2025) a partir de `sales_history.csv` amb zero valors absents.
     - Apliquem la censura de magatzem $\min(pred, stock\_units)$: la demanda prevista total és de **2.436 unitats**, traduint-se en una previsió de vendes efectives de **2.398 bicicletes** (davant un estoc global disponible de 2.951).
     - Emetem orientacions per a les **6 sèries amb tensió $\ge 90\%$** (3 per damunt del 100%), cadascuna amb nivell de confiança (error típic ±16 bicis; el model va infrapredir, de manera que les ruptures poden ser més probables):
       - **Per damunt del 100%:** `store | mountain | metro` (134 vs 108, tensió 124.1%, dèficit ~26; confiança mitjana-alta), `store | electric | inland` (57 vs 45, tensió 127.1%, dèficit ~12; confiança mitjana) i `store | urban | inland` (101.3%, dins de l'error; confiança baixa).
       - **Tensió alta (90–100%):** `store | mountain | coast` (99.5%), `ecommerce | urban | inland` (97.1%) i `ecommerce | mountain | inland` (92.6%); confiança baixa-mitjana.
       - **Sobrestoc clar:** `ecommerce | electric | metro` (181 d'estoc vs 106 de demanda; confiança alta).
       - Es recomana valorar la redistribució d'estoc entre sèries i revisar les vendes reals a mitjan mes; no són ordres, són orientacions sobre dades sintètiques.
- **On es pot vore?:**
  - Quadern de prova i previsió: `notebooks/05_prova_final_i_previsio.ipynb` (24 cel·les amb taules, diagnòstics i arxius desats).
  - Quadern de visualització i XAI: `notebooks/05_visualitzacio_xai_i_previsio.ipynb` (28 cel·les amb 8 gràfiques d'evidència a 120 DPI).
  - Gràfiques d'evidència generades: `evidencies/s5_grafic1_comparativa_temporal_train_val_test.png` a `s5_grafic8_previsio_juliol_2026_estoc.png`.
  - Arxius derivats per a negoci i Power BI: `data/derived/s5_avaluacio_test_2026.csv`, `data/derived/s5_comparativa_test_2026.csv`, `data/derived/s5_previsio_juliol_2026.csv` i `data/derived/s5_shap_importancies_global.csv`.
