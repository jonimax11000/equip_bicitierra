# Guion de defensa · BiciTierra Market (10 min de exposición + 10 min de ejecución)

Defensa conjunta. Exposición (10 min): Jonathan 5 min (diapositivas 1–8: problema, datos, modelos y prueba 2026) y Manuel 5 min (diapositivas 9–15: herramientas, segmentos, decisiones, límites y cierre). Ejecución en directo (10 min): Jonathan los notebooks de modelos (≈ 4:50 hablando) y Manuel la segmentación y Power BI (≈ 3:00 hablando). En total, Jonathan ≈ 9:50 y Manuel ≈ 8:10. Cada uno tiene que poder contestar preguntas de todo.

Borrador montado con las respuestas de Manuel. Hay que leerlo en voz alta con cronómetro y cambiar lo que no suene natural.

## Mapa de diapositivas (cronómetro desde el inicio)

| Minuto | Diapositiva                           | Quién   | Cuándo se pasa                                                                                                        |
| :----- | :------------------------------------ | :------- | :--------------------------------------------------------------------------------------------------------------------- |
| 0:00   | 1 · Portada                          | Jonathan | Al empezar: saludo y presentación.                                                                                    |
| 0:10   | 2 · Agenda                           | Jonathan | Tras el saludo: «10 min contando, 10 ejecutando».                                                                    |
| 0:20   | 3 · Problema                         | Jonathan | Al empezar «BiciTierra vende bicicletas…».                                                                          |
| 1:05   | 4 · Datos: tres ficheros             | Jonathan | Al empezar «Usamos tres ficheros…».                                                                                 |
| 2:00   | 5 · Datos: anti-fuga                 | Jonathan | Al decir «Una regla importante…».                                                                                   |
| 2:30   | 6 · Modelos: ganó Ridge             | Jonathan | Al empezar «Primero fijamos dos referencias…».                                                                      |
| 3:40   | 7 · Prueba 2026 (gráfica izquierda) | Jonathan | Al decir «La prueba de 2026…».                                                                                      |
| 4:10   | 8 · Prueba 2026 (gráfica derecha)   | Jonathan | Al decir «Las ventas medias de 2026…».                                                                              |
| 5:00   | 9 · Herramientas utilizadas          | Manuel   | Manuel toma la palabra: «Usadas».                                                                                    |
| 5:45   | 10 · Herramientas descartadas        | Manuel   | Al empezar «Probadas y descartadas».                                                                                 |
| 6:35   | 11 · Segmentos                       | Manuel   | Al empezar «K-Means con k=4…».                                                                                      |
| 7:35   | 12 · Pareto 32 % / 66 %              | Manuel   | Al acabar los cuatro perfiles: «Y lo más importante…».                                                             |
| 7:50   | 13 · Julio: mover stock              | Manuel   | Al empezar «Stock».                                                                                                  |
| 8:45   | 14 · Campaña                        | Manuel   | Al empezar «Campaña».                                                                                               |
| 9:15   | 15 · Límites y cierre               | Manuel   | Al empezar «Los datos son sintéticos…».                                                                            |
| 10:00  | 16 · Ejecución en directo           | Los dos  | Con «Ahora os lo enseñamos funcionando»: 10 s en pantalla y se cambia a Jupyter (minuto a minuto en el apartado 8). |
| 17:30  | 17 · Power BI                        | Manuel   | Al acabar el notebook 04: 10 s en pantalla y se cambia a la pestaña de Power BI.                                      |

Regla: se cambia de diapositiva **al decir la primera frase** de la marca ▶, no antes. Si vais tarde, recortad texto, no saltéis diapositivas.

## 0. Apertura (dentro del primer minuto) · JONATHAN

> ▶ **0:00 · Diapositiva 1 «Portada»**

Buenos días. Somos Jonathan y Manuel, y os presentamos BiciTierra Market: una previsión de ventas y una segmentación de clientes.

> ▶ **0:10 · Diapositiva 2 «Agenda»**

Vamos a dedicar 10 minutos a contar qué hemos hecho y con qué herramientas, y otros 10 a ejecutarlo en directo.

## 1. Problema (1 min) · JONATHAN

> ▶ **0:20 · Diapositiva 3 «Problema»**

BiciTierra vende bicicletas en tienda y online, y cada mes tiene que decidir cuánto stock tener en cada sitio. Si se queda corta, pierde ventas. Si le sobra, tiene bicis paradas.

