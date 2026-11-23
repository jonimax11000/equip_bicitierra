# Guion de defensa · BiciTierra Market (10 min de exposición + 10 min de ejecución)

Defensa conjunta. Exposición (10 min): Jonathan 5 min (problema, datos, modelos), herramientas entre los dos 1,5 min, Manuel 2,5 min (segmentos y decisiones) y cierre entre los dos 1 min. Ejecución en directo (10 min): Jonathan los notebooks de modelos y Manuel la segmentación y Power BI. Cada uno tiene que poder contestar preguntas de todo.

Borrador montado con las respuestas de Manuel. Hay que leerlo en voz alta con cronómetro y cambiar lo que no suene natural.

## Mapa de diapositivas (cronómetro desde el inicio)

| Minuto | Diapositiva | Quién | Cuándo se pasa |
| :-- | :-- | :-- | :-- |
| 0:00 | 1 · Portada | Jonathan | Al empezar: saludo y presentación. |
| 0:10 | 2 · Agenda | Jonathan | Tras el saludo: «10 min contando, 10 ejecutando». |
| 0:25 | 3 · Problema | Jonathan | Al empezar «BiciTierra vende bicicletas…». |
| 1:00 | 4 · Datos: tres ficheros | Jonathan | Al empezar «Usamos tres ficheros…». |
| 1:50 | 5 · Datos: anti-fuga | Jonathan | Al decir «Una regla importante…». |
| 2:30 | 6 · Modelos: ganó Ridge | Jonathan | Al empezar «Primero fijamos dos referencias…». |
| 3:50 | 7 · Prueba 2026 | Jonathan | Al decir «La prueba de 2026…». |
| 5:00 | 8 · Herramientas usadas | Jonathan | Al empezar «Usadas». |
| 5:45 | 9 · Herramientas descartadas | Manuel | Manuel toma la palabra: «Probadas y descartadas». |
| 6:30 | 10 · Segmentos | Manuel | Al empezar «K-Means con k=4…». |
| 7:15 | 11 · Pareto 32 % / 66 % | Manuel | Al acabar los cuatro perfiles: «Y lo más importante…». |
| 8:00 | 12 · Julio: mover stock | Manuel | Al empezar «Stock». |
| 8:35 | 13 · Campaña | Manuel | Al empezar «Campaña». |
| 9:00 | 14 · Límites y cierre | Jonathan → Manuel | Jonathan límites; Manuel desde «Lo siguiente que haríamos…». |
| 10:00 | 15 · Ejecución en directo | Los dos | Con «Ahora os lo enseñamos funcionando»: 10 s en pantalla y se cambia a Jupyter. |
| 17:30 | 16 y 17 · Panel Power BI | Manuel | Solo si Power BI falla: 16 para la página 1, 17 para la página 2. |
| — | 18 · Reproducir desde cero | Los dos | Solo si el tribunal pide reproducirlo todo. |

Regla: se cambia de diapositiva **al decir la primera frase** de la marca ▶, no antes. Si vais tarde, recortad texto, no saltéis diapositivas.

## 0. Apertura (dentro del primer minuto) · JONATHAN

> ▶ **0:00 · Diapositiva 1 «Portada»**

Buenos días. Somos Jonathan y Manuel, y os presentamos BiciTierra Market: una previsión de ventas y una segmentación de clientes.

> ▶ **0:10 · Diapositiva 2 «Agenda»**

Vamos a dedicar 10 minutos a contar qué hemos hecho y con qué herramientas, y otros 10 a ejecutarlo en directo.

## 1. Problema (1 min) · JONATHAN

> ▶ **0:25 · Diapositiva 3 «Problema»**

BiciTierra vende bicicletas en tienda y online, y cada mes tiene que decidir cuánto stock tener en cada sitio. Si se queda corta, pierde ventas. Si le sobra, tiene bicis paradas.

Hemos hecho dos cosas. Primero, una previsión mensual de ventas por canal, línea de producto y región. Segundo, una segmentación de 2.000 clientes en 4 perfiles, con una acción comercial para cada uno.

