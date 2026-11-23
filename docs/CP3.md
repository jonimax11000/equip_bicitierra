# CP3 · Setmana 3 — Comparar models

- **Alumnes:** Jonathan David Signes Falcó & Manuel Padilla Pi
- **Curs:** Especialització en IA i Big Data (Curs 2026-2027)
- **Notebooks:** `notebooks/02_modelatge_baseline.ipynb`, `notebooks/03_modelatge_sklearn.ipynb` i `notebooks/03_visualitzacio_models.ipynb`.
- **Evidències i dades:** `evidencies/s3_*.png` (13 gràfiques) i `data/derived/s3_*.csv`, `data/derived/s3_model_seleccionat.json`.

## 1. Model ridge i nova partició aleatòria estratificada (`random_state=42`)

### Què és ridge i com partim les dades a partir de la Setmana 3
Ridge és una regressió lineal regularitzada (L2): dona un pes a cada variable, multiplica cada variable pel seu pes i ho suma tot, més una constant.

Seguint la indicació del professorat per a `scikit-learn`, a partir de la Setmana 3 el bloc `2022–2025` (**864 files**, exclòs 2021 perquè falta `lag_12`) es divideix amb `train_test_split(test_size=0.2, random_state=42, stratify=pool['serie'])` en **Entrenament (`train`, 691 files, 80%)** i **Test (`test`, 173 files, 20%)**. S'estratifica per `serie` (`channel|product_line|region`, 18 combinacions) perquè `sales_units` és contínua (`stratify=y` llançaria `ValueError`). La prova final reservada (`2026-01` a `2026-06`, 108 files) es manté intacta fins a la Setmana 5.

### Què castiga la regularització
Castiga usar pesos enormes que quadren amb l'entrenament per casualitat, evitant el **sobreajust**.

### El paràmetre `alpha` al quadern bàsic (`02_modelatge_baseline.ipynb`)
En l'exploració inicial amb `alpha ∈ {1, 10, 100}`, `ridge_100` obté el menor MAE en el nou Test 20% (**9,76**, WAPE **10,06%**), davant `ridge_10` (**9,99**) i `ridge_1` (**10,05**).

### Escalar i imputar només amb entrenament
- **Per què escalar:** per equiparar magnituds (`marketing_budget` en milers d'euros vs `planned_discount` en proporció) abans de penalitzar els pesos.
- **Per què només amb `train` (80%):** calcular mitjanes, desviacions o medianes amb el Test 20% produiria fuga de dades.

### Què aporta davant de les referències (sobre Test 20%)
Recalculem `group_mean` (après només sobre el 80% de `train`) i `seasonal_lag12` sobre les mateixes **173 files del Test 20%** (`CP2` amb validació temporal 2025 donava `14,19` i resta com a referència històrica no comparable directament):

| Model | MAE Test 20% | WAPE Test 20% |
| :--- | :--- | :--- |
| `group_mean` | 14,276 | 14,709 % |
| `seasonal_lag12` | 13,757 | 14,174 % |
| Referència històrica CP2 (val. temporal 2025, no comp.) | 14,190 | 13,680 % |
| **Model canònic seleccionat (`Ridge alpha=200`, `S5`)** | **9,711** | **10,005 %** |

---

## 2. Experimentació exhaustiva amb `scikit-learn`: Subconjunts de variables i ajust d'hiperparàmetres

A `notebooks/03_modelatge_sklearn.ipynb` i `notebooks/03_visualitzacio_models.ipynb` hem avaluat **187 configuracions globals i 14 configuracions segmentades** sobre el Test 20% estratificat (`Pipeline` amb `SimpleImputer(strategy='median')` + `StandardScaler()` + estimador ajustats només sobre `train` 80%).

### 2.1 Codificació de categòriques i 5 subconjunts de característiques (`S1` a `S5`)
- **One-Hot Encoding (`get_dummies`) vs `LabelEncoder`:** `One-Hot Encoding` millora el MAE dels models lineals en **0,18–0,20 bicicletes** (`10,492` vs `10,675` en `LinearRegression`; `10,413` vs `10,609` en `Ridge(10)`) evitant imposar un ordre numèric fictici entre regions o campanyes.
- **5 Subconjunts de predictors admesos provats:**
  1. `S1_numeriques` (7 columnes): només variables numèriques i retards base (`lag_1`, `lag_12`).
  2. `S2_onehot` (22 columnes): `S1` + mes/any + One-Hot de `channel`, `product_line`, `region`, `campaign`.
  3. `S3_cicl_inter` (29 columnes): disseny estacional amb harmònics ($\sin/\cos$ del mes), `time_index`, interaccions per línia de producte + One-Hot.
  4. `S4_enginyeria_negoci` (35 columnes): `S3` + variables de negoci (`effective_price`, `ratio_lag12_stock`, `ratio_lag1_stock`, `diff_lag1_lag12`, `rolling_mean_3`, `mean_lags`).
  5. `S5_top_correlacio` (20 columnes): selecció filtrada amb les variables més informatives (`lag_12`, `lag_1`, `stock_units`, `planned_discount`, `marketing_budget`, `month_sin`, `month_cos` i *One-Hot* categòric), eliminant colinealitat.

### 2.2 Control de l'*Underfitting* i *Overfitting*
- **En `DecisionTreeRegressor` (`max_leaf_nodes` de 2 a 150):** (`evidencies/s3_grafic2_corba_overfitting_arbre.png`):
  - Amb $< 10$ fulles hi ha **subajust (*underfitting*)** (MAE entre **14,90 i 19,59** bicis).
  - El **punt òptim** s'assoleix en **`max_leaf_nodes = 33`** (**MAE 13,16** amb límit d'estoc / **13,31** sense límit).
  - Amb $> 35$ fulles apareix **sobreajust (*overfitting*)** fins a **15,06** bicis (**15,70** sense poda).
