# Guía de Estudio y Preparación de Defensa — BiciTierra Market

> **Qué es este documento:** No es la memoria formal ni el guion de la defensa (10 min de exposición + 10 min de ejecución). Es vuestra **chuleta maestra de estudio y auditoría técnica**: resume todo el proyecto, indica **qué archivo exacto demuestra cada afirmación**, en **qué orden se ejecutan los notebooks** para reproducirlo todo desde cero, y cómo responder a **21 preguntas de un tribunal exigente** que no se fía de que el trabajo sea vuestro.

---

## 1. Mapa del Repositorio y Qué Demuestra Cada Fichero

### 1.1 Datos originales (Intocables — `data/originals/`)
* `data/originals/sales_history.csv`: **1.188 filas** = 18 series (`2 channels × 3 product_lines × 3 regions`) × 66 meses continuos (`2021-01` a `2026-06`).
* `data/originals/customers.csv`: **2.000 clientes** (fotografía estática a `2026-06-30`). **Muestra sintética independiente**: NO existe clave transaccional para cruzar fila a fila con ventas.
* `data/originals/sales_forecast_input.csv`: **18 filas** con las variables planificadas antes del mes de **julio de 2026 (`2026-07`)**.
* *(Los ficheros `* copy.csv` en `data/originals/` son copias de respaldo locales).*

### 1.2 Documentación y Trazabilidad (`docs/`)
* [CP1.md](CP1.md): Preguntas de negocio, 2 hipótesis, auditoría inicial de calidad y nulos (Semana 1).
* [CP2.md](CP2.md): Limpieza, continuidad de las 18 series, creación de `lag_1`/`lag_12`, tabla de admitidos/excluidos y 124 baselines en validación temporal 2025 (Semana 2).
* [CP3.md](CP3.md): **Parte I** = modelado `scikit-learn` actualizado al split 80/20 estratificado (Semana 3); **Parte II** = segmentación K-Means `k=4`, ARI, DBSCAN y 4 perfiles con KPIs (Semana 4).
* [decisions.md](decisions.md): Decisiones **D1 a D12** con situación, alternativas descartadas y prueba (incluye **D12** explicando el cambio de partición en S3+).
* [memoria.md](memoria.md) + [Memoria_BiciTierra_Manuel_Jonathan.docx](Memoria_BiciTierra_Manuel_Jonathan.docx) / [.pdf](Memoria_BiciTierra_Manuel_Jonathan.pdf): Memoria ejecutiva de 15 páginas generada por [src/generar_memoria_word.py](../src/generar_memoria_word.py) y [src/generar_diagramas_memoria.py](../src/generar_diagramas_memoria.py).
* [guion_presentacion.md](guion_presentacion.md): Guion de la defensa: 10 min de exposición (incluye herramientas usadas y descartadas) + 10 min de ejecución en directo, repartido entre Jonathan y Manuel.

### 1.3 Datos derivados y Evidencias (`data/derived/` i `evidencies/`)
* **De S2 (Histórico CP2):** `particions.csv`, `predictors_admesos.csv`, `baseline_resultats.csv`, `powerbi_ranking_baselines_complet.csv`, `powerbi_prediccions_val_2025.csv`, `powerbi_serie_temporal_2021_2025.csv`, y gráficas `s2_*`.
* **De S3 (Split 80/20):** `s3_model_seleccionat.json` (contrato congelado del modelo ganador), `s3_comparativa_sklearn_completa.csv` (187 modelos globales), `s3_comparativa_segmentats.csv` (14 segmentados), `s3_corba_overfitting_arbres.csv`, `s3_corba_regularitzacio_alpha.csv`, `s3_importancia_variables.csv`, `s3_prediccions_test_split_models.csv`, y gráficas `s3_grafic1..13.png`.
* **De S4 (Clustering):** `s4_customers_segmentats.csv`, `s4_k_metrics_elbow_silhouette.csv`, `s4_perfils_clusters_resum.csv`, `s4_preferencies_per_segment.csv`, y gráficas `s4_grafic1..9.png`.
* **De S5 (Prueba 2026, XAI y Julio):** `s5_comparativa_test_2026.csv`, `s5_avaluacio_test_2026.csv`, `s5_shap_importancies_global.csv`, `s5_previsio_juliol_2026.csv`, y gráficas `s5_grafic1..9.png`.
* **De S6 (Power BI):** `data/derived/powerbi_model_bicitierra.xlsx` (hojas `ventas`, `prevision_julio`, `segmentos`), `evidencies/BiciTierra_Informe.pbix`, capturas `s6_*.png` y guion visual `evidencies/_index.md`.

---

## 2. Qué Notebooks Ejecutar y En Qué Orden Exacto

> **Regla importante:** Todos los notebooks principales leen desde `../data/originals/` y escriben en `../data/derived/` y `../evidencies/`. Si un profesor pide reproducir el proyecto completo desde cero, se ejecutan **estos 10 notebooks en este orden** dentro de `.equip_biciterra_venv`:

| Orden | Notebook | Semana | Qué hace y qué ficheros genera |
| :---: | :--- | :---: | :--- |
| **1** | `notebooks/01_EDA_equipo.ipynb` | S1 (CP1) | Auditoría de `sales_history.csv` y `customers.csv` (duplicados=0, nulos, 15 `stockout` mal etiquetados, reconstrucción `annual_spend`) + genera `s1_*.png`. |
| **2** | `notebooks/02_preparacio_baseline.ipynb` | S2 (CP2) | Calcula `lag_1` y `lag_12`, genera `particions.csv` y `predictors_admesos.csv`, ejecuta **124 baselines**, prueba la fuga con `stockout`, y exporta `baseline_resultats.csv` + `powerbi_*.csv` + `s2_*.png`. *(Se mantiene intacto como histórico CP2).* |
| **3** | `notebooks/prova_visualitzacio.ipynb` | S2 | Diagnóstico visual de las 8 iteraciones de baseline y errores por dimensión (`s2_graella_8_scatterplots.png`, `s2_scatter_prova1..8.png`, `s2_grafic_*.png`). |
| **4** | `notebooks/02_modelatge_baseline.ipynb` | S3 | Versión ligera en NumPy con el **nuevo split 80/20 estratificado (`random_state=42`)**: referencias `group_mean`, `seasonal_lag12`, Ridge ($\alpha \in \{1, 10, 100\}$), comprobación en 2026 y julio reentrenado. |
| **5** | `notebooks/03_modelatge_sklearn.ipynb` | S3 | **Núcleo del modelado supervisado (split 80/20 estratificado por `serie`)**: compara `LabelEncoder` vs `OneHot`, diseña `S1–S5`, curvas de árbol/regularización, **187 modelos globales + 14 segmentados**, aplica regla lineal + menor RMSE y guarda **`s3_model_seleccionat.json`** y los `s3_*.csv`. |
| **6** | `notebooks/03_visualitzacio_models.ipynb` | S3 | Lee los `s3_*.csv` y `s3_model_seleccionat.json` para generar los **13 gráficos `s3_grafic1..13.png`** (incluye bootstrap mensual de MAE). |
| **7** | `notebooks/04_segmentacio_clients.ipynb` | S4 (CP3) | Limpia `customers.csv`, escala 5 variables RFM, evalúa `k=2..7`, ajusta **K-Means `k=4`**, verifica ARI con 5 semillas, contrasta con **DBSCAN**, proyecta PCA 2D, define `assignar_segment_nou_client()` y guarda `s4_*.csv` + `s4_grafic1..2.png`. |
| **8** | `notebooks/04_visualitzacio_clusters.ipynb` | S4 (CP3) | Genera los **9 gráficos de segmentación `s4_grafic1..9.png`** (codo/silueta, PCA, RFM 3D/dispersión, boxplots, Pareto, siluetas individuales, taller, DBSCAN). |
| **9** | `notebooks/05_prova_final_i_previsio.ipynb` | S5 | Lee `s3_model_seleccionat.json`, evalúa **una sola vez** sobre `prova_2026` (`108` filas), calcula **SHAP** y **LIME**, reentrena con `2022–2026` (`972` filas) para **julio 2026** y genera `s5_*.csv` + `s5_grafic9_error_per_mes_i_campanya.png`. |
| **10** | `notebooks/05_visualitzacio_xai_i_previsio.ipynb` | S5 | Genera los **8 gráficos `s5_grafic1..8.png`** (comparativa 80/20/2026, trayectoria continua, calibración/residuos, SHAP global/local, LIME, tensión de stock en julio). |