La cifra que me quedaría: nuestro modelo se equivoca de media unas 14,4 bicis por serie y mes en la prueba de 2026, un 12,1 % de las ventas, y mejora un 32,2 % al método simple de copiar el mismo mes del año pasado.

## 2. Datos (1,5 min) · JONATHAN

> ▶ **1:00 · Diapositiva 4 «Tres ficheros y una regla de oro»**

Usamos tres ficheros. Las ventas, con 1.188 filas de 18 series mensuales, desde enero de 2021 hasta junio de 2026. Los 2.000 clientes. Y la entrada de julio de 2026: las 18 combinaciones con lo que se sabe antes de empezar el mes, como stock inicial, márquetin, descuento previsto, precio y campaña. Eso no son ventas: es lo que le damos al modelo para que prediga julio.

Los datos no venían limpios. Había descuentos y márquetin vacíos, y no los rellenamos con 0 porque no saber no es lo mismo que cero. Había 30 gastos anuales de clientes vacíos, que reconstruimos con ticket medio por pedidos porque coincide al céntimo. Y hay que recordar que, cuando se agota el stock, la venta registrada queda recortada: venta no es lo mismo que demanda.

> ▶ **1:50 · Diapositiva 5 «Si el modelo ve el mes, hace trampa»**

Una regla importante: al modelo solo le damos lo que se sabe antes de empezar el mes. Si le diéramos los ingresos reales de ese mes o si hubo rotura, haría trampa: saldría muy bien, pero en la vida real esos datos no existen cuando se planifica. Lo comprobamos en un gráfico. Además, ventas y clientes no se pueden unir porque no comparten ninguna clave.

## 3. Comparativa de modelos (2,5 min) · JONATHAN

> ▶ **2:30 · Diapositiva 6 «Ganó un modelo sencillo: Ridge»**

Primero fijamos dos referencias sencillas: la media histórica de cada serie y el mismo mes del año anterior. Ese segundo método capta la estacionalidad, pero no sabe nada de descuentos ni campañas. Es el mejor de los dos.

Después probamos 187 modelos globales y 14 segmentados. Dividimos el bloque 2022–2025 (864 filas) con `train_test_split` 80/20 estratificado por serie (`random_state=42`): 691 filas para entrenar y 173 para test interno. Aplicando la regla de elegir un modelo lineal interpretable con el menor RMSE, ganó `Ridge (alpha=200)` sobre `S5_top_correlacio` (MAE 9,71, WAPE 10,0 %, RMSE 13,17), mejor incluso que los árboles porque la relación con `stock_units`, `lag_1` y `lag_12` es continua y aditiva.

Había un Ridge segmentado por producto (`alpha=50`) con MAE algo más bajo (9,55), pero el bootstrap mensual demostró que la diferencia no es significativa (el intervalo de confianza incluye el 0), así que mantuvimos el modelo único por simplicidad antes de mirar 2026.

> ▶ **3:50 · Diapositiva 7 «La prueba de 2026 se miró una sola vez»**

La prueba de 2026 (enero a junio, 108 filas) la miramos una sola vez. El error subió frente al test interno: MAE 14,40 frente a 9,71, y WAPE 12,1 % frente a 10,0 %. No cambiamos el modelo: lo explicamos. Las ventas medias de 2026 subieron a 119,2 bicis frente a 100,6 en entrenamiento y el modelo se quedó corto de media unas 11,5 bicis. Aun así, mejora claramente al mismo mes del año pasado (21,24) y a la media de grupo (25,79).

Qué significa el 14,4: de media, en cada serie y mes, el modelo se equivoca en unas 14 bicis. El WAPE es ese mismo error en proporción a las ventas totales.

Miramos dos de los peores errores. En `ecommerce | urban | metro`, en abril, el modelo predijo 232,1 y se vendieron 328. En `ecommerce | mountain | metro`, en febrero, predijo 119,1 y se vendieron 158, sin campaña. En ambos casos el modelo se quedó pegado al nivel de los meses anteriores. No podemos decir que la campaña sea la causa, solo que encaja.

## 4. Herramientas usadas y descartadas (1,5 min) · JONATHAN usadas, MANUEL descartadas

