# Guion de defensa · BiciTierra Market (objetivo: 9 min)

Defensa conjunta. Reparto propuesto: Jonathan 4 min (problema, datos, modelos), Manuel 5 min (segmentos, demo, decisiones) y cierre entre los dos. Cada uno tiene que poder contestar preguntas de todo.

Borrador montado con las respuestas de Manuel. Hay que leerlo en voz alta con cronómetro y cambiar lo que no suene natural.

## 1. Problema (1 min) · JONATHAN

BiciTierra vende bicicletas en tienda y online, y cada mes tiene que decidir cuánto stock tener en cada sitio. Si se queda corta, pierde ventas. Si le sobra, tiene bicis paradas.

Hemos hecho dos cosas. Primero, una previsión mensual de ventas por canal, línea de producto y región. Segundo, una segmentación de 2.000 clientes en 4 perfiles, con una acción comercial para cada uno.

La cifra que me quedaría: nuestro modelo se equivoca de media unas 16 bicis por serie y mes, un 13,5 % de las ventas, y mejora un 24 % al método simple de copiar el mismo mes del año pasado.

## 2. Datos (1 min) · JONATHAN

Usamos tres ficheros. Las ventas, con 1.188 filas de 18 series mensuales, desde enero de 2021 hasta junio de 2026. Los 2.000 clientes. Y la entrada de julio de 2026: las 18 combinaciones con lo que se sabe antes de empezar el mes, como stock inicial, márquetin, descuento previsto, precio y campaña. Eso no son ventas: es lo que le damos al modelo para que prediga julio.

Los datos no venían limpios. Había descuentos y márquetin vacíos, y no los rellenamos con 0 porque no saber no es lo mismo que cero. Había 30 gastos anuales de clientes vacíos, que reconstruimos con ticket medio por pedidos porque coincide al céntimo. Y hay que recordar que, cuando se agota el stock, la venta registrada queda recortada: venta no es lo mismo que demanda.

Una regla importante: al modelo solo le damos lo que se sabe antes de empezar el mes. Si le diéramos los ingresos reales de ese mes o si hubo rotura, haría trampa: saldría muy bien, pero en la vida real esos datos no existen cuando se planifica. Lo comprobamos en un gráfico. Además, ventas y clientes no se pueden unir porque no comparten ninguna clave.

## 3. Comparativa de modelos (2 min) · JONATHAN

Primero fijamos dos referencias sencillas: la media histórica de cada serie y el mismo mes del año anterior. Ese segundo método capta la estacionalidad, pero no sabe nada de descuentos ni campañas. Es el mejor de los dos.

Después probamos unos 180 modelos. Entrenamos con 2022 a 2024 y comparamos con 2025. Ganó un modelo lineal, `ridge_100`, mejor incluso que los árboles, porque la relación con el mes anterior y con el mismo mes del año pasado es continua y aditiva.

Había un Ridge segmentado por producto que en validación era algo mejor. Elegimos el global por consistencia con la plantilla de la semana 5, y lo decidimos antes de mirar el test. El test solo lo confirmó.

El test fue enero a junio de 2026, lo miramos una sola vez. El error subió: MAE 16,14 frente a 12,05 en validación, y WAPE 13,5 % frente a 11,6 %. No cambiamos el modelo: lo explicamos. Las ventas de 2026 fueron un 14,8 % más altas y el modelo, entrenado con datos anteriores, se quedó corto de media unas 14 bicis. Aun así, mejora al mismo mes del año pasado (21,24) y a la media (26,93).

Qué significa el 16: de media, en cada serie y mes, el modelo se equivoca en unas 16 bicis. El WAPE es ese mismo error en proporción a las ventas totales.

Miramos dos de los peores errores. En `ecommerce | urban | metro`, en abril, el modelo predijo 230 y se vendieron 328. En `ecommerce | mountain | metro`, en febrero, predijo 115 y se vendieron 158, sin campaña. En ambos casos el modelo se quedó pegado a los meses anteriores. No podemos decir que la campaña sea la causa, solo que encaja.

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

**Stock.** En julio hay stock de sobra en total (2.951 frente a 2.438 de demanda prevista), así que no hay que comprar, hay que mover. Y siempre dentro de la misma línea de producto. Por ejemplo, a `store | electric | inland`, que está en ruptura segura, le faltan unas 12 bicis y se las damos de `ecommerce | electric | metro`, que tiene unas 75 de margen. A `ecommerce | mountain | inland`, en alerta crítica, la reforzamos con muntanya de `coast` o `metro`. Proponemos además avisar a partir del 85 % de stock en vez del 90 %, porque el modelo se equivoca unas 16 bicis. Confianza media.

**Campaña.** En julio hay campaña en 16 de las 18 series, y con campaña el modelo se equivoca casi el doble (26,1 frente a 14,7). Hay que tratar la previsión como un mínimo, bajar la alerta de stock hasta el 80 % en verano y anotar cuántas ventas extra produce cada campaña para que el modelo aprenda cuánto pesa. Confianza media-baja, y el test no incluye ningún verano.

## 7. Límites y cierre (1 min) · LOS DOS (Jonathan límites de modelo y datos, Manuel siguiente paso y recomendación final)

Los datos son sintéticos y las relaciones que aprende el modelo no son causas. Cuando se agota el stock, la venta registrada se recorta y no es la demanda real, y el modelo aprende de esos datos recortados. Casi todas las series tienen campaña, así que no se puede separar su efecto. Y con solo 18 series, las tendencias son pistas, no pruebas.

Lo siguiente que haríamos: reentrenar con 2025 y 2026 para que el modelo capte el nivel más alto de ventas de este año.

Recomendación final: mover stock antes de julio, y no fiarse de la previsión en las series con campaña.