**Notebooks de soporte / plantillas que NO forman parte de la ejecución principal:**
`01_eda.ipynb`, `setmana1.ipynb` y `03_segmentacio.ipynb` (plantillas o versiones preliminares de trabajo; no generan las salidas finales).

**Comando para ejecutar todo en bloque (sin errores):**
```bash
for nb in 01_EDA_equipo 02_preparacio_baseline prova_visualitzacio 02_modelatge_baseline 03_modelatge_sklearn 03_visualitzacio_models 04_segmentacio_clients 04_visualitzacio_clusters 05_prova_final_i_previsio 05_visualitzacio_xai_i_previsio; do
  .equip_biciterra_venv/bin/jupyter nbconvert --to notebook --execute --inplace "notebooks/${nb}.ipynb"
done
```

---

## 3. Resumen Técnico Completo del Proyecto (Lo que Debéis Dominar)

### 3.1 Semana 1 · Auditoría de Datos y Reglas de Oro (`01_EDA_equipo.ipynb`, `CP1.md`)
* **Estructura de ventas:** 18 series (`2 canals × 3 productes × 3 regions`) × 66 meses (`2021-01` a `2026-06`) = **1.188 filas**, **0 duplicados** de clave primaria y **0 huecos temporales**.
* **Valores nulos reales (`null ≠ 0`):**
  * En `sales_history.csv`: `avg_discount` (24), `marketing_spend` (18), `website_sessions` (18), `marketing_budget` (12), `planned_discount` (12). **Nunca** ponemos `0` donde falta un dato: un descuento vacío es falta de registro, no 0%.
  * En `customers.csv`: `age` (20), `days_since_last_order` (20), `annual_spend` (30). Descubrimos la relación exacta `annual_spend = avg_order_value × orders_last_12m`, recuperando los **30 nulos al céntimo** sin inventar datos.
* **Incoherencia detectada en stockouts:** **15 filas** tienen `closing_stock_units == 0` pero `stockout == 0` (si acabas con 0 bicis, hubo rotura). Además verificamos que `sales_units > stock_units` ocurre **0 veces**: la venta real está **censurada** por el stock disponible (`venda <= stock_units`).
* **Independencia de tablas:** `customers.csv` y `sales_history.csv` son dos muestras sintéticas sin ID común. Está prohibido hacer `merge`/`join` fila a fila.

### 3.2 Semana 2 · Retardos, Anti-Fuga y Baselines (`02_preparacio_baseline.ipynb`, `CP2.md`)
* **Cálculo de retardos:** `df.sort_values(['channel', 'product_line', 'region', 'month'])` y luego `groupby(...).shift(1)` / `.shift(12)` para no mezclar series ni mirar el futuro.
* **Exclusión de 2021:** Las primeras 12 filas de cada serie (2021 completo = **216 filas**) quedan con `lag_12 = NaN`. Al hacer `dropna(subset=['lag_1', 'lag_12'])`, nos quedamos con **972 filas utilizables** (`864` de `2022–2025` + `108` de `2026`).
* **Corte de conocimiento día 1 de mes (`predictors_admesos.csv`):**
  * **Admitidos (12):** `month`, `channel`, `product_line`, `region`, `stock_units`, `marketing_budget`, `planned_discount`, `list_price`, `campaign`, `days_in_month`, `lag_1`, `lag_12`.
  * **Excluidos (6, conocidos solo a cierre):** `revenue`, `website_sessions`, `marketing_spend`, `avg_discount`, `closing_stock_units`, `stockout`.
* **Comprobación de CP2 (validación temporal 2025 histórica):** De 124 baselines combinatorias, la mejor fue la combinación de 5 variables (`channel + product_line + region + campaign + month`) + tendencia de producto (+4,7% anual en eléctricas) + regla `cap = min(pred, stock_units)`, obteniendo **MAE 14,19** (WAPE **13,68%**) frente a `seasonal_lag12` (18,94 en CP2 sobre lag_12 puro / 17,40 con cap) y `group_mean` regional (20,28 / 18,75).

### 3.3 Semana 3 · Cambio de Partición (D12) y Modelado `scikit-learn` (`03_modelatge_sklearn.ipynb`, `CP3.md`)
* **Cambio metodológico S3+ (`D12`):** Siguiendo indicación del profesorado, a partir de S3 el bloque `2022–2025` (**864 filas**) se divide con:
  ```python
  train, test = train_test_split(pool, test_size=0.2, random_state=42, stratify=pool['serie'])
  ```
  Esto deja **691 filas en `train` (80%)** y **173 filas en `test` (20%)**, manteniendo `2026-01..2026-06` (**108 filas**) reservado hasta S5. *(Los imputadores `SimpleImputer(strategy='median')` y `StandardScaler()` dentro del `Pipeline` se ajustan únicamente con las 691 filas de `train`).*
* **Recálculo de referencias en el nuevo Test 20% (173 filas):**
  * `group_mean` (aprendido en `train` 80%): **MAE 14,276**, WAPE **14,709%**, RMSE **19,661**, $R^2$ **0,812**.
  * `seasonal_lag12`: **MAE 13,757**, WAPE **14,174%**, RMSE **18,339**, $R^2$ **0,837**.
* **Ingeniería de variables (5 subconjuntos `S1`–`S5`):**
  * `S1_numeriques` (7 cols) → base numérica.
  * `S2_onehot` (22 cols) → añade One-Hot (`One-Hot` supera a `LabelEncoder` en 0,18–0,20 bicis en modelos lineales).
  * `S3_cicl_inter` (29 cols) → armónicos `sin`/`cos` del mes, `time_index` e interacciones estacionales por producto.
  * `S4_enginyeria_negoci` (35 cols) → `effective_price`, ratios demanda/stock, `diff_lag1_lag12`, `rolling_mean_3`, `mean_lags`.
  * **`S5_top_correlacio` (20 cols)** → `lag_12`, `lag_1`, `stock_units`, `planned_discount`, `marketing_budget`, `month_sin`, `month_cos` + One-Hot de `channel`, `product_line`, `region`, `campaign` (elimina colinealidad y ruido).
