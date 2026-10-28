# CP2 · Setmana 2 — Fitxa de tancament de l'equip

- **Alumnes:** Jonathan David Signes Falcó & Manuel Padilla Pi
- **Curs:** Especialització en IA i Big Data (Curs 2026-2027)
- **Objectiu d'aquesta setmana:** Deixar les dades netes i preparades de forma automàtica, provar totes les combinacions de variables i franges d'anys possibles per a la baseline sobre l'any 2025, afegir les prediccions al DataFrame per a poder analitzar-les amb Pandas, i exportar-ho tot a CSV per a muntar gràfiques i Power BI.

## 1. Decisions de neteja i qualitat de dades

| Problema | Columna | Què fem? | Per què ho fem així? | On es pot comprovar? |
| -------- | ---- | ---------------------------------------------- | ----- | ---------- |
| 15 files amb stockout a 0 quan l'estoc és 0 | `stockout`, `closing_stock_units` | Corregir-ho a nivell lògic si analitzem ruptures | Si acabes el mes amb 0 bicicletes al magatzem, és de sentit comú que t'has quedat sense estoc. | `notebooks/01_EDA_equipo.ipynb` |
| Buits (nuls) en descomptes | `planned_discount`, `avg_discount` | Deixar-los buits sense posar 0 | No saber si hi havia descompte no vol dir que el descompte fóra del 0%. Posar un 0 falsejaria la mitjana. | `notebooks/02_preparacio_baseline.ipynb` |
| Buits (nuls) en màrqueting | `marketing_budget`, `marketing_spend` | No inventar dades; si cal imputar, només amb train | No podem inventar-nos el pressupost per evitar desviar els models. | `docs/decisions.md` (D4) |
| 30 nuls a la taula de clients | `annual_spend` | Reconstruir amb fórmula matemàtica | Vam vore que coincideix exactament al cèntim amb `avg_order_value * orders_last_12m`. Ho omplim al 100% net. | `notebooks/01_EDA_equipo.ipynb` |

## 2. Comprovació de continuïtat i creació dels retards (lags)