> ▶ **5:00 · Diapositiva 8 «Lo que hemos usado y para qué»** · habla Jonathan

**Usadas.** `pandas` y `NumPy` para limpiar y crear `lag_1` y `lag_12` con `groupby().shift()` por serie, sin rellenar nulos con 0. `scikit-learn` para todo el modelado: `train_test_split`, un `Pipeline` con `SimpleImputer`, `StandardScaler` y `Ridge` que solo se ajusta con el 80 % de entrenamiento, los 201 modelos comparados, y `KMeans` y `DBSCAN` para clientes. `SHAP` y `LIME` para explicar el modelo: en un lineal SHAP es exacto; LIME solo como apoyo (R² local 0,66). `matplotlib` y `seaborn` para todas las gráficas de `evidencies/`. `Power BI` para el panel, que lee un Excel exportado por los notebooks. Y `Jupyter`, Git con ramas y PR en GitHub, y `python-docx` para generar la memoria.

> ▶ **5:45 · Diapositiva 9 «Lo que probamos y descartamos»** · habla Manuel

**Probadas y descartadas.** El polinómico de grado 2 con Ridge tenía el MAE nominal más bajo (9,69), pero peor RMSE y es difícil de explicar. Árboles, `RandomForest` (10,58), `GradientBoosting` (10,08) y `SVR` quedaron por detrás de Ridge porque la relación es lineal y aditiva. El Ridge segmentado por producto no mejora de forma significativa (el IC95 del bootstrap incluye el 0). `LabelEncoder` pierde 0,2 bicis frente a One-Hot e inventa un orden entre categorías. `MAPE` se dispara con ventas pequeñas, así que usamos MAE y WAPE. `stratify=y` falla con un objetivo continuo, así que estratificamos por serie. Y K-Means con k=6 parte a los VIP sin dar acciones nuevas.

## 5. Segmentos (1,5 min) · MANUEL

> ▶ **6:30 · Diapositiva 10 «Cuatro perfiles de clientes»**

K-Means con k=4, a partir de recencia, frecuencia, gasto, devoluciones y antigüedad.

- **VIPs recurrentes:** son el 31,9 % de los clientes y generan el 66,4 % de la facturación. Acción: programa de club con línea directa, revisión anual y novedades eléctricas en exclusiva.
- **Ocasionales estables:** el 40,4 %. Prácticamente no devuelven. Acción: venta cruzada de accesorios por correo y descuento a partir de la cuarta compra.
- **Frecuentes con alta devolución:** compran mucho pero devuelven el 30 %. Acción: guía interactiva de tallas, chat técnico antes de la venta y ajuste gratuito en tienda.
- **Inactivos:** el 11,8 %, más de 8 meses sin comprar, con un ticket histórico de unos 220 € y el mayor interés en taller. Acción: cupón de ajuste gratuito de cadena y frenos, y descuento en la puesta a punto.

> ▶ **7:15 · Diapositiva 11 «El 32 % de los clientes da el 66 % del dinero»**

Y lo más importante: el 32 % de los clientes genera el 66 % de la facturación. Por eso el club VIP es la acción prioritaria.

La silueta es modesta (0,247): los perfiles son orientativos, no fronteras exactas.

## 6. Decisiones (1 min) · MANUEL

> ▶ **8:00 · Diapositiva 12 «Julio: no hay que comprar, hay que mover»**

**Stock.** Para julio reentrenamos el modelo elegido con todo el histórico conocido hasta junio de 2026 (972 filas). En julio hay stock de sobra en total (2.951 frente a 2.513,1 de demanda estimada, 2.467 censadas), así que no hay que comprar en global, hay que mover entre series y siempre dentro de la misma línea de producto. Por ejemplo, a `store | electric | inland` (tensión 139,1 %) le faltan unas 18 bicis y se las podemos dar desde `ecommerce | electric | metro`, que tiene unas 66 de margen; y a `store | mountain | metro` (tensión 126,0 %) le faltan unas 28, que cubrimos con montaña de `coast` o `metro`. Proponemos además vigilar a partir del 85 % de stock en vez del 90 %, porque el error medio ronda las 14 bicis. Confianza media.