- **En `Ridge`, `Lasso` i `ElasticNet` ($\alpha \in [0,01, 500]$ sobre `S3_cicl_inter`):** `Lasso (L1)` amb $\alpha = 0,05$ deixa **21 de 29** variables actives (**MAE 10,05**), `ElasticNet` assoleix **MAE 9,72** a $\alpha = 0,50$ (25 actives), i `Ridge (L2)` arriba al mínim a **`alpha = 200` (MAE 9,72 en `S3` i MAE 9,711 en `S5`)** (`evidencies/s3_grafic3_ajust_alpha_regularitzacio.png`).

---

## 3. Comparativa de les 9 famílies d'algorismes i Models Especialitzats per Segment

| Família / Estratègia | Millor configuració | Subconjunt | MAE (unitats) | WAPE (%) | RMSE | $R^2$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Referència 1** | `group_mean` | Sèrie (3 vars) | 14,276 | 14,709 % | 19,661 | 0,812 |
| **Referència 2** | `seasonal_lag12` | Retard 12m | 13,757 | 14,174 % | 18,339 | 0,837 |
| **Decision Tree** | `DecisionTree (max_leaf=25)` | `S4_enginyeria_negoci` | 12,623 | 13,005 % | 17,447 | 0,852 |
| **Random Forest** | `RandomForest (100 est)` | `S4_enginyeria_negoci` | 10,576 | 10,896 % | 14,515 | 0,898 |
| **Gradient Boosting** | `GradientBoosting (lr=0,03, n=200)` | `S4_enginyeria_negoci` | 10,082 | 10,388 % | 13,994 | 0,905 |
| **Lineal OLS** | `LinearRegression` | `S3_cicl_inter` | 9,958 | 10,260 % | 13,884 | 0,906 |
| **Lasso (L1)** | `Lasso (alpha=0,1)` | `S4_enginyeria_negoci` | 9,917 | 10,217 % | 13,689 | 0,909 |
| **SVM (SVR)** | `SVR (kernel=linear, C=10)` | `S4_enginyeria_negoci` | 9,725 | 10,020 % | 13,309 | 0,914 |
| **ElasticNet (L1+L2)** | `ElasticNet (a=0,5, l1=0,5)` | `S3_cicl_inter` | 9,719 | 10,014 % | 13,325 | 0,914 |
| **★ Ridge Seleccionat (L2)** | **`Ridge (alpha=200)` (Global canònic)** | **`S5_top_correlacio`** | **9,711** | **10,005 %** | **13,173** | **0,916** |
| **Polinòmica (nom. #1)** | `Poly Grau 2 + Ridge(100)` | `S5_top_correlacio` | 9,686 | 9,979 % | 13,575 | 0,911 |
| **★ Ridge Segmentat Producte** | **3 Models `Ridge(alpha=50)` (`urban`/`mountain`/`electric`)** | **`S3_cicl_inter`** | **9,552** | **9,842 %** | **13,392** | **0,913** |

### Per què entrenar models separats per línia de bicicleta millora lleugerament (`MAE 9,552`)?
Separar per gamma s'adapta a la variància específica de cada categoria: `electric` (MAE **7,901**), `mountain` (MAE **8,321**) i `urban` (MAE **12,413**). Tot i això, una comprovació *bootstrap* per mes mostra que la diferència respecte al model global seleccionat té un **IC95% de [-0,53, +0,96]**, incloent el zero.

---

## 4. Importància de característiques i anàlisi dels pitjors errors (Test 20%)

- **Factors més influents (`evidencies/s3_grafic6_importancia_variables_coefs_perm.png`):** Tant els coeficients estandarditzats ($\beta$) de `Ridge (alpha=200)` com `permutation_importance` coincideixen en els tres primers predictors: **`stock_units`** ($\beta = +12,69$, pèrdua de **+7,73** bicis si es permuta), **`lag_12`** ($\beta = +8,19$, **+3,50**) i **`lag_1`** ($\beta = +7,99$, **+3,28**), seguits de `product_line_urban` (+6,29), `product_line_electric` (-5,74), `month_cos` (-4,02) i `region_inland` (-3,98).
- **Diagnòstic dels pitjors errors en Test 20%:** Les desviacions màximes (27 a 50 bicicletes puntuals) apareixen sobretot a **`urban | metro`** i **`urban | coast`**. La regla física `cap` ($\min(\hat{y}, \text{stock\_units})$) estalvia **1,568 bicicletes** de MAE en `Ridge (alpha=200)` (`11,279` sense cap vs `9,711` amb cap).

---

## 5. Decisió final del model congelada abans de la Setmana 5

- **Regla de selecció explícita:** Entre els models lineals directament interpretables (`Ridge`, `Lasso`, `ElasticNet`, `Lineal OLS`) dins de `MAE <= min_MAE + 0,10` (marge respecte al mínim nominal de `Poly Grau 2 + Ridge(100)`, MAE `9,686`), s'escull el de **menor RMSE**.
- **Model seleccionat i congelat (`data/derived/s3_model_seleccionat.json`):** **`Ridge (alpha=200)` sobre `S5_top_correlacio`** (MAE **9,711**, WAPE **10,005%**, RMSE **13,173** — el més baix de tots els 187 models — i **$R^2 = 0,916$**). Redueix l'error un **-29,4%** respecte a `seasonal_lag12` (`13,757`) i un **-32,0%** respecte a `group_mean` (`14,276`).
- **Predictors admesos:** `lag_12`, `lag_1`, `stock_units`, `planned_discount`, `marketing_budget`, `month_sin`, `month_cos` i *One-Hot* de `channel`, `product_line`, `region` i `campaign` (20 columnes). Excloses totes les variables post-tancament (`revenue`, `website_sessions`, `marketing_spend`, `avg_discount`, `closing_stock_units`, `stockout`).
- **Particions i preparació:** `pool` 2022–2025 dividit 80/20 estratificat per `serie` (`random_state=42`); medianes d'imputació i escalat apresos només amb el 80% de `train`. Prova 2026 reservada fins a la Setmana 5.

---
---

# PART II · Setmana 4 — Segmentació de Clients amb K-Means, Perfils RFM i Accions Comercials

- **Notebooks:** `notebooks/04_segmentacio_clients.ipynb` i `notebooks/04_visualitzacio_clusters.ipynb`.
- **Evidències i dades:** `evidencies/s4_*.png` (8 gràfiques) i `data/derived/s4_*.csv`.
- **Píndola de referència:** `08 · Clustering i interpretació de perfils` (https://ieseljust.github.io/iabd-26-27/PINDOLES_AMPLIADES/docs/clustering-i-segmentacio/index.html).

---

## 6. Preparació i selecció justificada de variables sobre `customers.csv`

### 6.1 Independència entre taules i tractament de nuls
- **Sense encreuament amb vendes:** La mostra de 2.000 clients és independent de `sales_history.csv` i no té clau transaccional comuna; el clustering es fa estrictament a nivell de client.
- **Recuperació matemàtica del 100% de nuls en despesa:** Vam identificar que `annual_spend` absent en 30 clients equival exactament a `avg_order_value * orders_last_12m`, recuperant el valor sense cap pèrdua d'informació. En `age` i `days_since_last_order` s'imputa la mediana (43 anys i 44 dies).

### 6.2 Exclusió d'identificadors, constants i redundàncies
- **Exclosos de la geometria:** `customer_id` (codi identificatiu que no reflecteix distància de comportament) i `snapshot_date` (data comuna constant `2026-06-30` sense variabilitat).
- **Control de redundàncies:** Per evitar sobrepesar la dimensió econòmica ($annual\_spend = orders \times avg\_order\_value$), seleccionem **`annual_spend`** com a representant monetari i reservem `avg_order_value` per a la caracterització posterior.
- **Matriu RFM + Comportament seleccionada (5 variables):**
  1. **Recència (R):** `days_since_last_order` (dies des de l'última compra).
  2. **Freqüència (F):** `orders_last_12m` (nombre de comandes en 12 mesos).
  3. **Valor Monetari (M):** `annual_spend` (despesa anual en euros).
  4. **Incidències / Devolucions:** `returns_ratio` (proporció de comandes retornades).
  5. **Antiguitat:** `tenure_months` (mesos de relació amb la botiga).

### 6.3 Estandardització (`StandardScaler`)
Atès que `annual_spend` arriba fins a 13.968 € i `returns_ratio` oscil·la entre 0 i 1, sense escalar la despesa dominaria el 99% de la distància euclidiana. Apliquem `StandardScaler` per fixar mitjanes en 0 i desviacions típiques en 1 abans de calcular distàncies.

---

## 7. Determinació de $k$, Estabilitat (ARI) i Comparació amb DBSCAN

### 7.1 Mètode del colze i Coeficient de Silueta ($k=2$ a $7$)
| $k$ | Inèrcia (WCSS) | Silueta mitjana | Diagnòstic de negoci |
| :---: | :---: | :---: | :--- |
| 2 | 7.862,0 | 0,212 | Divisió massa grollera (actius vs poc actius) |
| 3 | 6.549,3 | 0,249 | Agrupa massa les devolucions amb clients ordinaris |
| **4** | **5.494,4** | **0,247** | **Òptim: Colze clar (-30,1% inèrcia), màxima utilitat comercial i separació nítida** |
| 5 | 4.628,7 | 0,243 | Segmenta de manera redundant la base estàndard |
| 6 | 3.993,4 | 0,259 | Subdivideix artificialment els VIPs |

Seleccionem **$k = 4$**: representa el punt d'inflexió de la corba d'inèrcia (`evidencies/s4_grafic1_colze_i_silueta.png`), manté un coeficient de silueta robust (0,247) i separa 4 grups operativament diferents.

### 7.2 Estabilitat de la partició entre llavors (Adjusted Rand Index)
Per verificar que els grups no depenen de l'atzar de la inicialització, avaluem l'ARI comparant la llavor 42 amb 4 llavors diferents:
- $ARI(42 \text{ vs } 99) = \mathbf{0,9932}$
- $ARI(42 \text{ vs } 123) = \mathbf{0,9949}$
- $ARI(42 \text{ vs } 777) = \mathbf{0,9932}$
- $ARI(42 \text{ vs } 2026) = \mathbf{0,9949}$

L'ARI és pràcticament 1,0, demostrant una **estabilitat gairebé perfecta**.

### 7.3 Contrast amb DBSCAN i Projecció PCA (2D)
- **DBSCAN (`eps=0.9, min_samples=8`):** Fusiona la massa central i detecta 171 clients (8,6%) com a soroll (`-1`), corresponents a despeses extremes ($>8.000$ €) o devolucions totals.
- **PCA 2D (`evidencies/s4_grafic2_pca_clusters_2d.png`):** Els dos primers components expliquen el **54,8% de la variància total** (PC1 34,1% = volum/despesa; PC2 20,7% = recència/devolucions), confirmant que els 4 clusters ocupen quadrants clarament diferenciats.

---

## 8. Definició dels 4 Perfils de Clients i Accions de Negoci

| Cluster / Perfil | N clients | % Clients | Despesa mitj. (€) | Comandes mitj. | Tiquet mitj. (€) | Recència mitj. | Devolucions % | Canal top | Interès Taller |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **C3 · VIPs Recurrents d'Alt Valor** | 637 | **31,9 %** | **2.880,44 €** | **8,45** | **391,33 €** | 38,5 dies | 5,0 % | Ecommerce (53%) | 21,5 % High |
| **C0 · Ocasionals Estables de Tiquet Mitjà** | 807 | **40,4 %** | 698,38 € | 3,63 | 199,67 € | 51,7 dies | **0,0 %** | Ecommerce (57%) | 27,8 % High |
| **C1 · Freqüents amb Alta Devolució** | 319 | **16,0 %** | 686,10 € | 4,87 | 147,83 € | 56,2 dies | **30,0 %** | Ecommerce (58%) | 21,3 % High |
| **C2 · Inactius en Risc d'Abandonament** | 237 | **11,8 %** | 616,14 € | 2,65 | 220,47 € | **248,4 dies** | 2,0 % | Ecommerce (57%) | **31,2 % High** |

### Perfil 1: VIPs Recurrents d'Alt Valor (C3)
- **Lectura empírica:** Són el motor econòmic de BiciTierra: representen el **66,4% de tota la facturació de la botiga** (Principi de Pareto, `evidencies/s4_grafic5_pareto_facturacio.png`). Compren cada mes (mediana 28 dies), gasten més de 2.800 € l'any i tenen molt poques devolucions.
- **Acció comercial:** Programa **Club BiciTierra VIP** (línia directa d'atenció, revisió anual de seguretat gratuïta i presentacions exclusives de novetats elèctriques).
- **KPI de comprovació:** Taxa de retenció $>92\%$ anual i increment del $+8\%$ en despesa a 12 mesos.

### Perfil 2: Ocasionals Estables de Tiquet Mitjà (C0)
- **Lectura empírica:** El grup més nombrós (40,4% de la comunitat). Compren cada 1-2 mesos amb **zero devolucions absolutes** (satisfacció total de producte, `evidencies/s4_grafic4_boxplots_variables_clau.png`).
- **Acció comercial:** Campanyes de *cross-selling* per correu amb recomanació de complements i accessoris (cascos, llums, ciclocomputadors) amb descompte creixent en la 4a comanda.
- **KPI de comprovació:** Incrementar el tiquet mitjà en un $+15\%$ i passar de 3,6 a 4,5 comandes anuals.

### Perfil 3: Freqüents amb Alta Devolució (C1)
- **Lectura empírica:** Compren sovint (4,9 comandes/any), però retornen el **30% de les seues comandes**, la immensa majoria en el canal online (`ecommerce` 58,3%). Concentren els costos logístics inversos de la botiga.
- **Acció comercial:** Guia interactiva de talles i compatibilitat a la web, xat tècnic pre-venda i servei gratuït d'ajust a les botigues físiques de la Safor/Ribera.
- **KPI de comprovació:** Reduir la taxa de devolució del $30\%$ a menys del $15\%$ en 6 mesos.

### Perfil 4: Inactius en Risc d'Abandonament (C2)
- **Lectura empírica:** Més de **8 mesos sense comprar (248 dies de mitjana)**, però tenen un tiquet històric respectable (220 €) i el major percentatge d'interès en servei mecànic (**31,2% High**, `evidencies/s4_grafic7_canal_i_servei_taller.png`).
- **Acció comercial:** Campanya de reactivació (*win-back*) *«Torna a rodar amb BiciTierra»*: cupó d'ajust gratuït de cadena i frens al taller i descompte en la posada a punt de temporada.
- **KPI de comprovació:** Aconseguir una taxa de reactivació del $20\%$ (comanda o visita de taller) en els 60 dies següents.

### Diferències entre perfils
- **VIPs i Ocasionals** es diferencien en el volum: 2.880 € i 8,45 comandes a l'any davant de 698 € i 3,63. Els dos tenen devolucions baixes (5% i 0%).
- **Ocasionals i Freqüents amb Alta Devolució** gasten quasi el mateix (698 € i 686 €) i la recència és semblant (52 i 56 dies). Es separen per les devolucions (0% davant de 30%) i pel tiquet (200 € davant de 148 €). Si només miràrem la despesa, no els distingiríem.
- **Inactius** es distingeixen per la recència: 248 dies sense comprar davant de 38–56 dies dels altres tres. Tenen un tiquet respectable (220 €) i el major interés en taller.

### Casos fronterers
- **Soroll de DBSCAN:** 171 clients (8,6%) no encaixen en cap zona densa. Per perfil: 96 en VIPs, 56 en Freqüents amb Alta Devolució, 19 en Inactius i cap en Ocasionals.
- **Despesa extrema:** els 15 clients que gasten més de 8.000 € a l'any són tots soroll i tots VIPs. Exemple: C00291 gasta 13.968,60 € amb 10 comandes i 21 dies de recència. Són molt diferents de la mitjana de VIPs (2.880 €), així que són un cas a banda i no un VIP típic.
- **Devolucions totals:** 39 dels 171 clients de soroll retornen la meitat o més de les comandes. Exemples: C00530 (2 comandes, 184 € i 100% de devolucions) i C00587 (1 comanda, 48 € i 100%). Pertanyen a Freqüents amb Alta Devolució, però amb poc volum no es pot saber si són un patró o un cas aïllat.
- **Solapament entre perfils:** la taxa de devolució dels Freqüents va de 0,14 a 1,00 (mediana 0,25) i la dels VIPs arriba a 0,36. Un client amb ~0,3 de devolucions pot caure en un perfil o en l'altre segons la resta de variables.

### Què hauria de comprovar l'empresa abans d'aplicar cada acció
- **Club VIP:** que el 66,4% de la facturació no depenga de molt pocs clients (els 15 que gasten més de 8.000 € són un cas a banda) i que el cost dels avantatges (revisió gratuïta i línia directa) compense. Convé provar-ho primer amb un grup reduït.
- **Cross-selling a Ocasionals:** que el descompte creixent en la 4a comanda augmente realment les comandes i no regale marge a clients que ja comprarien. Es compararia un grup amb la campanya i un altre sense.
- **Guia de talles per a Freqüents amb Alta Devolució:** que les devolucions vinguen realment de la talla o compatibilitat. Les dades no diuen el motiu de la devolució, així que primer caldria registrar-lo.
- **Win-back a Inactius:** que els 248 dies siguen abandonament real i no compres estacionals (una bici es compra cada molts anys). Caldria mirar el seu historial i provar la campanya amb una mostra abans d'estendre-la.

### Utilitat i límits
- **No hi ha una segmentació «correcta»:** els quatre perfils són útils perquè cadascun duu a una acció diferent, però en una altra execució o amb altres variables podrien eixir uns altres grups.
- **Separació moderada:** la silueta és de 0,247, així que els grups es toquen i hi ha clients de frontera. L'estabilitat sí és alta (ARI de 0,993 a 0,995), però això només diu que el resultat no depén de la llavor.
- **Dades sintètiques i una sola foto:** hi ha una data de tall (`snapshot_date`), així que no veiem com canvia un client amb el temps. Un client que ara és Inactiu pot haver comprat una sola vegada gran.
- **Clients i vendes no es poden unir:** no hi ha clau comuna, així que no podem dir quant de les vendes previstes ve de cada perfil.

---

## 9. Pipeline d'Assignació per a Nous Clients (`predict`)
S'ha implementat i verificat una funció reproduïble `assignar_segment_nou_client(nous_df)` que utilitza el `scaler` ajustat originalment per transformar les 5 variables i predir l'etiqueta de cluster sense cap fuga de dades (`data/derived/s4_customers_segmentats.csv`).
