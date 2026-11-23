# Guion de defensa · BiciTierra Market (objetivo: 9 min)

Defensa conjunta. Reparto propuesto: Jonathan 4 min (problema, datos, modelos), Manuel 5 min (segmentos, demo, decisiones) y cierre entre los dos. Cada uno tiene que poder contestar preguntas de todo.

Borrador montado con las respuestas de Manuel. Hay que leerlo en voz alta con cronómetro y cambiar lo que no suene natural.

## 1. Problema (1 min) · JONATHAN

BiciTierra vende bicicletas en tienda y online, y cada mes tiene que decidir cuánto stock tener en cada sitio. Si se queda corta, pierde ventas. Si le sobra, tiene bicis paradas.

Hemos hecho dos cosas. Primero, una previsión mensual de ventas por canal, línea de producto y región. Segundo, una segmentación de 2.000 clientes en 4 perfiles, con una acción comercial para cada uno.

La cifra que me quedaría: nuestro modelo se equivoca de media unas 14,4 bicis por serie y mes en la prueba de 2026, un 12,1 % de las ventas, y mejora un 32,2 % al método simple de copiar el mismo mes del año pasado.

## 2. Datos (1 min) · JONATHAN

Usamos tres ficheros. Las ventas, con 1.188 filas de 18 series mensuales, desde enero de 2021 hasta junio de 2026. Los 2.000 clientes. Y la entrada de julio de 2026: las 18 combinaciones con lo que se sabe antes de empezar el mes, como stock inicial, márquetin, descuento previsto, precio y campaña. Eso no son ventas: es lo que le damos al modelo para que prediga julio.

Los datos no venían limpios. Había descuentos y márquetin vacíos, y no los rellenamos con 0 porque no saber no es lo mismo que cero. Había 30 gastos anuales de clientes vacíos, que reconstruimos con ticket medio por pedidos porque coincide al céntimo. Y hay que recordar que, cuando se agota el stock, la venta registrada queda recortada: venta no es lo mismo que demanda.

Una regla importante: al modelo solo le damos lo que se sabe antes de empezar el mes. Si le diéramos los ingresos reales de ese mes o si hubo rotura, haría trampa: saldría muy bien, pero en la vida real esos datos no existen cuando se planifica. Lo comprobamos en un gráfico. Además, ventas y clientes no se pueden unir porque no comparten ninguna clave.

## 3. Comparativa de modelos (2 min) · JONATHAN

Primero fijamos dos referencias sencillas: la media histórica de cada serie y el mismo mes del año anterior. Ese segundo método capta la estacionalidad, pero no sabe nada de descuentos ni campañas. Es el mejor de los dos.

Después probamos 187 modelos globales y 14 segmentados. Dividimos el bloque 2022–2025 (864 filas) con `train_test_split` 80/20 estratificado por serie (`random_state=42`): 691 filas para entrenar y 173 para test interno. Aplicando la regla de elegir un modelo lineal interpretable con el menor RMSE, ganó `Ridge (alpha=200)` sobre `S5_top_correlacio` (MAE 9,71, WAPE 10,0 %, RMSE 13,17), mejor incluso que los árboles porque la relación con `stock_units`, `lag_1` y `lag_12` es continua y aditiva.

Había un Ridge segmentado por producto (`alpha=50`) con MAE algo más bajo (9,55), pero el bootstrap mensual demostró que la diferencia no es significativa (el intervalo de confianza incluye el 0), así que mantuvimos el modelo único por simplicidad antes de mirar 2026.

La prueba de 2026 (enero a junio, 108 filas) la miramos una sola vez. El error subió frente al test interno: MAE 14,40 frente a 9,71, y WAPE 12,1 % frente a 10,0 %. No cambiamos el modelo: lo explicamos. Las ventas medias de 2026 subieron a 119,2 bicis frente a 100,6 en entrenamiento y el modelo se quedó corto de media unas 11,5 bicis. Aun así, mejora claramente al mismo mes del año pasado (21,24) y a la media de grupo (25,79).

Qué significa el 14,4: de media, en cada serie y mes, el modelo se equivoca en unas 14 bicis. El WAPE es ese mismo error en proporción a las ventas totales.