Hemos hecho dos cosas. Primero, una previsión mensual de ventas por canal, línea de producto y región. Segundo, una segmentación de 2.000 clientes en 4 perfiles, con una acción comercial para cada uno.

La cifra que me quedaría: nuestro modelo se equivoca de media unas 14,4 bicis por serie y mes en la prueba de 2026, un 12,1 % de las ventas, y mejora un 32,2 % al método simple de copiar el mismo mes del año pasado.

## 2. Datos (1,5 min) · JONATHAN

> ▶ **1:05 · Diapositiva 4 «Tres ficheros y una regla de oro»**

Usamos tres ficheros. Las ventas, con 1.188 filas de 18 series mensuales, desde enero de 2021 hasta junio de 2026. Los 2.000 clientes. Y la entrada de julio de 2026: las 18 combinaciones con lo que se sabe antes de empezar el mes, como stock inicial, márquetin, descuento previsto, precio y campaña. Eso no son ventas: es lo que le damos al modelo para que prediga julio.

Los datos no venían limpios. Había descuentos y márquetin vacíos, y no los rellenamos con 0 porque no saber no es lo mismo que cero. Había 30 gastos anuales de clientes vacíos, que reconstruimos con ticket medio por pedidos porque coincide al céntimo. Y hay que recordar que, cuando se agota el stock, la venta registrada queda recortada: venta no es lo mismo que demanda.

> ▶ **2:00 · Diapositiva 5 «Si el modelo ve el mes, hace trampa»**

Una regla importante: al modelo solo le damos lo que se sabe antes de empezar el mes. Si le diéramos los ingresos reales de ese mes o si hubo rotura, haría trampa: saldría muy bien, pero en la vida real esos datos no existen cuando se planifica. Lo comprobamos en un gráfico. Además, ventas y clientes no se pueden unir porque no comparten ninguna clave.

## 3. Comparativa de modelos (2,5 min) · JONATHAN

> ▶ **2:30 · Diapositiva 6 «Ganó un modelo sencillo: Ridge»**

Primero fijamos dos referencias sencillas: la media histórica de cada serie y el mismo mes del año anterior. Ese segundo método capta la estacionalidad, pero no sabe nada de descuentos ni campañas. Es el mejor de los dos.

Después probamos 187 modelos globales y 14 segmentados. Dividimos el bloque 2022–2025 (864 filas) con `train_test_split` 80/20 estratificado por serie (`random_state=42`): 691 filas para entrenar y 173 para test interno. Aplicando la regla de elegir un modelo lineal interpretable con el menor RMSE, ganó `Ridge (alpha=200)` sobre `S5_top_correlacio` (MAE 9,71, WAPE 10,0 %, RMSE 13,17), mejor incluso que los árboles porque la relación con `stock_units`, `lag_1` y `lag_12` es continua y aditiva.

Había un Ridge segmentado por producto (`alpha=50`) con MAE algo más bajo (9,55), pero el bootstrap mensual demostró que la diferencia no es significativa (el intervalo de confianza incluye el 0), así que mantuvimos el modelo único por simplicidad antes de mirar 2026.

> ▶ **3:40 · Diapositiva 7 «La prueba de 2026 se miró una sola vez» (gráfica izquierda)**

La prueba de 2026 (enero a junio, 108 filas) la miramos una sola vez. El error subió frente al test interno: MAE 14,40 frente a 9,71, y WAPE 12,1 % frente a 10,0 %. No cambiamos el modelo: lo explicamos.

Qué significa el 14,4: de media, en cada serie y mes, el modelo se equivoca en unas 14 bicis. El WAPE es ese mismo error en proporción a las ventas totales.

> ▶ **4:10 · Diapositiva 8 «La prueba de 2026 se miró una sola vez» (gráfica derecha)**

Las ventas medias de 2026 subieron a 119,2 bicis frente a 100,6 en entrenamiento y el modelo se quedó corto de media unas 11,5 bicis. Aun así, mejora claramente al mismo mes del año pasado (21,24) y a la media de grupo (25,79).

Miramos dos de los peores errores. En `ecommerce | urban | metro`, en abril, el modelo predijo 232,1 y se vendieron 328. En `ecommerce | mountain | metro`, en febrero, predijo 119,1 y se vendieron 158, sin campaña. En ambos casos el modelo se quedó pegado al nivel de los meses anteriores. No podemos decir que la campaña sea la causa, solo que encaja.