> ▶ **8:35 · Diapositiva 13 «Campaña: la previsión es un mínimo»**

**Campaña.** En julio hay campaña de verano en 16 de las 18 series, y en la prueba de 2026 con campaña `spring` el modelo se equivocó casi el doble (22,7 frente a 13,2). Hay que tratar la previsión como un mínimo orientativo y anotar cuántas ventas extra produce cada campaña para que el modelo aprenda cuánto pesa. Confianza media-baja, porque la prueba de 2026 no incluye ningún verano.

## 7. Límites y cierre (1 min) · LOS DOS (Jonathan límites de modelo y datos, Manuel siguiente paso y recomendación final)

> ▶ **9:00 · Diapositiva 14 «Qué no sabemos y qué haríamos después»** · empieza Jonathan

Los datos son sintéticos y las relaciones que aprende el modelo no son causas. Cuando se agota el stock, la venta registrada se recorta y no es la demanda real, y el modelo aprende de esos datos recortados. Casi todas las series tienen campaña, así que no se puede separar su efecto. Y con solo 18 series, las tendencias son pistas, no pruebas.

> ▶ Misma diapositiva 14: **Manuel toma la palabra** aquí.

Lo siguiente que haríamos: añadir un término de tendencia o intensidad de campaña y modelar la demanda no censurada para evitar el sesgo en los picos.

Recomendación final: mover stock antes de julio, y no fiarse de la previsión en las series con campaña.

> ▶ **10:00 · Diapositiva 15 «Lo que ejecutamos delante del tribunal»** · 10 s en pantalla y se cambia a Jupyter

Frase de paso: «Ahora os lo enseñamos funcionando».

## 8. Ejecución en directo (10 min) · LOS DOS

Kernel de `.equip_biciterra_venv` arrancado y notebooks ejecutados antes de entrar; en directo solo se relanzan las celdas clave y se enseñan los ficheros que generan. Si algo falla, se usan las capturas del deck. Qué decir en cada celda: `docs/guia_estudi_defensa.md`, apartado 6.

| Min | Quién | Qué se abre | Qué se enseña |
| :-- | :-- | :-- | :-- |
| 0–3 | Jonathan | `notebooks/03_modelatge_sklearn.ipynb` | Celda 5: split 80/20 estratificado (691/173). Celda 24: regla de selección → `Ridge (alpha=200)`. Resultado en `data/derived/s3_model_seleccionat.json`. |
| 3–6 | Jonathan | `notebooks/05_prova_final_i_previsio.ipynb` | Celda 6: prueba 2026 una sola vez (MAE 14,40). Celdas 14–15: SHAP; celda 16: LIME. Celda 20: reentreno con 972 filas y previsión de julio en `s5_previsio_juliol_2026.csv`. |
| 6–7,5 | Manuel | `notebooks/04_segmentacio_clients.ipynb` | Nulos de `annual_spend`, codo y silueta, k=4, ARI entre semillas y DBSCAN. |
| 7,5–10 | Manuel | Power BI (`evidencies/BiciTierra_Informe.pbix`) | Pulsar *Actualizar* y recorrer las dos páginas. |

> ▶ Durante la ejecución el deck no se toca. Hacia el **17:30** se abre Power BI. Si falla, volver al deck: **diapositiva 16** para la página 1 y **diapositiva 17** para la página 2. **Diapositiva 18** solo si piden reproducir todo desde cero.

**Guion de Power BI:**

Página 1, ventas y previsión. En 20 segundos se ve cuánto se ha vendido, que el canal online vende más que la tienda y cuánto se prevé en julio, con lo real y la previsión claramente separados.

Página 2, lo más interesante: perfiles de clientes, ingresos por línea de producto y riesgo de stock por serie en julio. Dos datos para enseñar: los VIPs son menos que los ocasionales, pero facturan más de tres veces lo que los ocasionales (66,4 % frente a 20,4 %); y la línea eléctrica ingresa más, aunque la urbana vende más unidades. La decisión que permite: ver dónde mover stock antes de julio.

**Si piden reproducirlo todo:** el orden de los 10 notebooks y el comando están en `docs/guia_estudi_defensa.md`, apartado 2.
