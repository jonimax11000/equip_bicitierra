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
