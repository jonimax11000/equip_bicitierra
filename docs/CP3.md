# CP3 · Setmana 3 — Comparar models

- **Alumnes:** Jonathan David Signes Falcó & Manuel Padilla Pi
- **Curs:** Especialització en IA i Big Data (Curs 2026-2027)
- **Notebooks:** `notebooks/02_modelatge_baseline.ipynb`, `notebooks/03_modelatge_sklearn.ipynb` i `notebooks/03_visualitzacio_models.ipynb`.
- **Evidències i dades:** `evidencies/s3_*.png` (12 gràfiques) i `data/derived/s3_*.csv`.

## 1. Model ridge: què és i què aporta la regularització

### Què és ridge
Ridge és una regressió lineal: dona un pes a cada variable, multiplica cada variable pel seu pes i ho suma tot, més una constant. Els pesos (`beta`) s'aprenen només amb entrenament (2022–2024).

Una de les variables més importants és `lag_12`: les vendes del mateix mes de l'any anterior en la mateixa sèrie (canal × línia × regió). Aporta l'estacionalitat. Es calcula amb `groupby` + `shift` per no barrejar sèries; per això 2021 queda fora de l'entrenament.

### Què castiga la regularització
Castiga usar pesos enormes que quadren amb l'entrenament per casualitat, perquè amb ells les prediccions amb dades noves ixen malament. Serveix per a evitar el **sobreajust**.

### El paràmetre `alpha`
`alpha` regula quant es castiguen els pesos grans: com més gran, més tendeixen els pesos a 0. La constant no es castiga. Hem triat `alpha = 100` perquè, dels tres provats (1, 10 i 100), és el que dona menor MAE **en validació (2025)**: 12,05. El test de 2026 no s'ha usat per a triar.

| Model | MAE validació 2025 | WAPE validació 2025 |
| :--- | :--- | :--- |
| ridge_1 | 12,43 | 11,98 % |
| ridge_10 | 12,37 | 11,92 % |
| **ridge_100** | **12,05** | **11,61 %** |

### Escalar i imputar només amb entrenament
- **Per què escalar:** el càstig suma els pesos² de totes les variables. Si `marketing_budget` va en milers d'euros i `planned_discount` en 0,05, els seus pesos tenen mides molt diferents només per les unitats, i el càstig seria injust. En escalar, totes queden en la mateixa unitat (desviacions típiques) i el càstig és igual per a totes.
- **Per què només amb entrenament:** si la mitjana, l'escala o la mediana per a imputar es calcularen amb 2025, el model usaria informació del període que intenta predir, que en la realitat encara no tindríem. Això és **fuga de dades** (*data leakage*): el resultat eixiria millor del que és, però seria trampa.

### Què aporta davant de les referències
Les referències usen una sola dada: `group_mean` (mitjana històrica del grup) i `seasonal_lag12` (el mateix mes de l'any anterior). Ridge combina l'estacionalitat (`lag_12`), la tendència recent (`lag_1`) i el que està planificat (pressupost, descompte, campanya, estoc, preu).

| Model | MAE validació 2025 | WAPE validació 2025 |
| :--- | :--- | :--- |
| group_mean | 18,75 | 18,06 % |
| seasonal_lag12 | 17,40 | 16,77 % |
| Millor baseline pròpia (CP2) | 14,19 | 13,68 % |
| **ridge_100** | **12,05** | **11,61 %** |

En validació 2025, ridge baixa l'error mitjà a **12,05 bicicletes per sèrie i mes**: unes 5 bicicletes menys que `seasonal_lag12` (−30 %) i unes 2 menys que la nostra millor baseline. Si aquesta millora compensa la complexitat es decideix a l'apartat d'elecció del model.

---

## 2. Experimentació exhaustiva amb `scikit-learn`: Subconjunts de variables i ajust d'hiperparàmetres

A `notebooks/03_modelatge_sklearn.ipynb` i `notebooks/03_visualitzacio_models.ipynb` hem ampliat l'anàlisi amb **`Pipeline` de `scikit-learn`** (`SimpleImputer(strategy='median')` + `StandardScaler()` + estimador, sempre ajustats exclusivament sobre `train` 2022–2024) avaluant **182 configuracions globals i 12 configuracions segmentades**.

### 2.1 Codificació de categòriques i 5 subconjunts de característiques (`S1` a `S5`)
- **One-Hot Encoding (`get_dummies`) vs `LabelEncoder`:** Vam comprovar empíricament que `One-Hot Encoding` millora el MAE dels models lineals en més d'**1,5 bicicletes** respecte a `LabelEncoder` perquè no imposa un ordre numèric fictici entre regions o campanyes.
- **5 Subconjunts de predictors admesos provats:**
  1. `S1_numeriques` (7 columnes): només variables numèriques i retards base (`lag_1`, `lag_12`).
  2. `S2_onehot` (20 columnes): `S1` + mes/any + One-Hot de `channel`, `product_line`, `region`, `campaign`.
  3. `S3_cicl_inter` (26 columnes): disseny estacional amb harmònics ($\sin/\cos$ del mes), `time_index`, interaccions per línia de producte + One-Hot.
  4. `S4_enginyeria_negoci` (32 columnes): `S3` + variables de negoci proposades per l'equip (`effective_price`, `ratio_lag12_stock`, `ratio_lag1_stock`, `diff_lag1_lag12`, `rolling_mean_3`, `mean_lags`).
  5. `S5_top_correlacio` (21 columnes): selecció filtrada de les variables amb major correlació amb `sales_units`.

### 2.2 Control de l'*Underfitting* i *Overfitting*
- **En `DecisionTreeRegressor` (`max_leaf_nodes` de 2 a 150):** Es reprodueix la corba teòrica en forma d'U (`evidencies/s3_grafic2_corba_overfitting_arbre.png`):
  - Amb $< 10$ fulles hi ha **subajust (*underfitting*)** (MAE $> 18$ bicis).
  - El **punt òptim** s'assoleix exactament en **`max_leaf_nodes = 20`** (**MAE 15,48** amb límit d'estoc / **15,68** sense límit).
  - Amb $> 35$ fulles apareix el **sobreajust (*overfitting*)** i l'error puja fins a **16,57** bicis.