## 4. Herramientas usadas y descartadas (1,5 min) · MANUEL

> ▶ **5:00 · Diapositiva 9 «Herramientas utilizadas»** · Manuel toma la palabra

**Usadas.** `pandas` y `NumPy` para limpiar y crear `lag_1` y `lag_12` con `groupby().shift()` por serie, sin rellenar nulos con 0. `scikit-learn` para todo el modelado: `train_test_split`, un `Pipeline` con `SimpleImputer`, `StandardScaler` y `Ridge` que solo se ajusta con el 80 % de entrenamiento, los 201 modelos comparados, y `KMeans` y `DBSCAN` para clientes. `SHAP` y `LIME` para explicar el modelo: en un lineal SHAP es exacto; LIME solo como apoyo (R² local 0,66). `matplotlib` y `seaborn` para todas las gráficas de `evidencies/`. `Power BI` para el panel, que lee un Excel exportado por los notebooks. Y `Jupyter`, Git con ramas y PR en GitHub, y `python-docx` para generar la memoria.

> ▶ **5:45 · Diapositiva 10 «Lo que probamos y descartamos, y por qué»**

**Probadas y descartadas.** El polinómico de grado 2 con Ridge tenía el MAE nominal más bajo (9,69), pero peor RMSE y es difícil de explicar. Árboles, `RandomForest` (10,58), `GradientBoosting` (10,08) y `SVR` quedaron por detrás de Ridge porque la relación es lineal y aditiva. El Ridge segmentado por producto no mejora de forma significativa (el IC95 del bootstrap incluye el 0). `LabelEncoder` pierde 0,2 bicis frente a One-Hot e inventa un orden entre categorías. `MAPE` se dispara con ventas pequeñas, así que usamos MAE y WAPE. `stratify=y` falla con un objetivo continuo, así que estratificamos por serie. Y K-Means con k=6 parte a los VIP sin dar acciones nuevas.

## 5. Segmentos (1,5 min) · MANUEL

> ▶ **6:35 · Diapositiva 11 «Cuatro perfiles de clientes, cuatro acciones»**

K-Means con k=4, a partir de recencia, frecuencia, gasto, devoluciones y antigüedad.

- **VIPs recurrentes:** son el 31,9 % de los clientes y generan el 66,4 % de la facturación. Acción: programa de club con línea directa, revisión anual y novedades eléctricas en exclusiva.
- **Ocasionales estables:** el 40,4 %. Prácticamente no devuelven. Acción: venta cruzada de accesorios por correo y descuento a partir de la cuarta compra.
- **Frecuentes con alta devolución:** compran mucho pero devuelven el 30 %. Acción: guía interactiva de tallas, chat técnico antes de la venta y ajuste gratuito en tienda.
- **Inactivos:** el 11,8 %, más de 8 meses sin comprar, con un ticket histórico de unos 220 € y el mayor interés en taller. Acción: cupón de ajuste gratuito de cadena y frenos, y descuento en la puesta a punto.

> ▶ **7:35 · Diapositiva 12 «El 32 % de los clientes da el 66 % del dinero»**

Y lo más importante: el 32 % de los clientes genera el 66 % de la facturación. Por eso el club VIP es la acción prioritaria.

La silueta es modesta (0,247): los perfiles son orientativos, no fronteras exactas.

## 6. Decisiones (1 min) · MANUEL

> ▶ **7:50 · Diapositiva 13 «Julio: no hay que comprar, hay que mover»**

**Stock.** Para julio reentrenamos el modelo elegido con todo el histórico conocido hasta junio de 2026 (972 filas). En julio hay stock de sobra en total (2.951 frente a 2.513,1 de demanda estimada, 2.467 censadas), así que no hay que comprar en global, hay que mover entre series y siempre dentro de la misma línea de producto. Por ejemplo, a `store | electric | inland` (tensión 139,1 %) le faltan unas 18 bicis y se las podemos dar desde `ecommerce | electric | metro`, que tiene unas 66 de margen; y a `store | mountain | metro` (tensión 126,0 %) le faltan unas 28, que cubrimos con montaña de `coast` o `metro`. Proponemos además vigilar a partir del 85 % de stock en vez del 90 %, porque el error medio ronda las 14 bicis. Confianza media.