* **Ajuste y comparación (187 modelos globales + 14 segmentados):**
  * Árboles (`DecisionTreeRegressor`, curva U en `s3_grafic2`): subajuste con `<10` hojas (MAE `14,90–19,59`), óptimo en **`max_leaf_nodes = 33`** (MAE **13,16**), sobreajuste por encima de 35 hasta **15,06** (`15,70` sin podar). `RandomForest` queda en **10,576** y `GradientBoosting` en **10,082**.
  * **Regla de selección canónica (celda 24):** Entre modelos lineales directamente interpretables (`Ridge`, `Lasso`, `ElasticNet`, `Lineal OLS`) con `MAE <= min_MAE + 0,10` (siendo el mínimo nominal `Poly Grau 2 + Ridge(100)` con MAE **9,686** y RMSE **13,575**), elegimos el de **menor RMSE**.
  * **Modelo canònic seleccionat (`s3_model_seleccionat.json`):** **`Ridge (alpha=200)` sobre `S5_top_correlacio`** → **MAE 9,711**, **WAPE 10,005%**, **RMSE 13,173** (el menor de los 187 modelos) y **$R^2 = 0,916$**.
  * **Segmentado por producto (`3 Ridge alpha=50` sobre `S3_cicl_inter`):** MAE **9,552**, WAPE **9,842%**, RMSE **13,392**. Un *bootstrap* mensual (1.000 remuestras, `s3_grafic13`) da una diferencia `global − segmentat` de `+0,24` con **IC95% = `[-0,53, +0,96]`**: incluye el 0, así que la mejora no es significativa y mantenemos el modelo único.
  * La regla física `cap` ($\min(\hat{y}, \text{stock\_units})$) ahorra **1,568 bicis** de MAE en `Ridge (alpha=200)` (`11,279` bruto vs `9,711` con cap).

### 3.4 Semana 4 · Segmentación K-Means de Clientes (`04_segmentacio_clients.ipynb`, `CP3.md`)
* **Variables usadas (5):** `days_since_last_order` (Recencia), `orders_last_12m` (Frecuencia), `annual_spend` (Monetario), `returns_ratio` (Devoluciones), `tenure_months` (Antigüedad), todas escaladas con `StandardScaler`.
* **Excluidas:** `customer_id`, `snapshot_date`, y **`avg_order_value`** de la geometría (redundancia exacta: `annual_spend = avg_order_value × orders_last_12m`).
* **Elección de `k = 4`:** Codo en inercia `5.494,4` (-30,1% respecto a `k=2`), silueta `0,247`, estabilidad entre 5 semillas `ARI = 0,993–0,995`, PCA 2D explica **54,8%** de la varianza. Contrastado con **DBSCAN (`eps=0.9, min_samples=8`)**, que marca **171 clientes (8,6%)** como ruido extremo (ej. gastos $>8.000$ € o devoluciones del 100%).
* **4 Perfiles (`s4_perfils_clusters_resum.csv`):**
  1. **VIPs Recurrents d'Alt Valor (C3):** **637** clientes (**31,9%**), **66,4%** de la facturación (`Pareto`), 2.880,44 €/año, 8,45 pedidos, recencia 38,5 días → *Club VIP* (KPI: retención $>92\%$).
  2. **Ocasionals Estables de Tiquet Mitjà (C0):** **807** clientes (**40,4%**), **20,4%** facturación, 698,38 €/año, **0,0% devoluciones** → *Cross-selling* de accesorios (KPI: pasar de 3,6 a 4,5 pedidos/año).
  3. **Freqüents amb Alta Devolució (C1):** **319** clientes (**16,0%**), **7,9%** facturación, **30,0% devoluciones** (ecommerce 58%) → Guía de tallas y chat técnico (KPI: bajar devoluciones de 30% a $<15\%$).
  4. **Inactius en Risc d'Abandonament (C2):** **237** clientes (**11,8%**), **5,3%** facturación, **248,4 días** sin comprar, mayor interés en taller (**31,2% High**) → Campaña *win-back* con ajuste gratis en taller (KPI: 20% reactivación en 60 días).

### 3.5 Semana 5 · Prueba Final 2026, XAI y Previsión Julio 2026 (`05_prova_final_i_previsio.ipynb`, `D11`)
* **Evaluación única sobre `prova_2026` (`2026-01`..`2026-06`, 108 filas, modelo congelado):**
  * **`Ridge (alpha=200)` [`S5`]:** **MAE 14,403**, **WAPE 12,079%**, **RMSE 19,963**, **$R^2 = 0,857$**.
  * Bate a `group_mean` (**MAE 25,790**, **-44,2%**) y `seasonal_lag12` (**MAE 21,241**, **-32,2%**).
  * **Sesgo residual:** Las ventas medias suben a **119,24** (vs 100,57 en train 80%) y el modelo predice 107,79 → sesgo `real - pred = +11,45` bicis (71,3% por debajo del real). Se concentra en abril (**MAE 21,67**, sesgo `+21,36`) y mayo (**MAE 17,86**, sesgo `+16,27`) por la campaña `spring` (**MAE 22,72** vs **13,16** sin campaña).
  * **2 peores errores (`s5_avaluacio_test_2026.csv`):** `2026-04 ecommerce urban metro` (328 reales vs 232,1 pred., error **95,9**, `stockout=0`, campaña `spring`) y `2026-02 ecommerce mountain metro` (158 reales vs 119,1 pred., error **38,9**, `stockout=0`, sin campaña). 7 de los 10 peores errores son de `metro` y 7 de `urban`.
* **Explicabilitat (XAI):**
  * **SHAP (`LinearExplainer`):** Valor base **102,72**, aditividad exacta (error `0,00000000`). Top 3 globales (`|SHAP|`): **`stock_units` (10,523)**, **`lag_1` (7,153)**, **`lag_12` (6,620)**.
  * **LIME:** Para el pico `2026-04 ecommerce urban metro`, fidelidad local moderada **$R^2 = 0,660$** (sirve de apoyo visual, pero en un modelo lineal es más fiable leer SHAP y los $\beta$ exactos).
* **Previsión oficial para Julio 2026 (`s5_previsio_juliol_2026.csv`):**
  * Reentrenamiento del mismo pipeline `Ridge (alpha=200)` [`S5`] con **todo el histórico conocido `2022-01..2026-06` (972 filas)**.
  * Balance global: stock **2.951**, demanda estimada **2.513,1** (ocupación **85,2%**), previsión censada **2.467** bicis (**46,1** ventas potencialmente perdidas por rotura).
  * **4 ruptures ($\ge 100\%$):** `store|electric|inland` (**139,1%**, 62,6 vs 45), `store|mountain|metro` (**126,0%**, 136,1 vs 108), `store|urban|inland` (**101,8%**, 114,0 vs 112), `store|mountain|coast` (**100,1%**, 136,2 vs 136).
  * **5 alertas ($90\text{–}99,9\%$):** `ecommerce|urban|inland` (99,6%), `ecommerce|electric|inland` (94,4%), `ecommerce|mountain|inland` (93,2%), `ecommerce|electric|coast` (92,2%), `store|electric|metro` (92,1%).
  * Mayor holgura: `ecommerce|electric|metro` (**63,5%**, 115,0 vs 181, ~66 bicis de margen). Los traslados propuestos se hacen **dentro de la misma línea de producto**.

---

## 4. Interrogatorio del Profesor Escéptico (21 Preguntas Difíciles y Cómo Responderlas)