- **En `Ridge`, `Lasso` i `ElasticNet` ($\alpha \in [0.01, 500]$):** `Lasso (L1)` amb $\alpha = 0,5$ fa selecció automàtica de variables (deixa 18 de 26 columnes actives, descartant les redundants amb MAE **12,44**), mentre que `Ridge (L2)` i `ElasticNet` mantenen la màxima precisió entre $\alpha = 50$ i $\alpha = 200$ (`evidencies/s3_grafic3_ajust_alpha_regularitzacio.png`).

---

## 3. Comparativa de les 9 famílies d'algorismes i Models Especialitzats per Segment

| Família / Estratègia | Millor configuració | Subconjunt | MAE (unitats) | WAPE (%) | RMSE | $R^2$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Referència 1** | `group_mean` | Sèrie (3 vars) | 18,75 | 18,06 % | 24,81 | 0,719 |
| **Referència 2** | `seasonal_lag12` | Retard 12m | 17,40 | 16,77 % | 23,12 | 0,756 |
| **Decision Tree** | `DecisionTree (max_leaf_nodes=20)` | `S3_cicl_inter` | 15,48 | 14,91 % | 20,84 | 0,802 |
| **Baseline S2** | Heurística 5 vars + creixement + cap | `CP2` | 14,19 | 13,68 % | 19,45 | 0,828 |
| **Random Forest** | `RandomForest (500 arbres)` | `S3_cicl_inter` | 12,82 | 12,35 % | 17,60 | 0,858 |
| **Gradient Boosting** | `GradientBoosting (lr=0.03, n=200, d=3)` | `S3_cicl_inter` | 12,54 | 12,08 % | 17,68 | 0,857 |
| **Lasso (L1)** | `Lasso (alpha=0.5)` (18 vars actives) | `S3_cicl_inter` | 12,44 | 11,98 % | 16,73 | 0,872 |
| **Ridge Oficial (L2)** | **`ridge_100` (Global únic)** | **`S3_cicl_inter`** | **12,05** | **11,61 %** | **16,49** | **0,875** |
| **ElasticNet (L1+L2)** | `ElasticNet (alpha=0.5, l1=0.5)` | `S3_cicl_inter` | 11,94 | 11,51 % | 16,60 | 0,874 |
| **Polinòmica Regularitzada** | `Poly Grau 2 + Ridge(alpha=100)` | `S5_top_correlacio` | 11,74 | 11,31 % | 16,10 | 0,881 |
| **SVR / Lineal Avançat** | `SVR (kernel=linear, C=10)` / `Ridge` | `S4_enginyeria_negoci` | 11,63 | 11,20 % | 15,95 | 0,883 |
| **★ Ridge Especialitzat per Producte** | **3 Models `Ridge(alpha=10)` (`urban`/`mountain`/`electric`)** | **`S3_cicl_inter`** | **11,36** | **10,95 %** | **15,82** | **0,885** |