- Tenim 18 sèries en total (2 canals × 3 tipus de bici × 3 regions).
- Ordenem les files sempre per: `channel, product_line, region, month`.
- Hem comprovat que la sèrie no tinga salts de mesos: Sí, estan els 66 mesos seguits per a cadascuna de les 18 combinacions (1.188 files).
- Nuls que apareixen en crear `lag_12` (mirar 12 mesos arrere): 216 files buides (les primeres 12 de cada sèrie, que són de l'any 2021). Per tant, el `lag_12` està disponible a partir de gener de 2022.
- Nuls que apareixen en crear `lag_1` (mirar el mes anterior): 18 files buides (el primer mes de cadascuna de les 18 sèries, gener de 2021).

## 3. Divisió de les dades per anys (sense fer trampes)

| Partició | Mes d'inici | Mes de fi | Files | Sèries | Comentari |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Entrenament (Train)** | 2021-01 | 2024-12 | 864 | 18 | Dades per a aprendre les mitjanes (amb `lag_12` des de 2022, 648 files) |
| **Validació (Val)** | 2025-01 | 2025-12 | 216 | 18 | L'any sencer on testegem els 124 models de baseline |
| **Prova (Test reservat)** | 2026-01 | 2026-06 | 108 | 18 | Ni el toquem! Està guardat sota clau fins a la Setmana 5 |

Fitxer guardat: `data/derived/particions.csv`.

## 4. Taula de variables: Quines podem usar i quines estan prohibides abans de començar el mes

| Variable | La sabem abans de començar el mes? | La podem usar per a predir? | Motiu explicat clar |
| :--- | :--- | :--- | :--- |
| `month` | Sí | Sí (admesa) | Ens diu el mes del calendari (estacionalitat). |
| `channel` | Sí | Sí (admesa) | Sabem si és venda per botiga o per web. |
| `product_line` | Sí | Sí (admesa) | Sabem si la bici és de muntanya, urbana o elèctrica. |
| `region` | Sí | Sí (admesa) | Sabem la zona geogràfica (costa, interior o centre). |
| `stock_units` | Sí | Sí (admesa) | Són les bicis que tenim a la botiga en començar el mes. |
| `marketing_budget` | Sí | Sí (admesa) | Els diners que l'empresa ha aprovat gastar en anuncis. |
| `planned_discount` | Sí | Sí (admesa) | La rebaixa o promoció que ja està programada. |
| `list_price` | Sí | Sí (admesa) | El preu de catàleg de la bicicleta. |
| `campaign` | Sí | Sí (admesa) | Si hi ha una campanya especial prevista (Black Friday, estiu...). |
| `days_in_month` | Sí | Sí (admesa) | Quants dies té el mes (28, 30 o 31). |
| `lag_1` | Sí | Sí (admesa) | El que vam vendre el mes anterior (ja ha passat). |
| `lag_12` | Sí | Sí (admesa) | El que vam vendre el mateix mes de l'any passat (ja ha passat). |
| `marketing_spend` | No (a mes vençut) | **Prohibida (exclosa)** | És el que s'acaba gastant de veritat, no se sap abans. |
| `avg_discount` | No (a mes vençut) | **Prohibida (exclosa)** | El descompte real que s'ha aplicat al final. |
| `website_sessions` | No (a mes vençut) | **Prohibida (exclosa)** | Les visites a la web ocorren durant el mes, no abans. |
| `revenue` | No (a mes vençut) | **Prohibida (exclosa)** | És la caixa que fas a final de mes; no pots usar la caixa per saber quant vendràs! |
| `closing_stock_units` | No (a mes vençut) | **Prohibida (exclosa)** | L'estoc que queda quan acaba el mes. |
| `stockout` | No (a mes vençut) | **Prohibida (exclosa)** | Si s'ha esgotat o no l'estoc només se sap quan tanca el mes. |
| `sales_units` | — | **Objectiu** | El que volem endevinar (quantes bicis es vendran). |

Fitxer guardat: `data/derived/predictors_admesos.csv`.

## 5. Resultats dels models de referència (Baseline) en l'any 2025

Com a estudiants d'informàtica, en lloc de calcular només 2 o 3 mitjanes a mà, vam fer un bucle en Python per provar **totes les 31 combinacions possibles** de columnes a través de **4 franges d'entrenament diferents** (2021-2024, 2022-2024, 2023-2024 i només 2024), donant **124 models provats en total**.

Aquests són els resultats clau que hem obtingut sobre els 12 mesos de 2025 (216 files):

| Model de referència | Com està calculat | MAE (bicis que fallem) | WAPE (% d'error total) | Files validades |
| :--- | :--- | :--- | :--- | :--- |
| Mitjana simple (`channel + product`) | Mitjana del que es venia en train per canal i bici | 26.23 | 25.27% | 216 |
| Mitjana regional (`channel + product + region`) | Afegint també la regió a la mitjana | 20.28 | 19.54% | 216 |
| Mateix mes de l'any anterior (`lag_12`) | El que es va vendre exactament el mateix mes de 2024 | 18.94 | 18.25% | 216 |
| **Millor combinació (5 variables + límit d'estoc)** | `channel + product + region + campaign + month` | **14.62** | **14.09%** | 216 |
| **Baseline definitiva (5 variables + tendència + estoc)** | Combinació de 5 variables + creixement de producte + límit d'estoc | **14.19** | **13.68%** | 216 |

- Si un grup no tenia dades a train (perquè no s'havia donat mai eixa combinació exacta), aplicàvem com a pla B (*fallback*) la mitjana regional de canal, producte i regió.

Fitxers guardats: `data/derived/baseline_resultats.csv` i `data/derived/powerbi_ranking_baselines_complet.csv`.

## 6. On es concentren els errors? Anàlisi per variables individuals (d'1 en 1)

A partir de la idea que vam provar amb el bucle de combinacions (`itertools.combinations`), per a evitar un llistat inassumible de 31 taules, vam analitzar l'error mitjà (**MAE**) i relatiu (**WAPE**) desglossat **d'1 en 1 per cadascuna de les dimensions del negoci** (`channel`, `product_line`, `region`, `campaign`, `stockout`), comparant el model clàssic de regió (`pred_base_regio`) amb el nostre millor model (`pred_baseline_millor`):

| Dimensió | Categoria | Vendes reals | MAE Model Clàssic | WAPE (%) Clàssic | MAE Nostre Millor Model | WAPE (%) Millor | Millora MAE (%) | On es concentra l'error i per què? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Canal** | `ecommerce` | 12.710 | 22.34 | 18.99% | 17.04 | 14.48% | **+23.7%** | El canal online és molt més volàtil i sensible a canvis de preus i promocions. |
| | `store` | 9.710 | 18.22 | 20.27% | 10.75 | 11.96% | **+41.0%** | Les botigues físiques tenen una clientela molt més fidel i predictible. |
| **Línia de Producte** | `mountain` | 7.298 | 22.63 | 22.32% | 13.92 | 13.73% | **+38.5%** | Concentra molt d'error absolut pel seu volum elevat de vendes. |
| | `urban` | 10.151 | 21.93 | 15.56% | 15.49 | 10.99% | **+29.4%** | És el producte de major volum total (més de 10.000 bicis). |
| | `electric` | 4.971 | 16.29 | **23.60%** | **12.29** | 17.79% | **+24.6%** | Té menys unitats venudes però el WAPE més alt (23.6%) pel seu creixement accelerat. |
| **Regió** | `metro` | 9.059 | 25.11 | 19.96% | 16.38 | 13.02% | **+34.8%** | Les grans ciutats tenen més fluctuacions de demanda. |
| | `coast` | 7.998 | 20.32 | 18.30% | 15.84 | 14.26% | **+22.0%** | Forta influència del turisme estival. |
| | `inland` | 5.363 | 15.42 | 20.70% | **9.47** | 12.71% | **+38.6%** | Zona d'interior molt estable: fallem menys de 10 bicis! |
| **Campanya** | `summer` | 1.624 | **51.29** | **31.58%** | **16.85** | 10.37% | **+67.1%** | El model clàssic rebenta a l'estiu (51 bicis d'error!); el nostre l'aplana per complet. |
| | `spring` | 1.674 | **40.80** | **31.68%** | **18.07** | 14.03% | **+55.7%** | Pic de primavera; el model clàssic falla molt perquè no sap la campanya. |
| | `none` | 16.457 | 18.15 | 18.41% | 13.78 | 13.98% | **+24.1%** | Mesos ordinaris sense campanya. |
| | `christmas` | 1.645 | 13.56 | 13.19% | 9.99 | 9.72% | **+26.3%** | Campanya nadalenca força regular. |
| **Ruptura d'estoc** | `stockout = 1` | 3.359 | **27.31** | **26.02%** | **12.83** | 12.23% | **+53.0%** | Quan s'acaben les bicis, les vendes es tallen i el model clàssic falla estrepitosament. |
| | `stockout = 0` | 19.061 | 19.06 | 18.40% | 14.08 | 13.59% | **+26.1%** | Funcionament normal amb estoc suficient. |

## 7. Quin mes o quin any altera les dades? Càlcul de MAE i WAPE per Mesos i per Anys

Vam fer un estudi temporal específic per esbrinar si hi ha mesos o anys concrets que desvien o alteren les dades, i com podem aprofitar aquest descobriment per a millorar les nostres prediccions:

### A) Anàlisi per Mesos (Gener a Desembre de 2025)

- **Mesos que alteren les dades cap amunt:** **Juliol (MAE 38.06)** i **Abril (MAE 33.89)** en el model regional. Juliol és el mes amb més vendes de tot l'any (2.432 bicis) i Abril és l'inici del bon temps (2.339 bicis). Com que una mitjana anual plana prediu unes 100 bicis per sèrie, en aquests mesos es queda curta per més de 30-38 bicis en cada botiga!
- **Mesos que alteren les dades cap avall:** **Gener (1.414 bicis)** i **Febrer (1.467 bicis)**, on les vendes cauen gairebé a la meitat respecte a l'estiu.
- **Com millorem les prediccions?:** En incorporar el **mes del calendari (`month`)** al nostre model de 5 variables, l'error de Juliol cau de 38.06 a **17.06**, i el d'Abril cau de 33.89 a **18.94**, reduint el MAE global de 20.28 a **14.62**!

### B) Anàlisi per Anys (2021 a 2025)

- **L'any que més altera les dades és el 2021:**
  - En 2021, les vendes totals van ser de només **19.930 unitats** (mitjana de 92.27 bicis/mes) i va registrar **50 ruptures d'estoc**. Era l'any de llançament/post-pandèmia amb problemes de transport i subministrament.
  - En 2022 van créixer un **+4.13%** (20.753), en 2023 un altre **+4.03%** (21.589), en 2024 van fer un petit estancament (-0.32%, 21.520) i en 2025 van tornar a créixer un **+4.18%** (22.420).
- **Com altera l'any 2021 la mitjana d'entrenament?:**
  - Si entrenem amb tots els 4 anys (`2021-2024`), l'any 2021 **arrossega la mitjana cap avall**, donant un MAE en 2025 de **20.28**.
  - Si entrenem **sense el 2021** (`2022-2024`), el MAE millora directament a **19.92**.
  - Si entrenem només amb els **anys recents** (`2023-2024`), el MAE millora encara més a **19.65**.
  - I si apliquem el **factor de tendència anual de producte** (+4.7% en elèctriques) i el límit físic d'estoc (`min(pred, stock_units)`), aconseguim el nostre millor rècord: **14.19 de MAE** (WAPE **13.68%**).

## 8. Com entenem i interpretem l'error des del punt de vista pràctic

- **Què vol dir un MAE de 14.19?:** El MAE (Mean Absolute Error) ens diu que de mitjana ens equivoquem per unes 14 bicicletes al mes en cada grup (per exemple, si la predicció diu 80 bicis elèctriques a València per web, el valor real estarà normalment al voltant de 66 o 94). Per a ser un model que no usa Machine Learning avançat sinó mitjanes i lògica de negoci, és una precisió molt bona.
- **Què vol dir un WAPE de 13.68%?:** És el percentatge d'error sobre totes les bicicletes venudes per l'empresa en 2025. Un 13.7% d'error significa que encertem més del 86% de tot el volum de vendes de l'any.
- **La millora del límit d'estoc (*stock capping*):** Vam aplicar una regla molt simple de sentit comú de programador: mai podem vendre més bicis de les que tenim a la botiga (`min(pred, stock_units)`). Només afegint eixa restricció lògica, el nostre error mitjà va baixar més d'1 bicicleta (de 15.64 a 14.62 de MAE).
- **La tendència de creixement:** Vam comprovar que les bicicletes elèctriques creixien a un ritme del +4.7% cada any. En aplicar aquest creixement al càlcul de train, el model va millorar fins a **14.19 de MAE**.

## 7. Demostració pràctica de per què està prohibit usar `stockout` (fuga de dades)

Per demostrar al professor que hem entès perfectament què és la fuga de dades (*data leakage*), vam provar a ficar a propòsit la variable `stockout` dins d'un model de baseline:

- **Resultat ficant la variable prohibida:** MAE de 20.46 unitats.
- **Per què no té cap sentit usar-la?:** Perquè quan una botiga obri el dia 1 de mes per a fer comandes, ningú pot saber si a final de mes s'acabaran les bicis o no. Si uses una columna que només se sap a final de mes, a la pràctica no et serveix de res perquè no la tindràs quan hages de prendre la decisió.

## 8. El nostre objectiu per a la Setmana 3

La marca que hem d'intentar superar a la Setmana 3 quan entrenem models de Machine Learning com la regressió regularitzada (Ridge) és baixar d'aquestes **14.19 bicis de MAE** (o com a mínim de les **18.94 bicis** de la referència de l'any passat `lag_12`).

## 9. Com anem i pròxim pas

- **Com anem:** Molt bé, tenim el codi net i reproduïble, el notebook funciona sense fallades, s'han provat 124 models i s'han exportat les dades per a Power BI.
- **Pròxim pas (Setmana 3):** Entrenar i comparar models de Machine Learning d'aprenentatge automàtic regularitzats (com Ridge) sobre les dades de 2021-2024 i mesurar si milloren el nostre baseline en 2025.

## Fitxers i documents de treball

- Notebook de preparació i dades: `notebooks/02_preparacio_baseline.ipynb`
- Notebook de visualització completa i diagnòstics: `notebooks/prova_visualitzacio.ipynb`
- Rànquing dels 124 models provats: `data/derived/powerbi_ranking_baselines_complet.csv`
- Taula amb les prediccions i errors de 2025: `data/derived/powerbi_prediccions_val_2025.csv`
- Sèrie temporal completa (2021-2025): `data/derived/powerbi_serie_temporal_2021_2025.csv`
- Taula resum de baselines: `data/derived/baseline_resultats.csv`
- Particions d'anys: `data/derived/particions.csv`
- Taula de variables admeses i excloses: `data/derived/predictors_admesos.csv`

## Adjunts

- `notebooks/02_preparacio_baseline.ipynb`
- `notebooks/prova_visualitzacio.ipynb`
- `data/derived/powerbi_ranking_baselines_complet.csv`
- `data/derived/powerbi_prediccions_val_2025.csv`
- `data/derived/powerbi_serie_temporal_2021_2025.csv`
- `data/derived/baseline_resultats.csv`
- `data/derived/particions.csv`
- `data/derived/predictors_admesos.csv`
- `evidencies/s2_grafic1_top_vs_pitjors.png` fins a `evidencies/s2_grafic12_fuga_dades_stockout.png`