### Pregunta 1: «En `data/derived/particions.csv` pone 2021–2024 / 2025 / 2026, pero en `03_modelatge_sklearn.ipynb` usáis `train_test_split` 80/20. ¿Os habéis hecho un lío o lo ha generado una IA sin mirar?»
* **Respuesta:** No es un error. En Semana 2 (`02_preparacio_baseline.ipynb`, `CP2.md`) aplicamos una partición temporal estricta `2022–2024` / `2025` y dejamos `particions.csv` y `CP2` intactos como registro histórico. A partir de Semana 3 (`D12` en [decisions.md](decisions.md)), siguiendo vuestra indicación de usar `train_test_split` con semilla fija `random_state=42` en `scikit-learn`, pasamos al split 80/20 estratificado sobre `2022–2025` (691/173 filas), dejando `2026` (108 filas) reservado para S5.
* **Dónde se ve:** `docs/decisions.md` (D2 vs D12), `notebooks/02_preparacio_baseline.ipynb` vs `notebooks/03_modelatge_sklearn.ipynb` celda 5.

### Pregunta 2: «La fórmula de clase era `train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)`. ¿Por qué en vuestro código pone `stratify=pool['serie']`?»
* **Respuesta:** Porque en un problema de **regresión** con una variable objetivo continua (`sales_units`, con cientos de valores distintos y muchos con una sola aparición), `stratify=y` en `scikit-learn` lanza un `ValueError` ("The least populated class in y has only 1 member"). Estratificar por `pool['serie']` (`channel|product_line|region`, 18 grupos equilibrados de 48 meses cada uno en `2022–2025`) es lo más correcto técnicamente porque garantiza que todas las tiendas, canales y productos estén representados exactamente al 80/20.
* **Dónde se ve:** `notebooks/03_modelatge_sklearn.ipynb` celda 5 y `docs/CP3.md` apartado 1.

### Pregunta 3: «Si hacéis un split aleatorio en `2022–2025`, ¿no estáis mezclando pasado y futuro? ¿No hay data leakage ahí?»
* **Respuesta honesta:** Sí, dentro del bloque `2022–2025` el split aleatorio mezcla meses de distintos años (por ejemplo, puede entrenar con diciembre 2025 y evaluar abril 2025), por eso es una partición interna de comparación de modelos pedida para el ejercicio con `scikit-learn`. Aun así, controlamos tres cosas para evitar trampas: (1) `lag_1` y `lag_12` se calculan antes respetando el orden temporal estricto de cada serie, (2) ninguna variable post-mes (`revenue`, `stockout`, etc.) entra al modelo, y (3) la prueba verdaderamente futura y aislada es `prova_2026` (`2026-01..2026-06`), que **no entra en el pool** ni se toca hasta S5.

### Pregunta 4: «¿Por qué excluís el año 2021 de los modelos de `scikit-learn`?»
* **Respuesta:** Tres motivos: (1) el predictor `lag_12` necesita mirar 12 meses atrás, y como el dataset empieza en `2021-01`, las **216 filas de 2021** tienen `lag_12 = NaN`; (2) no rellenamos esos `NaN` con `0` (`null ≠ 0`) ni con medianas inventadas en un predictor clave; y (3) 2021 no se desperdicia: aporta los valores reales de `lag_12` para todo el año 2022, y además en CP2 (`D6`) vimos que 2021 era un año atípico de arranque.
* **Dónde se ve:** `notebooks/03_modelatge_sklearn.ipynb` celda 5 y `docs/CP2.md` apartado 2.

### Pregunta 5: «Vuestro CSV `s3_comparativa_sklearn_completa.csv` dice que el mejor MAE es `Poly Grau 2 + Ridge(100)` (`9,686`). ¿Por qué elegisteis `Ridge (alpha=200)` (`9,711`) y no ese, ni tampoco el segmentado por producto (`9,552`)?»
* **Respuesta:** Por una regla explícita y transparente definida en la celda 24 de `03_modelatge_sklearn.ipynb`: entre los modelos **lineales directamente interpretables** (`Ridge`, `Lasso`, `ElasticNet`, `Lineal OLS`) que estén dentro de un margen de `+0,10` bicis respecto al mínimo nominal, elegimos el de **menor RMSE** (penaliza errores grandes). `Ridge (alpha=200)` está a solo `+0,025` bicis de MAE del polinómico (`9,711` vs `9,686`), tiene **el RMSE más bajo de los 187 modelos (`13,173` vs `13,575`)** y mantiene interpretación directa de los coeficientes y SHAP. Respecto al segmentado (`9,552`), nuestro bootstrap mensual (`s3_grafic13`) dio `IC95% = [-0,53, +0,96]`, que incluye el 0: mantener 3 modelos en vez de 1 no aporta mejora estadísticamente significativa.
* **Dónde se ve:** `data/derived/s3_model_seleccionat.json`, `notebooks/03_modelatge_sklearn.ipynb` celda 54, `evidencies/s3_grafic13_bootstrap_mae.png`.

### Pregunta 6: «SHAP dice que `stock_units` es la variable más importante (`10,52`). ¿Significa eso que si lleno la tienda de bicis venderé más?»
* **Respuesta:** Rotundamente no. Tanto SHAP como los coeficientes de `Ridge` explican **qué variables usa el modelo**, no causalidad física. La empresa planifica `stock_units` antes del mes precisamente en función de la demanda que espera tener: cuando espera vender mucho (verano, metro), envía más stock al almacén; además, el stock físico actúa como techo cuando hay rotura. Por eso `stock_units` correlaciona fuertemente (`r = 0,897`) con `sales_units`.
* **Dónde se ve:** `notebooks/05_prova_final_i_previsio.ipynb` celda 17 y `docs/CP3.md`.

### Pregunta 7: «En `02_preparacio_baseline.ipynb` celda 18 probáis meter `stockout` para demostrar fuga de datos y el MAE sube de `20,28` a `20,46`. ¿Por qué sube en vez de bajar si es información del futuro?»
* **Respuesta:** ¡Buena observación! En esa celda de S2 (`02_preparacio_baseline.ipynb` celda 18) solo se hizo una media de grupo simple (`groupby(['channel', 'product_line', 'region', 'stockout']).mean()`): al partir cada una de las 18 series en dos subgrupos según `stockout` (`0` o `1`), el grupo `stockout=1` tiene muy pocas filas de entrenamiento y sufre mayor varianza muestral. Lo crítico de la fuga no es si en una heurística de medias sube o baja 0,18 unidades, sino que **`stockout` es un dato de cierre de mes que no existe el día 1**, por lo que incluirlo invalida cualquier modelo operativo (`D3`). En un modelo de ML real (o incluyendo `revenue = sales_units × price`) la fuga destruiría la validez del despliegue.

### Pregunta 8: «¿Qué mide exactamente WAPE frente a MAE y por qué no usasteis MAPE?»
* **Respuesta:** **MAE** es el error medio absoluto en unidades físicas (`mean(|y - ŷ|)`): dice "nos equivocamos en 14,4 bicis por serie y mes". **WAPE** es la suma de todos los errores dividida por la suma de todas las ventas reales (`sum(|y - ŷ|) / sum(|y|) × 100`): mide el error porcentual ponderado por volumen (12,08% en 2026). No usamos MAPE clásico porque el MAPE pondera igual un error de 5 bicis en una serie de 20 (25%) que en una de 300 (1,7%), y se dispara cerca de cero.
* **Dónde se ve:** `docs/decisions.md` (D5) y `avaluació` en todos los notebooks.

