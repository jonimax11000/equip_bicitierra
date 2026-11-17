# Registre de treball i revisions de l'equip

- **Membres de l'equip:** Jonathan David Signes Falcó & Manuel Padilla Pi
- **Curs:** Especialització en IA i Big Data (2026-2027)

## Taula de seguiment

| Setmana | Evidència: fitxer o enllaç | Què funciona / què hem fet | Decisions i motius | Revisió del professor i pròxim pas |
| :--- | :--- | :--- | :--- | :--- |
| 1 · CP1 | `notebooks/01_EDA_equipo.ipynb`, `docs/CP1.md`, `evidencies/s1_*` | Entenem l'estructura de les 18 sèries, detectem els nuls i les ruptures d'estoc, i definim clarament la variable objectiu. | Objectiu: predir `sales_units` (bicis venudes); separem el 2026 i traiem columnes que només se saben a final de mes per evitar fer trampes (*data leakage*). | (pendent de revisió) → Setmana 2 |
| 2 · CP2 | `notebooks/02_preparacio_baseline.ipynb`, `notebooks/prova_visualitzacio.ipynb`, `docs/CP2.md` | Provem 124 combinacions de mitjanes a través de 4 franges d'anys per a l'any 2025, afegim les prediccions al DataFrame, separem tota la visualització a `prova_visualitzacio.ipynb` (12 gràfiques) i exportem a Power BI. | Triem com a millor baseline la combinació de 5 variables + límit d'estoc + creixement de producte (MAE 14.19, WAPE 13.68%). | (pendent de revisió) → Setmana 3 |
| 3 | `notebooks/02_modelatge_baseline.ipynb`, `notebooks/03_modelatge_sklearn.ipynb`, `notebooks/03_visualitzacio_models.ipynb`, `docs/CP3.md`, `evidencies/s3_*` | Avaluem **182 configuracions globals i 12 segmentades** amb `Pipeline` de `scikit-learn` (9 famílies d'algorismes × 5 subconjunts de variables `S1`–`S5`), corbes d'*overfitting* (`max_leaf_nodes` 2 a 150 i $\alpha$), `permutation_importance` i 12 gràfiques d'evidència. | Congelem **`ridge_100`** com a model canònic global (MAE **12.05**, WAPE **11.61%**) i documentem la millora amb `S4_enginyeria_negoci` (MAE **11.63**) i **Ridge Segmentat per Línia de Producte** (MAE **11.36**, WAPE **10.95%**), sense tocar el test 2026. | (pendent de revisió) → Setmana 4 |
| 4 · CP3 | `notebooks/04_segmentacio_clients.ipynb`, `notebooks/04_visualitzacio_clusters.ipynb`, `docs/CP3.md`, `evidencies/s4_*` | Segmentem els 2.000 clients de `customers.csv` amb K-Means ($k=4$), matriu RFM + devolucions + antiguitat, recuperació 100% de nuls en despesa, mètode del colze, silueta (0.247), estabilitat (ARI $>0.99$), contrast amb DBSCAN, projecció PCA (54.8% variància) i 8 gràfiques d'evidència. | Definim 4 perfils de negoci nítids (VIPs 66.4% facturació, Ocasionals estables 0% devolucions, Freqüents online 30% devolucions, Inactius amb interès en taller) amb hipòtesis i KPIs comercials comprovables. | (pendent de revisió) → Setmana 5 |
| 5 | `notebooks/05_prova_final_i_previsio.ipynb`, `notebooks/05_visualitzacio_xai_i_previsio.ipynb`, `evidencies/s5_*`, `data/derived/s5_*` | Avaluació única en el test 2026 reservat (108 files) amb Ridge(α=100) congelat (MAE 16.14, WAPE 13.53%, R² 0.834), batent un -40% a la mitjana i un -24% a lag_12. Explicabilitat global i local amb SHAP (LinearExplainer additiu) i LIME. Previsió censurada per a juliol 2026 (2.398 bicis) sobre les 18 sèries amb alerta en 6 tensions logístiques. | Congelem el model per evitar fuga; WAPE sota el límit del 15%; identifiquem l'estoc i els retards com a factors clau; senyalitzem ruptures immediates per a la cadena de subministrament. | (Completat) → Setmana 6 (CP4 / Power BI) |
| 6 · CP4 | `docs/memoria_final.md`, Dashboard Power BI, `data/derived/powerbi_model_bicitierra.xlsx`, Defensa oral | **Panell acabat (17-11-2026).** Model semàntic fet a Power BI web a partir d'un Excel amb 3 fulles (`ventas`, `prevision_julio`, `segmentos`): 4 dimensions (`calendario`, `canal`, `linea`, `region`), 8 relacions cap a les dues taules de fets, segments sense cap relació amb vendes i mesures `Unidades`, `Ingresos`, `Prevision unidades` i `Descuento medio` ponderat per unitats. Totals quadrats amb els CSV (119.090 unitats i 83,65 M€; descompte mitjà 0,08). Panell de dues pàgines: targetes de KPI, línia temporal real vs previsió, barres per canal i per línia de producte, perfils de client i taula de risc d'estoc de juliol. Evidències: `evidencies/BiciTierra_Informe.pbix` i captures `evidencies/s6_*`. | Pugem un Excel d'una sola vegada perquè Power BI web crea un model per cada CSV i no permet relacionar-los. Previsió de juliol amb `sales_forecast_capped`, en taula a part. Les conclusions no van al panell sinó a `docs/memoria_final.md` (apartats 4, 5 i 6). Falta: resta de la memòria, README i defensa. | Avaluació final |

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

- **El nostre objectiu:** Adaptar tota la bateria d'algorismes i tècniques de `scikit-learn` vistes en classe (`Pipeline`, `StandardScaler`, `PolynomialFeatures`, `DecisionTreeRegressor`, `RandomForestRegressor`, `GradientBoostingRegressor`, `SVR`, `Lasso`, `Ridge`, `ElasticNet` i `permutation_importance`) a les regles temporals estrictes de BiciTierra Market sobre l'any 2025, per batre les referències (`group_mean` 18.75 i `seasonal_lag12` 17.40) i la nostra millor baseline de la Setmana 2 (MAE 14.19), sense tocar el test de 2026.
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
  - Volíem saber si codificar amb `LabelEncoder` (com a l'exercici d'Iowa) o amb `get_dummies` (com a l'exercici dels vins) canviava el resultat: vam fer l'experiment i vam demostrar que `One-Hot Encoding` millora el MAE en més d'1.5 bicicletes als models lineals.
  - També vam comprovar què passava amb la Regressió Polinòmica de Grau 2 i 3: amb totes les variables sobreajusta (MAE 21.38), però sobre el subconjunt filtrat `S5_top_correlacio` i regularitzada amb `Ridge(100)` baixa l'error a **11.74**.
- **Decisió important:** Congelem **`ridge_100`** com a model global canònic del projecte (MAE **12.05**) i deixem documentada l'arquitectura **`Ridge Segmentat per Producte` (MAE 11.36)** i el subconjunt **`S4_enginyeria_negoci` (MAE 11.63)** com a aportacions d'alt valor de l'equip.
- **Pròxim pas:** Setmana 4 (CP3), realitzar la segmentació de clients sobre `customers.csv` amb K-Means i definir perfils accionables de negoci.

## Detall de la Setmana 4 (CP3)

- **El nostre objectiu:** Realitzar la segmentació comercial dels 2.000 clients de BiciTierra Market (`customers.csv`) mitjançant aprenentatge no supervisat (K-Means), seguint la píndola oficial `08 · Clustering i interpretació de perfils`, justificant la neteja de dades, la selecció de variables (RFM + comportament), l'estandardització, l'elecció de $k$, l'estabilitat geomètrica (ARI), el contrast amb DBSCAN, la projecció PCA 2D i definint almenys 2 perfils accionables amb propostes i indicadors clars.
- **Què hem aconseguit fer:**
  - Vam crear dos quaderns complets seguint la metodologia del projecte:
    1. **`notebooks/04_segmentacio_clients.ipynb` (29 cel·les):** Neteja de nuls (recuperació del 100% de `annual_spend` via $avg\_order\_value \times orders$), exclusió d'identificadors (`customer_id`) i dates constants (`snapshot_date`), prevenció de redundàncies, escalat `StandardScaler`, avaluació de $k \\in [2, 7]$ amb inèrcia i silueta, estabilitat entre 5 llavors amb ARI ($>0.99$), contrast amb DBSCAN, reducció dimensional PCA (54.8% de variància), caracterització dels 4 perfils i funció d'assignació per a nous clients (`predict`).
    2. **`notebooks/04_visualitzacio_clusters.ipynb` (27 cel·les):** Panell visual complet amb **8 gràfiques d'evidència en alta resolució** guardades a `evidencies/s4_*.png` amb diagnòstics i interpretacions detallades.
  - Vam seleccionar $k = 4$ justificadament: representa el colze d'inflexió d'inèrcia (-30.1%), manté una silueta sòlida (0.247) i aïlla amb precisió els 4 segments comercials.
  - Vam identificar els 4 perfils empírics de BiciTierra:
    - **C3 · VIPs Recurrents d'Alt Valor (31.9% clients · 66.4% facturació):** 8.5 comandes/any, 2.880 € despesa anual, 38 dies de recència, tiquet de 391 € i 5% devolucions. Acció: Programa Club VIP BiciTierra. KPI: Retenció $>92\%$ anual.
    - **C0 · Ocasionals Estables de Tiquet Mitjà (40.4% clients · 20.4% facturació):** 3.6 comandes/any, 698 € despesa, 51 dies recència, **0.0% de devolucions**. Acció: Venda creuada de complements i accessoris. KPI: Pujar el tiquet mitjà un $+15\%$.
    - **C1 · Freqüents amb Alta Devolució (16.0% clients · 7.9% facturació):** 4.9 comandes/any, 686 € despesa, **30.0% de devolucions** (majoritari en ecommerce 58.3%). Acció: Guia de talles interactiva, assessoria pre-venda i ajust gratuït en botiga física. KPI: Reduir devolucions a menys del $15\%$.
    - **C2 · Inactius en Risc d'Abandonament (11.8% clients · 5.3% facturació):** **248 dies sense comprar**, 2.6 comandes/any, però amb un 31.2% d'interès alt en taller mecànic. Acció: Campanya *win-back* amb revisió gratuïta de cadena i frens. KPI: Reactivar un $20\%$ en 60 dies.
  - Vam exportar les dades segmentades per a Power BI: `data/derived/s4_customers_segmentats.csv` i `data/derived/s4_perfils_clusters_resum.csv`.
- **Dubtes que vam tindre i com els vam resoldre:**
  - Com recomana la píldora, vam analitzar si calia incloure `avg_order_value` i `annual_spend` simultàniament a la geometria. Vam veure que com `annual_spend = orders * avg_order_value`, incloure totes dues sobreponderava el factor econòmic davant de la recència i les devolucions. Vam triar `annual_spend` per a la distància euclidiana i vam utilitzar `avg_order_value` per descriure els perfils.
  - Vam comprovar l'estabilitat davant canvis de llavor aleatòria (`random_state=42, 99, 123, 777, 2026`) amb ARI, obtenint valors de $0.993$ a $0.995$, la qual cosa demostra que els 4 grups no són artefactes de la inicialització.
- **Decisió important:** Adoptem la segmentació K-Means amb $k=4$ per al pla comercial de BiciTierra i el dashboard executiu de Power BI (CheckPoint 3 completat).
- **Pròxim pas:** Setmana 5, congelar el model `ridge_100`, executar la prova final única sobre el conjunt reservat de 2026 (gener a juny), analitzar explicabilitat (XAI) i generar les 18 prediccions per a juliol de 2026.


## Detall de la Setmana 5

- **El nostre objectiu:** Avaluar exactament una única vegada el model congelat `Ridge(alpha=100.0)` sobre el conjunt reservat de prova (gener a juny de 2026, 108 files) seguint la píndola docent `07 · Validació: mesurar allò que realment volem predir`, explorar la interpretabilitat d'IA (XAI) amb SHAP (`LinearExplainer`) i LIME (`LimeTabularExplainer`) seguint la píndola `09 · Interpretabilitat: permutació, SHAP i LIME`, i generar la previsió oficial de vendes censurada per a juliol de 2026 sobre les 18 sèries a partir de `sales_forecast_input.csv` amb un diagnòstic clar de ruptures d'estoc.
- **Què hem aconseguit fer:**
  - Vam crear i executar dos quaderns complets seguint la metodologia del projecte:
    1. **`notebooks/05_prova_final_i_previsio.ipynb` (24 cel·les):** Càrrega i retards de sèries temporals, avaluació única en test 2026, comparativa davant referències, diagnòstic de pitjors errors, anàlisi SHAP i LIME, integració de retards per a juliol 2026 i generació de previsió censurada per estoc.
    2. **`notebooks/05_visualitzacio_xai_i_previsio.ipynb` (28 cel·les):** Generació de **8 gràfiques d'evidència a 120 DPI** guardades a `evidencies/s5_*.png` amb diagnòstics i interpretacions detallades.
  - Resultats clau en Test 2026:
    - **MAE = 16.14 unitats** | **WAPE = 13.53%** | **$R^2$ = 0.834**.
    - Supera clarament a `group_mean` (MAE 26.93, millora del **-40.1%**) i a `seasonal_lag12` (MAE 21.24, millora del **-24.0%**).
    - La pujada de MAE de 12.05 a 16.14 bicis s'explica matemàticament pel creixement del negoci (+14.8% en volum mitjà, passant de 103.8 a 119.2 bicicletes/mes), però el model **infrapredicix de manera sistemàtica**: el biaix (real − predicció) és de **+14.3 unitats** (el 83% de les files queda per sota del real; en validació 2025 era +3.9) i l'error es concentra a abril i maig (campanya `spring`: MAE 26.1 vs 14.7 sense campanya). El model empitjora moderadament respecte a la validació (R² 0.875 → 0.834).
  - Explicabilitat XAI:
    - SHAP confirma l'additivitat matemàtica exacta ($\text{predicció} = 95.42 + \sum \phi_i$) i destaca `stock_units` (11.87) i els retards temporals `lag_1` (6.06) i `lag_12` (5.71) com els components més influents.
    - LIME aproxima el veïnatge local amb $R^2 \approx 0.465$, confirmant el principi docent: les explicacions locals per regles són intuïtives però no reemplacen la consistència axiomàtica de SHAP sobre models lineals.
  - Previsió per a Juliol de 2026:
    - Predicció censurada de **2.398 bicicletes** (demanda de 2.436 vs estoc total de 2.951).
    - Identificació de **6 sèries en tensió crítica ($\ge 90\%$)**, amb tres sèries per damunt del 100% d'estoc: `store | mountain | metro` (134 vs 108, dèficit ~26), `store | electric | inland` (57 vs 45, dèficit ~12) i `store | urban | inland` (113.5 vs 112, dins de l'error). Són orientacions amb confiança indicada als quaderns, no ruptures segures: l'error típic és ±16 bicis.
  - Vam exportar tots els CSVs derivats a `data/derived/s5_*.csv` per a Power BI.
- **Dubtes que vam tindre i com els vam resoldre:**
  - Havíem de construir `lag_1` i `lag_12` per a juliol 2026 sense dades posteriors. Vam verificar que `lag_1` és exactament juny 2026 i `lag_12` és juliol 2025, ambdós presents a `sales_history.csv` amb 0 valors absents.
  - Vam analitzar per què el MAE pujava de 12.05 a 16.14 bicis en el test: comprovant la mitjana de vendes vam veure que havien augmentat un 14.8% (103.8 → 119.2) però que el model prediu de mitjana només ~104.9: l'error és sobretot **infrapredicció sistemàtica**, no només un efecte de volum. El WAPE de 13.53% compleix l'objectiu (<15%) però amb poc marge, i cal reconéixer el biaix com a límit.
- **Decisió important:** Concloure la fase predictiva temporal complint el contracte estricte de no-fuga (Decisió D11) i traslladar les prediccions i alertes d'estoc al Dashboard final de Power BI de la Setmana 6 (CP4).
- **Pròxim pas:** Setmana 6 (CP4), construir el dashboard de Power BI, completar la memòria final del projecte (`docs/memoria_final.md`) i preparar la presentació oral de 8-10 minuts.
