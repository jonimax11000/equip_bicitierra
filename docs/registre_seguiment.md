# Registre de treball i revisions de l'equip

- **Membres de l'equip:** Jonathan David Signes Falcó & Manuel Padilla Pi
- **Curs:** Especialització en IA i Big Data (2026-2027)

## Taula de seguiment

| Setmana | Evidència: fitxer o enllaç | Què funciona / què hem fet | Decisions i motius | Revisió del professor i pròxim pas |
| :--- | :--- | :--- | :--- | :--- |
| 1 · CP1 | `notebooks/01_EDA_equipo.ipynb`, `docs/CP1.md`, `evidencies/s1_*` | Entenem l'estructura de les 18 sèries, detectem els nuls i les ruptures d'estoc, i definim clarament la variable objectiu. | Objectiu: predir `sales_units` (bicis venudes); separem el 2026 i traiem columnes que només se saben a final de mes per evitar fer trampes (*data leakage*). | (pendent de revisió) → Setmana 2 |
| 2 · CP2 | `notebooks/02_preparacio_baseline.ipynb`, `notebooks/prova_visualitzacio.ipynb`, `docs/CP2.md` | Provem 124 combinacions de mitjanes a través de 4 franges d'anys per a l'any 2025, afegim les prediccions al DataFrame, separem tota la visualització a `prova_visualitzacio.ipynb` (12 gràfiques) i exportem a Power BI. | Triem com a millor baseline la combinació de 5 variables + límit d'estoc + creixement de producte (MAE 14.19, WAPE 13.68%). | (pendent de revisió) → Setmana 3 |
| 3 | `notebooks/02_modelatge_baseline.ipynb`, `notebooks/03_modelatge_sklearn.ipynb`, `notebooks/03_visualitzacio_models.ipynb`, `docs/CP3.md`, `evidencies/s3_*` | Avaluem **182 configuracions globals i 12 segmentades** amb `Pipeline` de `scikit-learn` (9 famílies d'algorismes × 5 subconjunts de variables `S1`–`S5`), corbes d'*overfitting* (`max_leaf_nodes` 2 a 150 i $\alpha$), `permutation_importance` i 12 gràfiques d'evidència. | Congelem **`ridge_100`** com a model canònic global (MAE **12.05**, WAPE **11.61%**) i documentem la millora amb `S4_enginyeria_negoci` (MAE **11.63**) i **Ridge Segmentat per Línia de Producte** (MAE **11.36**, WAPE **10.95%**), sense tocar el test 2026. | (pendent de revisió) → Setmana 4 |
| 4 · CP3 | `notebooks/03_segmentacio.ipynb`, `docs/CP3.md`, `evidencies/s4_*` | Pendent d'iniciar | Segmentar els clients de `customers.csv` amb l'algorisme K-Means usant variables de comportament de compra. | (pendent) → Setmana 5 |
| 5 | `notebooks/02_modelatge_baseline.ipynb`, `evidencies/s5_*` | Pendent d'iniciar | Avaluar per fi sobre el conjunt de prova reservat de 2026 i fer la previsió per a juliol de 2026. | (pendent) → Setmana 6 |
| 6 · CP4 | `docs/memoria_final.md`, Dashboard Power BI, Defensa oral | Pendent d'iniciar | Muntar el panell de Power BI, repassar la memòria final i preparar la presentació oral de 8-10 minuts. | Avaluació final |

## Detall de la Setmana 1 (CP1)

- **El nostre objectiu:** Entendre per primera vegada les dades de BiciTierra Market, plantejar preguntes útils per a la botiga, vore quins problemes de qualitat tenen les taules i no tocar per a res el test de 2026.
- **Què hem aconseguit fer:** 
  - Vam preparar l'entorn de Python amb l'entorn virtual `.equip_biciterra_venv`.
  - Vam crear i executar el notebook d'exploració `notebooks/01_EDA_equipo.ipynb`.
  - Vam comprovar que les dades són molt regulars: 18 combinacions (canal × bici × regió) al llarg de 66 mesos exactes (1.188 files, sense forats temporals).
  - Vam trobar que hi ha 15 registres on `closing_stock_units` és 0 però posava que no hi havia ruptura d'estoc (`stockout == 0`).
  - Vam descobrir fent càlculs que a la taula de clients la despesa anual és exactament `avg_order_value * orders_last_12m`, recuperant els 30 nuls al 100%.
  - Vam guardar les primeres 3 gràfiques d'evidència a `evidencies/s1_*.png`.
  - Vam omplir la fitxa `docs/CP1.md`.
- **Dubtes que vam tindre i com els vam resoldre:** Al principi teníem el dubte de com ajuntar els clients amb les vendes. Després de revisar la guia oficial i les indicacions del professor, vam entendre que són mostres sintètiques independents i que no s'han de creuar mai per files.
- **Proves que vam fer:** Executar el notebook sencer, comprovar que no hi haguera claus duplicades i verificar que els càlculs quadraven.
- **Decisions importants:** 
  - Predir bicicletes (`sales_units`), no diners ni facturació.
  - Prohibir les columnes que només se saben a final de mes (`revenue`, `website_sessions`, etc.).
  - Guardar les dades de 2026 apartades sense mirar-les.
- **Pròxim pas:** Setmana 2, crear els retards (`lag_1` i `lag_12`), definir les particions i provar els primers models de referència (baseline) sobre l'any 2025.

## Detall de la Setmana 2 (CP2)

- **El nostre objectiu:** Crear els retards temporals, provar models senzills de referència (baselines) amb mitjanes i combinacions de columnes sobre les dades de 2025, guardar les prediccions al DataFrame i traure les dades a CSV per a Power BI.
- **Què hem aconseguit fer:** 
  - Vam crear el notebook de dades i baselines `notebooks/02_preparacio_baseline.ipynb`.
  - Vam crear el notebook dedicat a gràfiques `notebooks/prova_visualitzacio.ipynb`, on hem ampliat a 12 gràfiques explicatives amb mapes de calor, regplots, scatterplots i sèries temporals.
  - Vam programar els retards `lag_1` (mes anterior) i `lag_12` (mateix mes de l'any anterior).
  - En lloc de fer només dues mitjanes senzilles, com a informàtics vam programar un bucle que va provar **124 combinacions** (31 combinacions de columnes × 4 franges temporals d'anys).
  - Vam aplicar una regla molt lògica: mai es pot vendre més de l'estoc que tenim disponible (`min(pred, stock_units)`), i això ens va fer guanyar més d'1 bicicleta de precisió.
  - Vam vore que les bicis elèctriques creixien un 4.7% cada any, i en aplicar aquesta tendència el MAE va baixar fins a **14.19**.
  - Vam afegir les columnes amb les prediccions i els errors directament al DataFrame per poder analitzar-ho amb Pandas.
  - Vam exportar els CSVs nets per a Power BI (`powerbi_ranking_baselines_complet.csv`, `powerbi_prediccions_val_2025.csv`, `powerbi_serie_temporal_2021_2025.csv`).
- **Dubtes que vam tindre i com els vam resoldre:** Havíem d'assegurar-nos de no tocar el 2026. Vam filtrar estrictament perquè el train fóra fins a desembre de 2024 i la validació fóra exclusivament els 12 mesos de 2025.
- **Proves que vam fer:** Vam calcular el MAE i el WAPE per a cadascun dels 124 models provats. Vam provar a ficar `stockout` per comprovar empíricament l'efecte de la fuga de dades.
- **Decisió important:** El nostre model a batre per a la Setmana 3 serà el de **14.19 de MAE** (o com a mínim el de 18.94 del mateix mes de l'any passat).
- **Pròxim pas:** Setmana 3, entrenar models de Machine Learning lineals regularitzats (Ridge) en Python per a vore si som capaços de millorar el baseline sobre l'any 2025.

## Detall de la Setmana 3

- **El nostre objectiu:** Avaluar de forma sistemàtica una àmplia bateria d'algorismes i tècniques de `scikit-learn` (`Pipeline`, `StandardScaler`, `PolynomialFeatures`, `DecisionTreeRegressor`, `RandomForestRegressor`, `GradientBoostingRegressor`, `SVR`, `Lasso`, `Ridge`, `ElasticNet` i `permutation_importance`) sota les regles temporals estrictes de BiciTierra Market sobre l'any 2025, per batre les referències (`group_mean` 18.75 i `seasonal_lag12` 17.40) i la nostra millor baseline de la Setmana 2 (MAE 14.19), sense tocar el test de 2026.
- **Què hem aconseguit fer:**
  - Vam mantenir el quadern canònic `notebooks/02_modelatge_baseline.ipynb` i vam crear dos quaderns complets de la Setmana 3 seguint l'estructura de la Setmana 2:
    1. **`notebooks/03_modelatge_sklearn.ipynb` (34 cel·les):** Preprocessament (`One-Hot` vs `LabelEncoder`), matriu de correlació, definició de **5 subconjunts de variables (`S1` a `S5`)**, corbes d'*Underfitting* vs *Overfitting* (`max_leaf_nodes` de 2 a 150 en arbres i barrido d'$\alpha$ en `Ridge`/`Lasso`/`ElasticNet`), comparativa de **182 models globals** i **12 models especialitzats per segment** (producte i canal), `permutation_importance`, coeficients $\beta$ i anàlisi dels 10 pitjors errors (`errors_valid`).
    2. **`notebooks/03_visualitzacio_models.ipynb` (39 cel·les):** Quadern dedicat exclusivament a la visualització i diagnòstic amb **12 gràfiques d'alta resolució** guardades a `evidencies/s3_*.png` i comentades una per una.
  - Vam comprovar que la corba de `DecisionTreeRegressor` té el seu punt òptim exacte en **`max_leaf_nodes = 20`** (MAE **15.48**), mentre que sense podar sobreajusta a **16.31**.
  - Vam demostrar per què els models lineals regularitzats i `SVR(linear)` superen als arbres (`RandomForest` MAE **12.82**, `GradientBoosting` MAE **12.54**): la relació temporal amb `lag_12` i `lag_1` és contínua i additiva.
  - Resultats clau assolits en Validació 2025:
    - Model Oficial Global **`ridge_100` (`S3_cicl_inter`)**: MAE **12.05** | WAPE **11.61%** ($R^2 = 0.875$).
    - Model Global amb Enginyeria de Negoci **`SVR(linear, C=10)` / `Ridge` (`S4_enginyeria_negoci`)**: MAE **11.63 – 11.67** | WAPE **11.20% – 11.25%** ($R^2 = 0.883$).
    - Model Especialitzat per Línia de Producte **`Ridge(alpha=10)` Segmentat (`urban`, `mountain`, `electric`)**: MAE **11.36** | WAPE **10.95%** ($R^2 = 0.885$, amb MAE de només **8.54** en bicis elèctriques!).
  - Vam exportar totes les taules a `data/derived/s3_*.csv` per a Power BI.
- **Dubtes que vam tindre i com els vam resoldre:**
  - Com a equip ens vam plantejar el dubte metodològic de com codificar les variables categòriques: comparar `LabelEncoder` davant de `One-Hot Encoding` (`pd.get_dummies`). Vam fer l'experiment formal i vam demostrar que `One-Hot Encoding` millora el MAE en més d'1.5 bicicletes als models lineals perquè no imposa cap ordre numèric arbitrari entre categories (com canals o regions).
  - També vam comprovar què passava amb la Regressió Polinòmica de Grau 2 i 3: amb totes les variables sobreajusta (MAE 21.38), però sobre el subconjunt filtrat `S5_top_correlacio` i regularitzada amb `Ridge(100)` baixa l'error a **11.74**.
- **Decisió important:** Congelem **`ridge_100`** com a model global canònic del projecte (MAE **12.05**) i deixem documentada l'arquitectura **`Ridge Segmentat per Producte` (MAE 11.36)** i el subconjunt **`S4_enginyeria_negoci` (MAE 11.63)** com a aportacions d'alt valor de l'equip.
- **Pròxim pas:** Setmana 4 (CP3), realitzar la segmentació de clients sobre `customers.csv` amb K-Means i definir perfils accionables de negoci.