### Pregunta 9: «¿Cómo garantizáis que ni el `SimpleImputer` ni el `StandardScaler` ven los datos del Test 20% o de 2026?»
* **Respuesta:** En `03_modelatge_sklearn.ipynb` y `05_prova_final_i_previsio.ipynb` encapsulamos todo dentro de un `sklearn.pipeline.Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler()), ('model', Ridge(...))])` y llamamos a `.fit(X_train, y_train)` **solo sobre el 80% de entrenamiento**. Sobre `test_split` y `prova_2026` únicamente ejecutamos `.predict()`. Así las medianas, medias y desviaciones típicas vienen exclusivamente de `train`.

### Pregunta 10: «¿Qué es la regla `cap` y cómo sabemos que no empeora el modelo?»
* **Respuesta:** Es `np.clip(pred, 0.0, stock_units)`: nunca se puede predecir una venta negativa ni superior al stock inicial disponible en el almacén a principio de mes. En `03_modelatge_sklearn.ipynb` (y `evidencies/s3_grafic8_impacte_limit_estoc_cap.png`) comparamos cada modelo con y sin `cap`: en `Ridge (alpha=200)` reduce el MAE en **1,568 bicis** (`11,279` sin cap → `9,711` con cap).

### Pregunta 11: «¿Qué diferencia hay entre `Ridge (L2)`, `Lasso (L1)` y `ElasticNet`, y por qué en `Ridge` pusisteis `alpha=200`?»
* **Respuesta:** `Ridge (L2)` penaliza la suma de los cuadrados de los coeficientes ($\alpha \sum \beta_i^2$): encoge pesos correlacionados repartiendo el peso entre ellos sin anular variables (mantiene las 20 de `S5`). `Lasso (L1)` penaliza el valor absoluto ($\alpha \sum |\beta_i|$) y lleva coeficientes a cero exacto (en `S3`, con $\alpha \ge 50$ elimina todas las variables). `ElasticNet` combina ambas. Elegimos `alpha=200` porque al probar la rejilla $\alpha \in \{0,01 \dots 500\}$, en `S5_top_correlacio` obtuvo MAE `9,711` con el menor RMSE (`13,173`), controlando la colinealidad entre `lag_1`, `lag_12` y `stock_units` sin llegar al subajuste (que empieza en $\alpha \ge 300$).
* **Dónde se ve:** `data/derived/s3_corba_regularitzacio_alpha.csv` y `evidencies/s3_grafic3_ajust_alpha_regularitzacio.png`.

### Pregunta 12: «En `Prova 2026` el MAE pasa de `9,71` (Test 20%) a `14,40`. ¿Vuestro modelo tiene overfitting?»
* **Respuesta:** No es *overfitting* clásico: de hecho, en `Train 80%` el MAE es `10,646` y en `Test 20%` es `9,711` (generaliza perfectamente en `2022–2025`, $R^2 = 0,916$). Lo que ocurre en `2026-01..06` es un **desplazamiento de nivel / distribución (*shift*)**: las ventas medias suben a `119,24` bicis/serie-mes frente a `100,57` en `Train 80%` (+18,6%), dejando un sesgo de infrapredicción de `+11,45` bicis (especialmente en `spring`, abril MAE 21,67). Aun así, el $R^2$ en 2026 es `0,857`, el WAPE es `12,08%` (<15%) y reduce el error un 32,2% respecto a `seasonal_lag12` (`21,24`).
* **Dónde se ve:** `notebooks/05_prova_final_i_previsio.ipynb` celdas 6 y 25, y `evidencies/s5_grafic1` y `s5_grafic4`.

### Pregunta 13: «¿Para qué reentrenáis con todo `2022–2026` (`972` filas) en julio si el modelo congelado era solo con `train` 80%?»
* **Respuesta:** Porque para **evaluar** la capacidad de generalización sobre 2026 no podemos entrenar con 2026 (sería fuga de datos), así que ahí usamos el modelo congelado del 80%. Una vez ya hemos cerrado esa evaluación única y queremos hacer la **previsión operativa real de julio de 2026**, debemos aprovechar el 100% del histórico ya observado hasta junio de 2026 (mismo algoritmo `Ridge(alpha=200)` y mismas 20 variables `S5`, pero ajustado sobre las **972 filas** hasta `2026-06`).
* **Dónde se ve:** `notebooks/05_prova_final_i_previsio.ipynb` celda 20.

### Pregunta 14: «Decís en Power BI que los VIPs son el 66,4% de la facturación y que julio necesita refuerzos en tiendas `inland`. ¿Cuántas bicicletas de julio comprarán los clientes VIPs?»
* **Respuesta:** **No se puede calcular y es trampa intentar hacerlo.** `customers.csv` y `sales_history.csv` son dos muestras sintéticas independientes sin clave de cliente (`customer_id` no existe en ventas ni hay tabla puente). Nunca debemos afirmar qué porcentaje de las ventas de julio corresponde a un cluster concreto.
* **Dónde se ve:** `docs/CP1.md`, `docs/decisions.md` (D1) y `src/generar_diagramas_memoria.py` (diagrama de arquitectura).

### Pregunta 15: «En `04_segmentacio_clients.ipynb`, ¿por qué quitasteis `avg_order_value` antes de ejecutar K-Means?»
* **Respuesta:** Porque comprobamos en S1 que `annual_spend == avg_order_value × orders_last_12m` al céntimo. Si metemos tanto `annual_spend` como `avg_order_value` y `orders_last_12m` en la distancia euclídea de K-Means, estamos **duplicando artificialmente el peso del factor monetario** frente a la recencia o las devoluciones. Por eso usamos el `avg_order_value` únicamente para recuperar los 30 nulos de `annual_spend` y después lo sacamos del vector de clustering (solo se consulta *a posteriori* para describir cada perfil).
* **Dónde se ve:** `notebooks/04_segmentacio_clients.ipynb` Pas 2 y `docs/CP3.md` Part II.

### Pregunta 16: «Vuestro K-Means con `k=4` tiene una silueta de `0,247` y `k=6` tiene `0,259`. ¿No es una silueta mala y además ni siquiera es el máximo?»
* **Respuesta:** Una silueta de `0,247` en datos de comportamiento continuos indica que no hay "islas" aisladas, sino **solapamiento en las fronteras** entre segmentos (por ejemplo, clientes con tasa de devolución ~0,25 pueden estar entre VIP y Alta Devolución), y siempre lo reconocemos con honestidad como límite (`docs/CP3.md`, `guion_presentacion.md`). No elegimos `k=6` (`0,259`) porque subdividir los grupos en 6 clusters fracciona artificialmente la base VIP sin crear acciones comerciales distintas (en `s4_grafic1` el gran quiebre del codo de inercia ocurre en `k=4`, con -30,1% respecto a `k=2`). Además, `k=4` tiene estabilidad **ARI > 0,993** en 5 semillas y distingue dos grupos de gasto casi idéntico (`Ocasionals` 698 € con 0% devolución vs `Alta Devolució` 686 € con 30% devolución).