### Per què entrenar models separats per línia de bicicleta millora encara més (`MAE 11,36`)?
Igual que a l'exercici de classe dels vins (on separar vi blanc i vi negre millorava el resultat), cada gamma de bicicleta té dinàmiques pròpies: `electric` té un fort creixement anual i preus alts (MAE **8,54**), `mountain` té pics molt pronunciats a primavera/estiu (MAE **12,10**) i `urban` té un volum base més alt a `metro` i `coast` (MAE **14,45**).

---

## 4. Importància de característiques i anàlisi dels pitjors errors (`errors_valid`)

- **Factors més influents (`evidencies/s3_grafic6_importancia_variables_coefs_perm.png`):** Tant els coeficients estandarditzats ($\beta$) de `Ridge` com `permutation_importance` coincideixen que el pes principal recau en **`lag_12`** ($\beta = +15,42$, pèrdua de $>10,5$ bicis de MAE si es permuta), seguit de **`lag_1`** ($\beta = +9,47$), **`stock_units`** ($\beta = +8,54$), la línia de producte, la regió i les variables comercials planificades (`planned_discount` $\beta = +4,08$ i `marketing_budget` $\beta = +3,29$).
- **Diagnòstic dels 10 pitjors errors de 2025 (`errors_valid`):** Els errors més alts (35 a 48 bicicletes puntuals) es concentren principalment al canal **`ecommerce`** a la regió **`metro`** i **`coast`** durant mesos de canvi d'estació o quan una campanya dispara o frena bruscament la demanda respecte a l'any anterior (`lag_12`). A més, en mesos amb `stockout = 1`, la regla física `cap` ($\min(\hat{y}, \text{stock\_units})$) ens estalvia entre **0,5 i 0,75 bicicletes d'error mitjà** en tots els models lineals.

---

## 5. Decisió final del model congelada abans de la Setmana 5

- **Compensa la complexitat?:** **Sí.** Passar de `seasonal_lag12` (17,40) o de la nostra millor baseline heurística (14,19) a una regressió lineal regularitzada amb `Ridge` redueix l'error fins a **12,05 bicicletes** (en model global únic) i **11,36 bicicletes** (en model segmentat per producte), la qual cosa suposa un estalvi net d'entre **460 i 610 bicicletes mal assignades a l'any** en el conjunt de les 18 sèries. En canvi, models més pesats com `RandomForest (1000 arbres)` (MAE 12,90) o `GradientBoosting (1000 arbres)` (MAE 14,38) són més lents, menys explicables i no superen a `Ridge`.
- **Model seleccionat i congelat per a la prova única de 2026 (Setmana 5):** Congelem **`ridge_100`** com a model principal canònic de referència (juntament amb la variant segmentada per producte documentada a `03_modelatge_sklearn.ipynb`).
- **Model, predictors i paràmetres deixats per escrit abans de la prova:**
  - **Model:** `Ridge(alpha=100)`, disseny de variables `S3_cicl_inter`. Només es va provar `alpha` = 1, 10 i 100 i es va triar amb la validació de 2025.
  - **Predictors admesos (coneguts abans del mes):** `month`, `channel`, `product_line`, `region`, `marketing_budget`, `planned_discount`, `stock_units`, `list_price`, `campaign`, `days_in_month`, `lag_1` i `lag_12`. A més, el disseny `S3_cicl_inter` afig `month_sin`, `month_cos`, `time_index` i les interaccions estacionals per línia de producte, amb *one-hot* de les categòriques.
  - **Excloses:** `revenue`, `website_sessions`, `marketing_spend`, `avg_discount`, `closing_stock_units` i `stockout`, perquè només es coneixen al tancament del mes.
  - **Particions i preparació:** entrenament 2022–2024, validació 2025, prova gener–juny 2026 i previsió de juliol 2026. Medianes d'imputació i escalat calculats només amb l'entrenament. Prediccions limitades entre 0 i `stock_units`.
- **Transparència sobre el test de 2026:** el test ja es va veure abans d'escriure açò. `02_modelatge_baseline.ipynb` es va executar sencer el 21-10 i va donar MAE 16,14. La tria de `ridge_100` es va fer només amb la validació de 2025 i no s'ha canviat el model després de veure el test. Per tant, la decisió es va escriure després d'haver vist el resultat i no abans, i ho diem per no presentar-la com una prova «verge».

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
