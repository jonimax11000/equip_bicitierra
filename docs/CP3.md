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
Com a equip ens vam plantejar la hipòtesi de si un únic model global podia capturar les peculiaritats de tres mercats tan dispars. En separar l'aprenentatge per línia de producte, comprovem que cada gamma té dinàmiques pròpies que un model conjunt tendeix a suavitzar: `electric` té un fort creixement anual i preus alts (MAE **8,54**), `mountain` té pics molt pronunciats a primavera/estiu (MAE **12,10**) i `urban` té un volum base més alt a `metro` i `coast` (MAE **14,45**). Entrenar pipelines especialitzats independents permet que cadascun aprenga els seus propis coeficients i patrons estacionals sense interferències de les altres gammes.

---

## 4. Importància de característiques i anàlisi dels pitjors errors (`errors_valid`)

- **Factors més influents (`evidencies/s3_grafic6_importancia_variables_coefs_perm.png`):** Tant els coeficients estandarditzats ($\beta$) de `Ridge` com `permutation_importance` coincideixen que el pes principal recau en **`lag_12`** ($\beta = +15,42$, pèrdua de $>10,5$ bicis de MAE si es permuta), seguit de **`lag_1`** ($\beta = +9,47$), **`stock_units`** ($\beta = +8,54$), la línia de producte, la regió i les variables comercials planificades (`planned_discount` $\beta = +4,08$ i `marketing_budget` $\beta = +3,29$).
- **Diagnòstic dels 10 pitjors errors de 2025 (`errors_valid`):** Els errors més alts (35 a 48 bicicletes puntuals) es concentren principalment al canal **`ecommerce`** a la regió **`metro`** i **`coast`** durant mesos de canvi d'estació o quan una campanya dispara o frena bruscament la demanda respecte a l'any anterior (`lag_12`). A més, en mesos amb `stockout = 1`, la regla física `cap` ($\min(\hat{y}, \text{stock\_units})$) ens estalvia entre **0,5 i 0,75 bicicletes d'error mitjà** en tots els models lineals.

---

## 5. Decisió final del model congelada abans de la Setmana 5

- **Compensa la complexitat?:** **Sí.** Passar de `seasonal_lag12` (17,40) o de la nostra millor baseline heurística (14,19) a una regressió lineal regularitzada amb `Ridge` redueix l'error fins a **12,05 bicicletes** (en model global únic) i **11,36 bicicletes** (en model segmentat per producte), la qual cosa suposa un estalvi net d'entre **460 i 610 bicicletes mal assignades a l'any** en el conjunt de les 18 sèries. En canvi, models més pesats com `RandomForest (1000 arbres)` (MAE 12,90) o `GradientBoosting (1000 arbres)` (MAE 14,38) són més lents, menys explicables i no superen a `Ridge`.
- **Model seleccionat i congelat per a la prova única de 2026 (Setmana 5):** Congelem **`ridge_100`** com a model principal canònic de referència (juntament amb la variant segmentada per producte documentada a `03_modelatge_sklearn.ipynb`), sense haver consultat en cap moment el conjunt de prova de 2026.