### Pregunta 17: «¿Para qué habéis ejecutado DBSCAN si el modelo de segmentación es K-Means?»
* **Respuesta:** Como **contraste metodológico y detector de atípicos**. `DBSCAN (eps=0.9, min_samples=8)` agrupa la masa densa central e identifica **171 clientes (8,6%) como ruido (`-1`)**, permitiéndonos localizar casos extremos dentro de los clusters de K-Means (por ejemplo, 15 "súper-VIPs" que gastan $>8.000$ €/año y 39 clientes con devoluciones $\ge 50\%$, como `C00530` con 100% devolución). Eso evita diseñar acciones para un "VIP medio" pensando que todos gastan 13.000 €.
* **Dónde se ve:** `docs/CP3.md` apartado 7.3 y 8 ("Casos fronterers"), `evidencies/s4_grafic8_dbscan_soroll.png`.

### Pregunta 18: «En XAI sacáis SHAP y LIME. Si LIME os da `R² = 0,660`, ¿por qué decís que no hay que fiarse a ciegas?»
* **Respuesta:** Porque LIME ajusta un modelo lineal sustituto aproximado perturbando aleatoriamente un vecindario alrededor de un punto concreto (`2026-04 ecommerce urban metro`), por lo que tiene variabilidad estocástica y solo explica el 66% de la varianza local (`R² = 0,660`), además de discretizar variables continuas en umbrales (`stock_units > 0.58`). En cambio, con `Ridge`, **SHAP (`LinearExplainer`) es exacto y determinista** (error de aditividad `0,00000000` respecto a la suma sobre `expected_value = 102,72`).
* **Dónde se ve:** `notebooks/05_prova_final_i_previsio.ipynb` celdas 14–16 y `notebooks/05_visualitzacio_xai_i_previsio.ipynb` celda 23.

### Pregunta 19: «En vuestra previsión de julio decís que faltan ~18 bicis en `store|electric|inland` y ~28 en `store|mountain|metro`. ¿Cómo sabéis que esa previsión es buena si no hay datos de julio?»
* **Respuesta:** No podemos validarla cuantitativamente porque julio aún no ha ocurrido; lo declaramos explícitamente como **orientación** y no como certeza. Acompañamos la predicción de su error histórico reciente (**MAE 14,40 bicis** en `prova_2026`) y advertimos de dos riesgos: (1) hubo un sesgo positivo de `+11,45` en 2026 y (2) 16 de las 18 series tienen campaña `summer` en julio mientras el semestre de prueba `2026-01..06` no incluye verano (y en `spring` el error subió a `22,72`). Por eso proponemos vigilar rupturas ya desde el **85% de tensión** y mover stock solo dentro de la **misma línea de bicicleta**.

### Pregunta 20: «¿Qué es ese archivo `s3_prediccions_test_split_models.csv` y qué relación tiene con Power BI?»
* **Respuesta:** Contiene las 173 filas del Test 20% (`2022–2025`) con las predicciones comparadas de referencias, `SVR`, `RandomForest`, `GradientBoosting`, `Ridge(alpha=200)` [`S5`] y `Ridge(alpha=50)` segmentado para generar las gráficas `s3_grafic5`, `s3_grafic7`, `s3_grafic9..13`. Por su parte, Power BI (`evidencies/BiciTierra_Informe.pbix`) lee el libro Excel [data/derived/powerbi_model_bicitierra.xlsx](../data/derived/powerbi_model_bicitierra.xlsx) con tres hojas limpias: `ventas` (1.188 filas reales), `prevision_julio` (las 18 predicciones nuevas de julio reentrenadas con `2022–2026` y `tipus = 'previsió'`) y `segmentos` (los 2.000 clientes clasificados por K-Means).

### Pregunta 21: «En `s5_comparativa_test_2026.csv` el Ridge segmentado por producto saca MAE `13,60` en 2026 y vuestro modelo `14,40`. ¿No elegisteis mal?»
* **Respuesta:** La elección se cerró en S3 con el Test 20%, antes de mirar 2026, y con una regla escrita: allí la diferencia global − segmentado (`+0,24`) no era significativa (IC95 `[-0,53, +0,96]`). Si después de ver 2026 cambiáramos al segmentado, estaríamos usando la prueba final para elegir modelo, y el `14,40` dejaría de ser una estimación honesta. El segmentado aparece en la tabla solo como comparación. Queda como mejora a estudiar con más datos, sobre todo porque 2026 tiene un nivel de ventas más alto.
* **Dónde se ve:** `data/derived/s5_comparativa_test_2026.csv` (fila 3 frente a fila 4), `docs/decisions.md` (D9 y D11) y `evidencies/s3_grafic13_bootstrap_mae.png`.

---

## 5. Checklist Express (15 Minutos Antes de Entrar a Defender)

1. **Cifras clave en la cabeza:**
   * Histórico: **1.188** filas (`18` series × `66` meses); útiles tras `lag_12`: **972** (`864` de `2022–2025` + `108` de `2026`).
   * Split S3+: `train_test_split(..., test_size=0.2, random_state=42, stratify=pool['serie'])` → **691 Train / 173 Test**.
   * Modelo elegido: **`Ridge (alpha=200)` sobre `S5_top_correlacio`** (Test 20%: **MAE 9,711 · WAPE 10,005% · RMSE 13,173 · R² 0,916**).
   * Prueba 2026 (108 filas): **MAE 14,403 · WAPE 12,079% · R² 0,857** (bate `-32,2%` a `lag_12` [21,24] y `-44,2%` a `group_mean` [25,79]; sesgo `+11,45`).
   * Julio 2026 (reentrenado 972 filas): **2.467** bicis censadas (demanda **2.513,1** vs stock **2.951**), **4 rupturas** ($\ge 100\%$) y **5 alertas** ($\ge 90\%$).
   * Segmentación K-Means `k=4`: silueta **0,247**, ARI **>0,993**, VIPs **31,9% clientes = 66,4% facturación**.
2. **Tener abiertas estas pestañas por si el profesor pide pruebas en directo:**
   * `notebooks/03_modelatge_sklearn.ipynb` (celdas 5, 17, 24, 32).
   * `notebooks/05_prova_final_i_previsio.ipynb` (celdas 2, 6, 9, 15, 20, 22).
   * `notebooks/04_segmentacio_clients.ipynb` (celdas de nulos `annual_spend`, codo/silueta `k=4`, ARI y DBSCAN).
   * `evidencies/_index.md` + las 13 gráficas clave para señalar rápido.
3. **Recordar actualizar Power BI (`.pbix`)**: pulsar *Actualizar* para que la tarjeta de julio refleje las `2.467` bicis y las 4 rupturas / 5 alertas nuevas de `prevision_julio`.


---

## 6. Ejecución en Directo: Qué Hace Cada Notebook y Qué Decir (10 min)

> **Cómo leer los números de celda:** se cuentan desde 0 e incluyen las celdas de texto (markdown), igual que en el resto de esta guía. En Jupyter no se ven numeradas así: buscad la celda por su primera línea, que se indica entre comillas. **Antes de entrar:** kernel de `.equip_biciterra_venv` arrancado y los tres notebooks ya ejecutados de arriba abajo. En directo solo se relanzan las celdas marcadas con ▶ (tardan segundos); el resto se enseña con la salida que ya tienen.

### 6.1 `notebooks/03_modelatge_sklearn.ipynb` · Jonathan · min 0–3

