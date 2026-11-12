# Memòria final — BiciTierra Market

## 1. Resum executiu

Problema, proposta i valor per a l'empresa. …

## 2. Dades i flux de treball

Fonts sintètiques, granularitat, qualitat, transformacions, eines i
dependències. …

## 3. Predicció

Variable objectiu, predictors, dates de les particions, models, mètriques
i elecció. …

## 4. Segmentació

Variables, tècnica, perfils, interpretació i accions. …

## 5. Proves i resultats

Errors, resultats reservats, dashboard i recomanacions. …

### Anàlisi de dos casos d'error en la prova de 2026

En la prova de gener–juny de 2026 el model `ridge_100` té un MAE de 16,14 bicicletes i un WAPE de 13,53%, pitjor que en la validació de 2025 (MAE 12,05 i WAPE 11,61%). Hem mirat dos dels deu pitjors errors (`s5_avaluacio_test_2026.csv`, ordenat per `abs_error`).

**Cas 1 · ecommerce | urban | metro, abril de 2026 (error de 98 unitats).** Es van vendre 328 bicicletes i el model en va predir 230. L'estoc era de 356 i `stockout` és 0, però les vendes van arribar al 92% de l'estoc: no hi ha rotura, però quasi. Aquest mes hi havia campanya de primavera. `lag_1` (març) era 230 i `lag_12` (abril de 2025) era 234, així que els dos retards apuntaven a unes 230 bicicletes i la realitat va ser un 43% més alta. La predicció (229,9) va quedar pràcticament igual que `lag_1`. Un salt d'aquest tamany no es podia veure amb la informació que tenia el model abans del mes.

**Cas 2 · ecommerce | mountain | metro, febrer de 2026 (error de 43 unitats).** Es van vendre 158 bicicletes i el model en va predir 115. L'estoc era de 161 i `stockout` és 0: les vendes es van quedar a 3 unitats de l'estoc, sense arribar a la rotura. No hi havia campanya. `lag_1` (gener) era 107 i `lag_12` (febrer de 2025) era 127, tots dos per davall de les 158 vendes reals. El model va predir 115, entre els dos retards, i la demanda va pujar per damunt d'ambdós.

**Què tenen en comú.** `metro` i `urban` es repeteixen en els deu pitjors errors: 7 dels 10 són de `metro` i 7 de `urban`, quan cadascun representa un terç de les files. L'error mitjà de `metro` és 21,7 unitats, davant de 13,6 de `coast` i 13,1 de `inland`. En els dos casos `stockout` és 0, així que l'estoc no va limitar les vendes: la demanda va ser realment alta i el model es va quedar curt. També en els dos casos la predicció queda per davall de les vendes i prop dels retards (230 i 234 en abril; 107 i 127 en febrer), com si el model seguira el que havia passat abans i no captara la pujada del mes.

**Límit.** El model aprén relacions entre variables, no causes, i les dades són sintètiques; per això no podem afirmar que la campanya de primavera ni un estoc ajustat siguen la raó real d'aquests errors, només que són coherents amb el que veiem.

### Recomanacions per a juliol de 2026

La previsió de juliol (18 sèries) és una previsió i no un resultat: no hi ha venda real de juliol i no podem calcular cap mètrica per a eixe mes. Les dues recomanacions es basen en la previsió de `s5_previsio_juliol_2026.csv` i en els errors que hem vist en la validació de 2025 i en la prova de 2026.

**Recomanació d'estoc.** Hi ha 3 sèries amb ruptura segura (demanda per damunt de l'estoc) i 3 en alerta crítica. Proposem actuar primer sobre dues:
- `store | electric | inland`: 45 unitats d'estoc davant d'una demanda prevista de 57,2. Cal moure estoc d'una altra regió cap a eixa botiga abans de juliol.
- `ecommerce | mountain | inland`: 117 d'estoc davant de 108,3 de demanda (92,6%). Com és el canal en línia, no una botiga, caldria reforçar l'estoc disponible per a la venda en línia d'eixa regió des d'una altra regió.

Proposem també avisar abans: en comptes d'esperar al 90% de tensió, posar l'alerta a partir del 85%. El motiu és que el model fa un error mitjà d'unes 16 bicicletes (WAPE del 13,5%) i en la prova de 2026 es va quedar curt de mitjana en 14 unitats; amb eixe marge, una sèrie al 90% pot acabar en ruptura. Amb el 85% entrarien quatre sèries més: `store | mountain | inland` (85,7%), `store | electric | metro` (86,4%), `ecommerce | electric | coast` (87,5%) i `ecommerce | electric | inland` (88,0%). **Confiança: mitjana.** Les sèries en ruptura segura (per exemple, 127% en `store | electric | inland`) són fiables encara que el model s'equivoque; les que estan prop del 90–100% depenen de l'error del model.

**Recomanació de campanya.** En la prova de 2026 l'error amb campanya de primavera va ser de 26,1 unitats, quasi el doble que sense campanya (14,7), i el model va predir per davall de les vendes reals (+26,1 de mitjana amb campanya i +12,6 sense). En la validació de 2025, les 10 files amb campanya d'estiu també es van quedar curtes (+10,6 de mitjana). En juliol hi ha campanya d'estiu en 16 de les 18 sèries. Proposem dues accions:
- **Prudència amb la previsió:** en les sèries amb campanya, tractar la previsió com un mínim i no com una xifra segura, i baixar l'alerta d'estoc fins al 80% durant l'estiu si no es fa res més.
- **Registrar l'efecte de la campanya:** anotar les vendes extra de cada campanya perquè el model puga aprendre quant empenta de debò. Ara només sap que hi ha campanya, no quant.

**Confiança: mitjana-baixa en els mesos amb campanya**, perquè l'error es quasi duplica. A més, la prova de 2026 va de gener a juny i no té cap mes d'estiu, així que no podem comprovar com de bo és el model en juliol. El model sí ha vist estius en l'entrenament (2022–2024) i en la validació de 2025, però la tendència a quedar-se curt en campanya fa pensar que també ho farà en juliol. Això és una sospita basada en pocs casos, no una prova. Com en tot aquest projecte, les dades són sintètiques i les relacions que aprén el model no són causes.

## 6. Límits i millores

Què no es pot concloure, riscos i següents passos. …

## 7. Repartiment del treball

Aportacions, decisions compartides i dificultats resoltes. …

## Autoavaluació de l'equip

- Qui ha assumit cada part (anàlisi, dades, modelatge, segmentació,
  visualització, documentació): …
- Millor decisió i evidència que la sustenta: …
- Problema més costós i com s'ha resolt: …
- Què canviaríeu si tornàreu a començar: …
- Nivell d'autonomia i suport necessari: …
- Cada membre: una aportació concreta i un aspecte a reforçar: …