> ▶ **8:45 · Diapositiva 14 «Campaña: la previsión es un mínimo, no una cifra segura»**

**Campaña.** En julio hay campaña de verano en 16 de las 18 series, y en la prueba de 2026 con campaña `spring` el modelo se equivocó casi el doble (22,7 frente a 13,2). Hay que tratar la previsión como un mínimo orientativo y anotar cuántas ventas extra produce cada campaña para que el modelo aprenda cuánto pesa. Confianza media-baja, porque la prueba de 2026 no incluye ningún verano.

## 7. Límites y cierre (1 min) · MANUEL

> ▶ **9:15 · Diapositiva 15 «Qué no sabemos y qué haríamos después»**

Los datos son sintéticos y las relaciones que aprende el modelo no son causas. Cuando se agota el stock, la venta registrada se recorta y no es la demanda real, y el modelo aprende de esos datos recortados. Casi todas las series tienen campaña, así que no se puede separar su efecto. Y con solo 18 series, las tendencias son pistas, no pruebas.

Lo siguiente que haríamos: añadir un término de tendencia o intensidad de campaña y modelar la demanda no censurada para evitar el sesgo en los picos.

Recomendación final: mover stock antes de julio, y no fiarse de la previsión en las series con campaña.

> ▶ **10:00 · Diapositiva 16 «Lo que ejecutamos delante del tribunal»** · 10 s en pantalla y se cambia a Jupyter

Frase de paso: «Ahora os lo enseñamos funcionando».

## 8. Ejecución en directo (10 min, del 10:00 al 20:00) · LOS DOS

**Antes de entrar:** kernel de `.equip_biciterra_venv` arrancado y los tres notebooks ejecutados de arriba abajo, cada uno en su pestaña; Power BI web abierto con el informe `BiciTierra_Informe_2026` en modo Visualización. En directo **solo se relanzan las celdas marcadas con ▶** (tardan segundos); el resto se enseña con la salida que ya tienen. Las celdas se cuentan desde 0 incluyendo las de texto; en Jupyter se buscan por su primera línea, que va entre comillas. Si algo falla, no se depura: se enseña la salida guardada o el CSV.

| Min          | Quién   | Qué se abre                                      |
| :----------- | :------- | :------------------------------------------------ |
| 10:00–13:00 | Jonathan | `notebooks/03_modelatge_sklearn.ipynb`          |
| 13:00–16:00 | Jonathan | `notebooks/05_prova_final_i_previsio.ipynb`     |
| 16:00–17:30 | Manuel   | `notebooks/04_segmentacio_clients.ipynb`        |
| 17:30–20:00 | Manuel   | Power BI web: informe `BiciTierra_Informe_2026` |

### 8.1 Notebook 03 · Comparativa y elección del modelo (10:00–13:00) · JONATHAN

> ▶ **10:00 · Cambiar a la pestaña de `03_modelatge_sklearn.ipynb`.**

Este es el notebook donde elegimos el modelo. Parte del CSV original de ventas, 1.188 filas, y al final deja el modelo congelado en un fichero JSON que es lo que usa el resto del proyecto.

> ▶ **10:15 · Celda 5, «for lag in [1, 2, 3, 12]:». Ejecutarla.**

Aquí pasan tres cosas. Primero creamos `lag_1` y `lag_12`, las ventas del mes anterior y del mismo mes del año pasado, siempre dentro de cada serie con `groupby().shift()`, para que ningún mes vea el futuro. Segundo, quitamos 2021, porque no tiene `lag_12`, y apartamos los seis meses de 2026, que no se tocan hasta el final. Tercero, el `train_test_split` 80/20 con semilla 42, estratificado por serie: 691 filas para entrenar y 173 para comparar. Estratificamos por serie y no por `y` porque `y` es un número continuo y scikit-learn da error.

> ▶ **10:55 · Bajar a la celda 10, «def cap(frame, prediction):». Solo enseñar la salida.**

Estas son las referencias: la media de cada serie da un MAE de 14,3 y copiar el mismo mes del año pasado da 13,8. Cualquier modelo tiene que bajar de ahí. Aquí también está la regla `cap`: nunca predecimos más bicis de las que hay en stock.

> ▶ **11:15 · Celda 12, «NUM_BASE = [...]». Solo la salida.**