**Para qué sirve:** es el núcleo del modelado supervisado. Parte de los datos originales, crea los retardos, divide 80/20, compara 187 modelos globales y 14 segmentados, y **congela** el modelo elegido en `data/derived/s3_model_seleccionat.json`, que es lo que lee después el notebook 05.

**Lee:** `data/originals/sales_history.csv`. **Escribe:** `s3_model_seleccionat.json`, `s3_comparativa_sklearn_completa.csv`, `s3_comparativa_segmentats.csv`, `s3_corba_*.csv`, `s3_importancia_variables.csv`, `s3_prediccions_test_split_models.csv`.

| Celda | Empieza por | Qué hace | Qué sale | Qué decir |
| :-- | :-- | :-- | :-- | :-- |
| 2 | `import warnings` | Importa librerías y carga las ventas. | `(1188, 17)` y los tipos de columna. | «Partimos del CSV original: 1.188 filas, 18 series × 66 meses.» |
| ▶ 5 | `for lag in [1, 2, 3, 12]:` | Crea `lag_1`, `lag_12` y la media móvil **por serie** con `groupby(KEY).shift()`; quita 2021 (sin `lag_12`); separa 2026; hace `train_test_split(pool, test_size=0.2, random_state=42, stratify=pool['serie'])`. | Tabla de particiones: **691 / 173 / 108** filas. Cada serie tiene 9–10 filas en test. | «Los retardos se calculan antes del split y dentro de cada serie, así ningún mes ve el futuro de su serie. Estratificamos por serie porque `stratify=y` falla con un objetivo continuo. 2026 no entra aquí.» |
| 7 | `# 1. Comprovem els valors nuls` | Cuenta nulos solo en variables admitidas. | `marketing_budget` 6 y `planned_discount` 8 en train. | «Los nulos no se rellenan con 0: lo hace un `SimpleImputer` con la mediana, dentro del Pipeline.» |
| 10 | `def cap(frame, prediction):` | Define métricas y la regla `cap` (no predecir más que el stock); calcula las referencias. | `group_mean` 14,28 y `seasonal_lag12` 13,76 de MAE en el test 20 %. | «Este es el listón: cualquier modelo tiene que bajar de 13,76.» |
| 12 | `NUM_BASE = [...]` | Compara `LabelEncoder` con One-Hot. | One-Hot gana 0,18–0,20 bicis. | «Primera herramienta descartada: LabelEncoder inventa un orden entre canales o regiones.» |
| 17 | `def construir_variables(` | Construye los 5 subconjuntos de variables S1–S5. | S1 = 7, S2 = 22, S3 = 29, S4 = 35, S5 = 20 columnas. | «S5 se queda con las variables más correlacionadas y quita las redundantes.» |
| 19 | `# 4.1 Funció get_mae` | Curva del árbol según `max_leaf_nodes`. | Óptimo con 33 hojas: MAE 13,16; sin podar 15,70. | «Subajuste a la izquierda, sobreajuste a la derecha.» |
| 22 | `# 4.2 Corba d'ajust del paràmetre alpha` | Barrido de `alpha` en Ridge, Lasso y ElasticNet. | Mejor Ridge con `alpha = 200`. | «Más `alpha`, más se encogen los coeficientes; a partir de 300 empieza a subajustar.» |
| ▶ 24 | `cataleg_models = [` | Entrena los 187 modelos globales, cada uno en su `Pipeline`, y aplica la **regla**: entre los lineales interpretables con MAE ≤ mínimo + 0,10, el de menor RMSE. Guarda el JSON. | JSON con **`Ridge (alpha=200)`, MAE 9,711, RMSE 13,173, R² 0,916**, y el mejor nominal (`Poly Grau 2 + Ridge(100)`, MAE 9,686, RMSE 13,575). | «La regla estaba escrita antes de ver el resultado. El polinómico gana por 0,025 bicis, pero tiene peor RMSE y no se puede explicar.» Abrir `data/derived/s3_model_seleccionat.json`. |
| 25 | `# Resum del millor model de cada Família` | Mejor modelo de cada familia. | RandomForest 10,58, GradientBoosting 10,08. | «Los árboles quedan por detrás porque la relación es lineal y aditiva.» |
| 27 | `segment_results = []` | Modelos segmentados por producto y por canal. | Mejor: 3 Ridge por producto, MAE 9,55. | «Es algo mejor, pero el bootstrap (`s3_grafic13`) da un IC95 que incluye el 0: no compensa tener 3 modelos.» |
| 30 | `# Entrenem el model seleccionat` | Coeficientes e importancia de variables. | `stock_units` es la primera (coeficiente 12,69). | «Usar no es causar: el stock se planifica según la demanda esperada.» |
| 32 | `test_diag = test[...]` | Los 10 peores errores del test 20 %. | Picos de junio en ecommerce urbana. | Solo si preguntan. |

### 6.2 `notebooks/05_prova_final_i_previsio.ipynb` · Jonathan · min 3–6

**Para qué sirve:** cargar el modelo congelado, evaluarlo **una sola vez** sobre los 6 meses de 2026, explicarlo con SHAP y LIME, y reentrenarlo con todo el histórico para la previsión oficial de julio.

**Lee:** `sales_history.csv`, `sales_forecast_input.csv` y `s3_model_seleccionat.json`. **Escribe:** `s5_comparativa_test_2026.csv`, `s5_avaluacio_test_2026.csv`, `s5_shap_importancies_global.csv`, `s5_previsio_juliol_2026.csv`.

| Celda | Empieza por | Qué hace | Qué sale | Qué decir |
| :-- | :-- | :-- | :-- | :-- |
| 2 | `import warnings` | Lee el JSON del modelo y rehace las mismas particiones (misma semilla). | «Model seleccionat a Setmana 3: Ridge (alpha=200)…» y 691 / 173 / 108 filas. | «No elegimos nada aquí: el modelo viene fijado de la semana 3.» |
| ▶ 4 | `NUM_BASE = [...]` | Construye S5 y el `Pipeline([SimpleImputer(median), StandardScaler(), Ridge(alpha=200)])`; `.fit` **solo con las 691 filas** de train. | «Pipeline congelat … entrenat amb 691 files (80%) i 20 columnes.» | «Medianas, medias y desviaciones salen solo del train. Sobre el test y 2026 solo se hace `predict`.» |
| ▶ 6 | `pred_tr = cap(train, ...)` | Evalúa en train, test 20 % y **prueba 2026**. | Train 10,65 · Test 9,71 · **2026: MAE 14,40, WAPE 12,08 %, R² 0,857**. Sesgo +11,45. | «No es sobreajuste: en train y test va igual. En 2026 las ventas suben a 119 bicis de media y el modelo se queda corto unas 11. No lo tocamos: lo explicamos.» |
| 9 | `group_mean_map = ...` | Compara con las referencias en 2026. | `group_mean` 25,79 · `seasonal_lag12` 21,24 · segmentado 13,60 · **Ridge 14,40**. | «Bate un 32 % a copiar el año pasado.» Si preguntan por el 13,60: pregunta 21. |
| 12 | `test_diag = prova_2026[...]` | Los 10 peores errores de 2026. | Abril, ecommerce urbana en metro: 328 reales frente a 232 previstas. | «7 de los 10 son de metro; coinciden con la campaña de primavera.» |
| ▶ 14 | `scaler_model = pipe_model.named_steps['scaler']` | SHAP con `LinearExplainer`. | Valor base 102,72; aditividad exacta. | «En un modelo lineal SHAP es exacto: la suma de contribuciones da justo la predicción.» |
| 15 | `shap_global_mean = ...` | Ranking global SHAP. | `stock_units` 10,52 · `lag_1` 7,15 · `lag_12` 6,62. | «El modelo se apoya en el stock planificado y en lo que se vendió el mes anterior y hace un año.» |
| 16 | `explainer_lime = ...` | LIME sobre el pico de abril. | R² local 0,660. | «LIME es aproximado y aleatorio; aquí solo sirve de apoyo.» |
| 19 | `input_juliol = pd.read_csv(` | Lee la entrada de julio y le pega `lag_1` (junio 2026) y `lag_12` (julio 2025). | 18 series con stock, retardos y campaña `summer`. | «La entrada de julio no trae ventas: solo lo que se sabe el día 1.» |
| ▶ 20 | `# Reentrenem la mateixa arquitectura` | Reentrena el **mismo** Pipeline con las **972 filas** de 2022–2026 y predice julio. | Tabla de 18 previsiones con la tensión de stock. | «Para evaluar no podíamos tocar 2026; para predecir julio sí usamos todo lo conocido.» |
| ▶ 22 | `total_estoc = ...` | Balance global de julio. | Stock 2.951 · demanda 2.513,1 · venta limitada por stock 2.467 · 4 rupturas y 5 alertas. | «No hay que comprar: hay que mover dentro de la misma línea.» Abrir `s5_previsio_juliol_2026.csv`. |
| 25 | `post = prova_2026[...]` | Error por mes y por campaña. | Abril 21,67; con `spring` 22,72 frente a 13,16 sin campaña. | «Por eso en julio, con campaña en 16 de 18 series, tratamos la previsión como un mínimo.» |