Miramos dos de los peores errores. En `ecommerce | urban | metro`, en abril, el modelo predijo 232,1 y se vendieron 328. En `ecommerce | mountain | metro`, en febrero, predijo 119,1 y se vendieron 158, sin campaña. En ambos casos el modelo se quedó pegado al nivel de los meses anteriores. No podemos decir que la campaña sea la causa, solo que encaja.

## 4. Segmentos (1,5 min) · MANUEL

K-Means con k=4, a partir de recencia, frecuencia, gasto, devoluciones y antigüedad.

- **VIPs recurrentes:** son el 31,9 % de los clientes y generan el 66,4 % de la facturación. Acción: programa de club con línea directa, revisión anual y novedades eléctricas en exclusiva.
- **Ocasionales estables:** el 40,4 %. Prácticamente no devuelven. Acción: venta cruzada de accesorios por correo y descuento a partir de la cuarta compra.
- **Frecuentes con alta devolución:** compran mucho pero devuelven el 30 %. Acción: guía interactiva de tallas, chat técnico antes de la venta y ajuste gratuito en tienda.
- **Inactivos:** el 11,8 %, más de 8 meses sin comprar, con un ticket histórico de unos 220 € y el mayor interés en taller. Acción: cupón de ajuste gratuito de cadena y frenos, y descuento en la puesta a punto.

La silueta es modesta (0,247): los perfiles son orientativos, no fronteras exactas.

## 5. Demo del panel (1,5 min) · MANUEL

Página 1, ventas y previsión. En 20 segundos se ve cuánto se ha vendido, que el canal online vende más que la tienda y cuánto se prevé en julio, con lo real y la previsión claramente separados.

Página 2, lo más interesante: perfiles de clientes, ingresos por línea de producto y riesgo de stock por serie en julio. Dos datos para enseñar: los VIPs son menos que los ocasionales, pero facturan más de tres veces lo que los ocasionales (66,4 % frente a 20,4 %); y la línea eléctrica ingresa más, aunque la urbana vende más unidades. La decisión que permite: ver dónde mover stock antes de julio.

## 6. Decisiones (1 min) · MANUEL

**Stock.** Para julio reentrenamos el modelo elegido con todo el histórico conocido hasta junio de 2026 (972 filas). En julio hay stock de sobra en total (2.951 frente a 2.513,1 de demanda estimada, 2.467 censadas), así que no hay que comprar en global, hay que mover entre series y siempre dentro de la misma línea de producto. Por ejemplo, a `store | electric | inland` (tensión 139,1 %) le faltan unas 18 bicis y se las podemos dar desde `ecommerce | electric | metro`, que tiene unas 66 de margen; y a `store | mountain | metro` (tensión 126,0 %) le faltan unas 28, que cubrimos con montaña de `coast` o `metro`. Proponemos además vigilar a partir del 85 % de stock en vez del 90 %, porque el error medio ronda las 14 bicis. Confianza media.

**Campaña.** En julio hay campaña de verano en 16 de las 18 series, y en la prueba de 2026 con campaña `spring` el modelo se equivocó casi el doble (22,7 frente a 13,2). Hay que tratar la previsión como un mínimo orientativo y anotar cuántas ventas extra produce cada campaña para que el modelo aprenda cuánto pesa. Confianza media-baja, porque la prueba de 2026 no incluye ningún verano.

## 7. Límites y cierre (1 min) · LOS DOS (Jonathan límites de modelo y datos, Manuel siguiente paso y recomendación final)

Los datos son sintéticos y las relaciones que aprende el modelo no son causas. Cuando se agota el stock, la venta registrada se recorta y no es la demanda real, y el modelo aprende de esos datos recortados. Casi todas las series tienen campaña, así que no se puede separar su efecto. Y con solo 18 series, las tendencias son pistas, no pruebas.

Lo siguiente que haríamos: añadir un término de tendencia o intensidad de campaña y modelar la demanda no censurada para evitar el sesgo en los picos.

Recomendación final: mover stock antes de julio, y no fiarse de la previsión en las series con campaña.