Primera herramienta descartada: `LabelEncoder`. Con One-Hot el error baja unas 0,2 bicis y no inventamos un orden entre canales o regiones.

> ▶ **11:30 · Celda 24, «cataleg_models = [». Ejecutarla.**

Esta es la celda clave. Entrena los 187 modelos globales, cada uno dentro de un `Pipeline` con imputador por mediana, escalado y el modelo, y aplica la regla que fijamos antes de ver los resultados: entre los modelos lineales interpretables que están a menos de 0,1 bicis del mejor, nos quedamos con el de menor RMSE. Sale `Ridge` con `alpha=200`: MAE 9,71, RMSE 13,17, el más bajo de todos, y R² de 0,92. El mejor MAE nominal era un polinómico, pero solo gana por 0,025 bicis, tiene peor RMSE y no se puede explicar.

> ▶ **12:15 · Abrir `data/derived/s3_model_seleccionat.json`.**

Este fichero es el contrato: el notebook 05 lo lee y no vuelve a elegir nada.

> ▶ **12:30 · Celdas 25 y 27. Solo las salidas.**

Los árboles quedan detrás: RandomForest 10,6 y GradientBoosting 10,1, porque la relación es lineal. Y el Ridge segmentado por producto saca 9,55, pero el bootstrap da un intervalo que incluye el cero, así que no compensa tener tres modelos.

### 8.2 Notebook 05 · Prueba 2026, explicabilidad y julio (13:00–16:00) · JONATHAN

> ▶ **13:00 · Cambiar a la pestaña de `05_prova_final_i_previsio.ipynb`. Celda 2, solo la salida.**

Este notebook no elige nada: lee el JSON y rehace las mismas particiones con la misma semilla.

> ▶ **13:10 · Celda 4, «NUM_BASE = [...]». Ejecutarla.**

Aquí está el Pipeline congelado: imputador, escalado y Ridge con alpha 200. Se ajusta solo con las 691 filas de entrenamiento. Sobre el test y sobre 2026 solo se hace `predict`, así que las medianas y las medias nunca ven datos de prueba.

> ▶ **13:30 · Celda 6, «pred_tr = cap(train, ...)». Ejecutarla.**

Y esta es la prueba de 2026, que miramos una sola vez. En entrenamiento el error es 10,6 y en test 9,7, así que no hay sobreajuste. En 2026 sube a 14,4, con un WAPE del 12 %. La razón: las ventas medias suben a 119 bicis y el modelo se queda corto unas 11. No cambiamos el modelo después de verlo: lo explicamos.

> ▶ **14:00 · Celda 9, solo la salida.**

Frente a las referencias en 2026: 25,8 la media y 21,2 el mismo mes del año pasado. Mejoramos un 32 %.

> ▶ **14:15 · Celda 14, «scaler_model = ...». Ejecutarla. Después enseñar la salida de la 15.**

SHAP. En un modelo lineal es exacto: el valor base es 102,7 bicis y la suma de contribuciones da justo la predicción. Lo que más pesa es el stock planificado, después el mes anterior y el mismo mes del año pasado. Ojo: eso no quiere decir que más stock haga vender más; el stock se planifica según la demanda esperada.

> ▶ **14:45 · Celda 16, solo la salida.**

LIME, sobre el peor error, abril en ecommerce urbana en metro. Su ajuste local es de 0,66, así que lo usamos solo de apoyo.

> ▶ **15:00 · Celda 20, «# Reentrenem la mateixa arquitectura». Ejecutarla.**

Para julio sí usamos todo lo conocido: el mismo Pipeline, reentrenado con las 972 filas hasta junio de 2026. Para evaluar no podíamos tocar 2026; para predecir, tenemos que usarlo.

> ▶ **15:25 · Celda 22, «total_estoc = ...». Ejecutarla.**

El balance: 2.951 bicis en stock frente a 2.513 de demanda estimada. Hay cuatro series en ruptura y cinco en alerta. Por eso decimos que no hay que comprar, sino mover stock dentro de la misma línea.

> ▶ **15:45 · Abrir `data/derived/s5_previsio_juliol_2026.csv` y pasar la palabra.**

Esto es lo que lee Power BI. Manuel os enseña los clientes.

### 8.3 Notebook 04 · Segmentación de clientes (16:00–17:30) · MANUEL

> ▶ **16:00 · Cambiar a la pestaña de `04_segmentacio_clients.ipynb`. Celda 5, «# Recuperació exacta de annual_spend». Ejecutarla.**

Partimos de los 2.000 clientes. Había 30 gastos anuales vacíos y los recuperamos sin inventar nada: el gasto anual es exactamente ticket medio por número de pedidos, y cuadra al céntimo.

> ▶ **16:20 · Celdas 7 y 9, solo las salidas.**

Usamos cinco variables: días desde la última compra, pedidos, gasto, devoluciones y antigüedad. Las escalamos para que los euros no dominen la distancia. El ticket medio lo dejamos fuera porque duplicaría el peso del dinero.

> ▶ **16:40 · Celda 11, «k_range = range(2, 8)». Ejecutarla.**

Probamos de 2 a 7 grupos. El codo está en cuatro, con una silueta de 0,247. Seis tiene algo más de silueta, pero parte a los VIP sin dar acciones distintas.

> ▶ **17:00 · Celda 15, ejecutarla. Después la salida de la 17.**

Con distintas semillas salen prácticamente los mismos grupos: ARI de 0,993 a 0,995. Y DBSCAN, como contraste, marca 171 clientes como casos extremos, que revisamos aparte.

> ▶ **17:15 · Celda 23, solo la salida.**

Y los cuatro perfiles en unidades reales: los VIP son el 32 % de los clientes y dan el 66 % de la facturación. Todo esto se exporta para Power BI.

### 8.4 Power BI (17:30–20:00) · MANUEL

Informe: **`BiciTierra_Informe_2026`** en Power BI web (Mi área de trabajo), abierto en modo **Visualización** en otra pestaña antes de entrar. No hace falta pulsar Actualizar: ya lee el Excel con los datos del modelo final. (El informe antiguo `BiciTierra_Informe` tiene cifras viejas: no abrirlo.)

> ▶ **17:30 · Volver al deck, diapositiva 17 «Lo que enseñamos en Power BI», 10 s en pantalla. Después cambiar a la pestaña de Power BI, Página 1.**

Power BI no calcula ningún modelo: lee un Excel con las ventas reales, la previsión de julio del notebook 05 y los segmentos del notebook 04. Arriba, las tarjetas: 119.000 bicis vendidas entre 2021 y 2026, 83,65 millones de ingresos y 2.467 bicis previstas para julio. Debajo, la serie mensual, con los picos de primavera y verano, y las ventas por canal: online vende más que la tienda.

> ▶ **18:00 · Pulsar el botón «store» del segmentador de canal y después «ecommerce». Volver a pulsar para quitar el filtro.**

El panel es interactivo: con el segmentador se ve cada canal por separado. Abajo está la calidad del modelo: se equivoca de media unas 14,4 bicis por serie y mes en 2026, un 32 % menos que copiar el año anterior.

> ▶ **18:30 · Página 2, fila de arriba.**

Clientes: cuatro perfiles con K-Means. Los ocasionales son el grupo más grande, pero en la rosquilla se ve lo importante: los VIP, el 32 % de los clientes, hacen el 66 % de la facturación. Por eso el club VIP es la acción prioritaria. A la derecha, la línea eléctrica es la que más ingresa.

> ▶ **19:00 · Página 2, tabla de riesgo de stock.**

Esta tabla está ordenada por tensión de stock en julio. En rojo, las cuatro series donde la demanda prevista supera el stock, la peor `store | electric | inland` al 139 %. En naranja, cinco alertas por encima del 90 %.

> ▶ **19:25 · Señalar el cuadro «Què fer al juliol».**

Y la decisión: no hay que comprar, hay 2.951 bicis para 2.513 de demanda; hay que mover stock dentro de la misma línea, por ejemplo de eléctricas de metro online a eléctricas de tienda en inland. Avisar desde el 85 %, y tratar la previsión como un mínimo porque casi todas las series tienen campaña.

> ▶ **19:45 · Cierre.**

Esto es todo. Quedamos a vuestra disposición para las preguntas.

**Si Power BI falla:** enseñar las capturas `evidencies/s6_informe2026_pagina_1.png` y `evidencies/s6_informe2026_pagina_2.png`. **Si piden reproducirlo todo:** el comando está en `docs/guia_estudi_defensa.md`, apartado 2.