### 6.3 `notebooks/04_segmentacio_clients.ipynb` · Manuel · min 6–7,5

**Para qué sirve:** limpiar los 2.000 clientes, escalar 5 variables de comportamiento, elegir el número de grupos, ajustar K-Means con `k = 4`, comprobar que es estable, contrastarlo con DBSCAN y exportar los segmentos para Power BI.

**Lee:** `data/originals/customers.csv`. **Escribe:** `s4_customers_segmentats.csv`, `s4_perfils_clusters_resum.csv`, `s4_k_metrics_elbow_silhouette.csv`, `s4_preferencies_per_segment.csv`.

| Celda | Empieza por | Qué hace | Qué sale | Qué decir |
| :-- | :-- | :-- | :-- | :-- |
| 2 | `import warnings` | Carga clientes. | `(2000, 14)`. | «No hay ninguna clave común con las ventas: no se pueden unir.» |
| ▶ 5 | `# Recuperació exacta de annual_spend` | Recupera los 30 nulos con `avg_order_value × orders_last_12m`; mediana para `age` y `days_since_last_order`. | «recuperats de forma exacta: 30 -> Nuls actuals: 0». | «No inventamos: la fórmula cuadra al céntimo en todas las filas completas.» |
| 7 | `FEATURES_CLUSTERING = [...]` | Elige 5 variables: recencia, frecuencia, gasto, devoluciones y antigüedad. | Rango y media de cada una. | «`avg_order_value` fuera: duplicaría el peso del dinero.» |
| 9 | `scaler = StandardScaler()` | Estandariza. | Medias ≈ 0, desviaciones ≈ 1. | «Si no, los euros dominarían la distancia.» |
| ▶ 11 | `k_range = range(2, 8)` | Inercia y silueta para k = 2…7. | k = 4: inercia 5.494,4, silueta 0,247. | «El codo está en 4. k = 6 tiene algo más de silueta, pero parte a los VIP sin dar acciones nuevas.» |
| ▶ 15 | `# 5.1 Ajust del model K-Means definitiu amb k=4` | Ajusta K-Means y compara 5 semillas con el ARI. | ARI 0,993–0,995. | «Cambiando la semilla salen prácticamente los mismos grupos.» |
| 17 | `dbscan = DBSCAN(eps=0.9, min_samples=8)` | Contraste por densidad. | 171 clientes (8,6 %) como ruido. | «DBSCAN no sustituye a K-Means: nos marca los casos extremos, como súper-VIPs o devoluciones del 100 %.» |
| 20 | `pca = PCA(n_components=2, ...)` | Proyección a 2D para dibujar. | 54,8 % de varianza explicada. | «Solo para visualizar; el clustering se hace en 5 dimensiones.» |
| ▶ 23 | `COLS_ANALISI = [...]` | Perfiles en unidades reales. | VIPs 31,9 % de clientes y 66,4 % de facturación; Ocasionales 40,4 %; Alta devolución 30 %; Inactivos 248 días. | «Cada perfil tiene su acción comercial y su KPI.» |
| 27 | `def assignar_segment_nou_client(` | Asigna clientes nuevos con el mismo escalado y modelo. | `TEST_01` → VIPs. | «Sirve en producción: un cliente nuevo se clasifica sin reentrenar.» |
| 28 | `# Exportació dels datasets segmentats` | Exporta los CSV. | `s4_customers_segmentats.csv` (2.000 filas). | «Esto es lo que lee Power BI.» |

### 6.4 Power BI web (`BiciTierra_Informe_2026`) · Manuel · min 7,5–10

**Para qué sirve:** enseñar a negocio el resultado sin código. Power BI **no calcula ningún modelo**: el informe web `BiciTierra_Informe_2026` (Mi área de trabajo) usa el modelo semántico `BiciTierra_Modelo_2026`, creado a partir de `data/derived/powerbi_model_bicitierra.xlsx` con las hojas `ventas` (1.188 filas reales), `prevision_julio` (las 18 previsiones del notebook 05) y `segmentos` (los 2.000 clientes del notebook 04). Las tres tablas no están relacionadas (no hay clave común), así que el segmentador de canal solo filtra las ventas. El informe antiguo `BiciTierra_Informe` (importado del `.pbix`) tiene cifras viejas: no usarlo.

1. **Página 1:** tarjetas (119 mil bicis, 83,65 millones, previsión de julio 2.467), serie mensual 2021–2026, ventas por canal, segmentador de canal (pulsar «store» y «ecommerce») y cuadro con la calidad del modelo (14,4 bicis de error, −32 % frente al año anterior).
2. **Página 2:** clientes por perfil, rosquilla de facturación (VIP = 32 % de clientes y 66,4 % de facturación), ingresos por línea, tabla de riesgo de julio ordenada por tensión (4 rupturas en rojo, 5 alertas en naranja) y cuadro «Què fer al juliol» con la decisión.

**Si pide algo que no está en el panel**, como cuántas bicis comprarán los VIP en julio: no se puede, porque ventas y clientes no se pueden unir (pregunta 14).

### 6.5 Plan B si algo falla en directo

* **Una celda tarda o da error:** no depurar delante del tribunal. Enseñar la salida guardada o el CSV que genera en `data/derived/`.
* **El kernel no arranca:** abrir directamente `s3_model_seleccionat.json`, `s5_comparativa_test_2026.csv` y `s5_previsio_juliol_2026.csv`, y las gráficas de `evidencies/`.
* **Power BI no abre:** diapositivas 16 y 17 del deck (capturas del informe antiguo; las cifras de julio buenas están en la diapositiva 12 y en `s5_previsio_juliol_2026.csv`).
